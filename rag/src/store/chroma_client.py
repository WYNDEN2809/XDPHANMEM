# rag/src/store/chroma_client.py — Kết nối ChromaDB cục bộ, tạo collection và quản lý
# metadata nguồn
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Lưu trữ, cập nhật không trùng lặp (upsert) và truy vấn vector cosine trên ChromaDB."""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import chromadb
from chromadb.config import Settings

from ..config import load_rag_config
from ..embed.bge_m3 import BgeM3Embedder
from ..ingest.chunking import GuidelineChunk, build_guideline_chunks


class TextEmbedder(Protocol):
    """Giao diện tối giản cho bộ tạo vector (``BgeM3Embedder`` hoặc mock khi test)."""

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]: ...


@dataclass(frozen=True, slots=True)
class StoredChunkMatch:
    """Một đoạn tài liệu đọc ra từ ChromaDB kèm metadata truy nguồn và điểm cosine."""

    chunk_id: str
    source_id: str
    doc_id: str
    doc_title: str
    defect_type: str
    page: int
    section: str
    source_url: str
    source_file: str
    line_number: int
    content: str
    document: str
    distance: float | None = None
    cosine_score: float | None = None

    def format_reference(self) -> str:
        score_part = (
            f" | cosine={self.cosine_score:.4f}"
            if self.cosine_score is not None
            else ""
        )
        return (
            f"[{self.chunk_id}{score_part}] {self.doc_id} · tr. {self.page} · {self.section}\n"
            f"  Nhom loi : {self.defect_type}\n"
            f"  Tep      : {self.source_file}:{self.line_number}\n"
            f"  PDF      : {self.source_url}\n"
            f"  Noi dung : {self.content}"
        )


@dataclass(frozen=True, slots=True)
class IngestResult:
    """Thống kê một lần nạp bảng nguồn vào ChromaDB."""

    collection_name: str
    persist_directory: str
    similarity_metric: str
    chunks_processed: int
    count_before: int
    count_after: int
    embedding_dim: int
    elapsed_ms: float


def _normalize_chunk_id(chunk_id: str) -> str:
    cleaned = chunk_id.strip()
    if "#" in cleaned:
        base, suffix = cleaned.split("#", maxsplit=1)
        return f"{base.upper()}#{suffix.lower()}"
    return cleaned.upper()


def _match_from_record(
    chunk_id: str,
    document: str,
    metadata: Mapping[str, Any],
    *,
    distance: float | None = None,
    similarity_metric: str = "cosine",
) -> StoredChunkMatch:
    cosine_score = (
        1.0 - float(distance)
        if distance is not None and similarity_metric == "cosine"
        else None
    )
    return StoredChunkMatch(
        chunk_id=chunk_id,
        source_id=str(metadata.get("source_id", chunk_id)),
        doc_id=str(metadata.get("doc_id", "")),
        doc_title=str(metadata.get("doc_title", "")),
        defect_type=str(metadata.get("defect_type", "")),
        page=int(metadata.get("page", 0)),
        section=str(metadata.get("section", "")),
        source_url=str(metadata.get("source_url", "")),
        source_file=str(metadata.get("source_file", "")),
        line_number=int(metadata.get("line_number", 0)),
        content=str(metadata.get("content", document)),
        document=document,
        distance=float(distance) if distance is not None else None,
        cosine_score=cosine_score,
    )


class ChromaKnowledgeStore:
    """Kho vector cục bộ bằng ``chromadb.PersistentClient`` dùng độ đo ``cosine``."""

    def __init__(
        self,
        *,
        persist_directory: Path | str | None = None,
        collection_name: str | None = None,
        similarity_metric: str | None = None,
    ) -> None:
        cfg = load_rag_config()
        self.persist_directory = (
            Path(persist_directory)
            if persist_directory is not None
            else cfg.vector_store.persist_directory
        )
        self.collection_name = collection_name or cfg.vector_store.collection_name
        self.similarity_metric = similarity_metric or cfg.embedding.similarity_metric

        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": self.similarity_metric},
        )

        actual_space = (self.collection.metadata or {}).get("hnsw:space")
        if actual_space != self.similarity_metric:
            raise ValueError(
                f"Collection '{self.collection_name}' dang dung hnsw:space={actual_space!r}, "
                f"khong khop cau hinh {self.similarity_metric!r}. "
                "Hay xoa thu muc chroma_data va nap lai."
            )

    def count(self) -> int:
        """Trả về tổng số đoạn đang lưu trong collection."""
        return int(self.collection.count())

    def list_ids(self) -> list[str]:
        """Liệt kê toàn bộ mã đoạn đang lưu theo thứ tự tăng dần."""
        result = self.collection.get(include=[])
        return sorted(str(item) for item in result.get("ids", []))

    def upsert_chunks(
        self,
        chunks: Sequence[GuidelineChunk],
        embeddings: Sequence[Sequence[float]],
    ) -> int:
        """Nạp hoặc cập nhật danh sách chunk bằng ``upsert`` theo ``chunk_id`` cố định.

        Gọi lặp lại nhiều lần với cùng nguồn sẽ không tạo bản trùng.
        """
        if not chunks:
            raise ValueError("Danh sach chunk rong, khong co du lieu de nap.")
        if len(chunks) != len(embeddings):
            raise ValueError(
                f"So luong chunk ({len(chunks)}) khong khop so vector ({len(embeddings)})."
            )

        ids = [chunk.chunk_id for chunk in chunks]
        if len(set(ids)) != len(ids):
            raise ValueError("Phat hien chunk_id bi trung trong cung mot lan nap.")

        self.collection.upsert(
            ids=ids,
            embeddings=[list(vector) for vector in embeddings],
            documents=[chunk.embed_text for chunk in chunks],
            metadatas=[chunk.to_chroma_metadata() for chunk in chunks],
        )
        return self.count()

    def get_by_id(self, chunk_id: str) -> StoredChunkMatch:
        """Mở đúng một đoạn tài liệu theo mã nguồn ``SRC-xxx`` từ ChromaDB."""
        normalized = _normalize_chunk_id(chunk_id)
        result = self.collection.get(
            ids=[normalized],
            include=["documents", "metadatas"],
        )
        ids = result.get("ids") or []
        if not ids:
            raise KeyError(
                f"Khong tim thay ma '{normalized}' trong collection '{self.collection_name}'. "
                "Hay chay lenh nap kho (ingest) truoc."
            )

        documents = result.get("documents") or [""]
        metadatas = result.get("metadatas") or [{}]
        return _match_from_record(
            chunk_id=str(ids[0]),
            document=str(documents[0] or ""),
            metadata=metadatas[0] or {},
            similarity_metric=self.similarity_metric,
        )

    def query(
        self,
        query_embedding: Sequence[float],
        *,
        top_k: int = 5,
        defect_type: str | None = None,
    ) -> list[StoredChunkMatch]:
        """Truy xuất tối đa ``top_k`` đoạn tương đồng nhất theo độ đo cosine."""
        if top_k <= 0:
            raise ValueError("top_k phai lon hon 0.")

        total = self.count()
        if total == 0:
            return []

        query_kwargs: dict[str, Any] = {
            "query_embeddings": [list(query_embedding)],
            "n_results": min(top_k, total),
            "include": ["documents", "metadatas", "distances"],
        }
        if defect_type:
            query_kwargs["where"] = {"defect_type": defect_type}

        result = self.collection.query(**query_kwargs)
        ids_batch = (result.get("ids") or [[]])[0]
        docs_batch = (result.get("documents") or [[]])[0]
        metas_batch = (result.get("metadatas") or [[]])[0]
        dists_batch = (result.get("distances") or [[]])[0]

        matches = [
            _match_from_record(
                chunk_id=str(chunk_id),
                document=str(doc or ""),
                metadata=meta or {},
                distance=float(dist),
                similarity_metric=self.similarity_metric,
            )
            for chunk_id, doc, meta, dist in zip(
                ids_batch, docs_batch, metas_batch, dists_batch, strict=True
            )
        ]
        return sorted(
            matches,
            key=lambda item: item.distance if item.distance is not None else float("inf"),
        )


def ingest_guidelines_to_chroma(
    *,
    sources_path: Path | str | None = None,
    persist_directory: Path | str | None = None,
    collection_name: str | None = None,
    embedder: TextEmbedder | None = None,
) -> IngestResult:
    """Chạy trọn bước 1: chia ``sources.md`` → nhúng ``bge-m3`` → ``upsert`` vào ChromaDB."""
    started = time.perf_counter()
    chunks = build_guideline_chunks(sources_path=sources_path)
    store = ChromaKnowledgeStore(
        persist_directory=persist_directory,
        collection_name=collection_name,
    )
    count_before = store.count()

    texts = [chunk.embed_text for chunk in chunks]
    if embedder is not None:
        embeddings = embedder.embed_texts(texts)
    else:
        with BgeM3Embedder() as default_embedder:
            embeddings = default_embedder.embed_texts(texts)

    count_after = store.upsert_chunks(chunks, embeddings)
    elapsed_ms = (time.perf_counter() - started) * 1000.0

    return IngestResult(
        collection_name=store.collection_name,
        persist_directory=str(store.persist_directory),
        similarity_metric=store.similarity_metric,
        chunks_processed=len(chunks),
        count_before=count_before,
        count_after=count_after,
        embedding_dim=len(embeddings[0]) if embeddings else 0,
        elapsed_ms=elapsed_ms,
    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Nap bang nguon RAG vao ChromaDB cuc bo (cosine, khong trung) va tra cuu."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser(
        "ingest",
        help="Chia sources.md, nhung bang bge-m3 va upsert vao ChromaDB.",
    )
    ingest_parser.add_argument(
        "--repeat",
        type=int,
        default=1,
        help="So lan nap lien tiep (dung --repeat 2 de chung minh khong tao ban trung).",
    )
    ingest_parser.add_argument("--sources", type=Path, default=None)
    ingest_parser.add_argument("--persist-dir", type=Path, default=None)

    show_parser = subparsers.add_parser(
        "show",
        help="Mo dung doan tai lieu tu ChromaDB theo ma SRC-xxx.",
    )
    show_parser.add_argument("source_id", type=str, help="Vi du: SRC-006")
    show_parser.add_argument("--persist-dir", type=Path, default=None)

    stats_parser = subparsers.add_parser(
        "stats",
        help="Xem trang thai kho ChromaDB hien tai.",
    )
    stats_parser.add_argument("--persist-dir", type=Path, default=None)

    args = parser.parse_args()

    if args.command == "ingest":
        if args.repeat <= 0:
            raise SystemExit("--repeat phai lon hon 0.")
        for run_idx in range(1, args.repeat + 1):
            result = ingest_guidelines_to_chroma(
                sources_path=args.sources,
                persist_directory=args.persist_dir,
            )
            print(
                f"[Lan {run_idx}] collection={result.collection_name} "
                f"metric={result.similarity_metric} dim={result.embedding_dim} "
                f"truoc={result.count_before} -> sau={result.count_after} "
                f"(da xu ly {result.chunks_processed} doan trong {result.elapsed_ms:.1f} ms)"
            )
        return

    if args.command == "show":
        store = ChromaKnowledgeStore(persist_directory=args.persist_dir)
        match = store.get_by_id(args.source_id)
        print(match.format_reference())
        return

    if args.command == "stats":
        store = ChromaKnowledgeStore(persist_directory=args.persist_dir)
        print(f"Thu muc    : {store.persist_directory}")
        print(f"Collection : {store.collection_name}")
        print(f"Do do      : {store.similarity_metric}")
        print(f"Tong doan  : {store.count()}")
        print(f"Cac ma     : {', '.join(store.list_ids())}")


if __name__ == "__main__":
    main()
