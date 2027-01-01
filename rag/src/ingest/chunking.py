# rag/src/ingest/chunking.py — Chia đoạn tài liệu hướng dẫn kèm mã định danh nguồn và
# vị trí trích dẫn
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Chuyển các đoạn trong ``sources.md`` thành chunk có mã cố định và metadata cho ChromaDB."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from .guidelines_loader import GuidelineEntry, load_guidelines

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

DEFECT_TYPE_LABELS: dict[str, str] = {
    "crack": "Nứt tường (crack)",
    "damp_seepage": "Thấm nước và ẩm mốc (damp_seepage)",
    "paint_peeling": "Bong tróc sơn (paint_peeling)",
}


@dataclass(frozen=True, slots=True)
class GuidelineChunk:
    """Một đơn vị văn bản sẵn sàng nhúng bằng ``bge-m3`` và lưu vào ChromaDB."""

    chunk_id: str
    source_id: str
    doc_id: str
    doc_title: str
    defect_type: str
    defect_heading: str
    page: int
    section: str
    source_url: str
    source_file: str
    line_number: int
    content: str
    embed_text: str
    content_sha256: str
    chunk_index: int
    total_chunks: int

    def to_chroma_metadata(self) -> dict[str, str | int]:
        """Trả về metadata chỉ gồm kiểu nguyên thủy tương thích ChromaDB."""
        return {
            "chunk_id": self.chunk_id,
            "source_id": self.source_id,
            "doc_id": self.doc_id,
            "doc_title": self.doc_title,
            "defect_type": self.defect_type,
            "defect_heading": self.defect_heading,
            "page": self.page,
            "section": self.section,
            "source_url": self.source_url,
            "source_file": self.source_file,
            "line_number": self.line_number,
            "content": self.content,
            "content_sha256": self.content_sha256,
            "chunk_index": self.chunk_index,
            "total_chunks": self.total_chunks,
        }

    def format_source_reference(self) -> str:
        """Định dạng khối truy vết nguồn để mở đúng đoạn tài liệu gốc."""
        return (
            f"[{self.chunk_id}] {self.doc_id} · tr. {self.page} · {self.section}\n"
            f"  Nhom loi : {self.defect_type}\n"
            f"  Tep      : {self.source_file}:{self.line_number}\n"
            f"  PDF      : {self.source_url}\n"
            f"  Noi dung : {self.content}"
        )


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _build_embed_text(entry: GuidelineEntry, piece: str) -> str:
    """Gắn ngữ cảnh loại khuyết tật và mã tài liệu để ``bge-m3`` truy xuất chính xác hơn."""
    defect_label = DEFECT_TYPE_LABELS.get(entry.defect_type, entry.defect_type)
    return (
        f"[{entry.source_id} | {defect_label} | {entry.doc_id} tr. {entry.page} | "
        f"{entry.section}]\n{piece}"
    )


def _split_text(text: str, max_chars: int) -> list[str]:
    """Chia văn bản dài theo ranh giới câu, giữ nguyên nếu nằm trong ``max_chars``."""
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return [cleaned]

    sentences = SENTENCE_SPLIT_RE.split(cleaned)
    pieces: list[str] = []
    buffer = ""

    for sentence in sentences:
        if len(sentence) > max_chars:
            if buffer:
                pieces.append(buffer)
                buffer = ""
            words = sentence.split(" ")
            part = ""
            for word in words:
                candidate = f"{part} {word}".strip() if part else word
                if len(candidate) <= max_chars or not part:
                    part = candidate
                else:
                    pieces.append(part)
                    part = word
            if part:
                pieces.append(part)
            continue

        candidate = f"{buffer} {sentence}".strip() if buffer else sentence
        if len(candidate) <= max_chars:
            buffer = candidate
        else:
            if buffer:
                pieces.append(buffer)
            buffer = sentence

    if buffer:
        pieces.append(buffer)
    return pieces


def chunk_guideline_entry(
    entry: GuidelineEntry,
    *,
    max_chars: int = 800,
) -> list[GuidelineChunk]:
    """Tạo một hoặc nhiều ``GuidelineChunk`` từ một mục ``GuidelineEntry``.

    Với độ dài mặc định ``max_chars=800``, mỗi mục ``SRC-001``–``SRC-011`` trong
    ``sources.md`` tạo đúng 1 chunk có ``chunk_id == source_id`` cố định.
    """
    if max_chars <= 0:
        raise ValueError("max_chars phai lon hon 0.")

    pieces = _split_text(entry.content, max_chars=max_chars)
    total_chunks = len(pieces)
    chunks: list[GuidelineChunk] = []

    for index, piece in enumerate(pieces, start=1):
        chunk_id = (
            entry.source_id
            if total_chunks == 1
            else f"{entry.source_id}#c{index:02d}"
        )
        embed_text = _build_embed_text(entry, piece)
        chunks.append(
            GuidelineChunk(
                chunk_id=chunk_id,
                source_id=entry.source_id,
                doc_id=entry.doc_id,
                doc_title=entry.doc_title,
                defect_type=entry.defect_type,
                defect_heading=entry.defect_heading,
                page=entry.page,
                section=entry.section,
                source_url=entry.source_url,
                source_file=entry.source_file,
                line_number=entry.line_number,
                content=piece,
                embed_text=embed_text,
                content_sha256=_sha256_text(piece),
                chunk_index=index,
                total_chunks=total_chunks,
            )
        )

    return chunks


def build_guideline_chunks(
    sources_path: Path | str | None = None,
    *,
    max_chars: int = 800,
) -> list[GuidelineChunk]:
    """Đọc ``sources.md`` và tạo danh sách chunk có mã định danh cố định, không trùng."""
    corpus = load_guidelines(sources_path=sources_path)
    chunks: list[GuidelineChunk] = []
    seen_ids: set[str] = set()

    for entry in corpus.entries:
        for chunk in chunk_guideline_entry(entry, max_chars=max_chars):
            if chunk.chunk_id in seen_ids:
                raise ValueError(f"Trung ma chunk_id: '{chunk.chunk_id}'.")
            seen_ids.add(chunk.chunk_id)
            chunks.append(chunk)

    return chunks


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Chia bang nguon sources.md thanh cac doan co ma va metadata."
    )
    parser.add_argument(
        "--sources",
        type=Path,
        default=None,
        help="Duong dan toi tep sources.md.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=800,
        help="Do dai toi da moi doan (mac dinh: 800).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="In toan bo danh sach chunk va metadata duoi dang JSON.",
    )
    args = parser.parse_args()

    chunks = build_guideline_chunks(args.sources, max_chars=args.max_chars)
    if args.as_json:
        payload = [
            {
                "id": chunk.chunk_id,
                "embed_text": chunk.embed_text,
                "metadata": chunk.to_chroma_metadata(),
            }
            for chunk in chunks
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    print(f"Tong so doan da tao: {len(chunks)}")
    for chunk in chunks:
        print(chunk.format_source_reference())


if __name__ == "__main__":
    main()
