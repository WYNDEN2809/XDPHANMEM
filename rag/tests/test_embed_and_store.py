"""Kiểm thử đơn vị cho ``bge_m3.py`` và ``chroma_client.py`` (chạy hoàn toàn ngoại tuyến)."""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from pathlib import Path

import httpx
import pytest

from rag.src.embed import BgeM3Embedder, cosine_similarity
from rag.src.ingest import build_guideline_chunks
from rag.src.store import ChromaKnowledgeStore, ingest_guidelines_to_chroma


class _DeterministicFakeEmbedder:
    """Bộ nhúng giả định tất định (4 chiều) để test ChromaDB không cần Ollama."""

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            lowered = text.lower()
            v_crack = 1.0 if ("nứt" in lowered or "crack" in lowered) else 0.05
            v_damp = 1.0 if ("thấm" in lowered or "ố nước" in lowered or "damp" in lowered) else 0.05
            v_paint = 1.0 if ("bong" in lowered or "sơn" in lowered or "paint" in lowered) else 0.05
            v_measure = 1.0 if ("đo" in lowered or "thẻ so sánh" in lowered) else 0.05
            norm = math.sqrt(v_crack**2 + v_damp**2 + v_paint**2 + v_measure**2)
            vectors.append([v_crack / norm, v_damp / norm, v_paint / norm, v_measure / norm])
        return vectors


def test_cosine_similarity_matches_expected_math() -> None:
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)
    assert cosine_similarity([1.0, 0.0], [-1.0, 0.0]) == pytest.approx(-1.0)
    assert cosine_similarity([3.0, 4.0], [6.0, 8.0]) == pytest.approx(1.0)

    with pytest.raises(ValueError, match="khong khop"):
        cosine_similarity([1.0, 2.0], [1.0])
    with pytest.raises(ValueError, match="vector 0"):
        cosine_similarity([0.0, 0.0], [1.0, 0.0])


def test_bge_m3_embedder_calls_ollama_embed_endpoint() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={"embeddings": [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]},
        )

    client = httpx.Client(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(handler),
    )
    embedder = BgeM3Embedder(model="bge-m3", client=client)
    vectors = embedder.embed_texts(["Doan 1", "Doan 2"])

    assert captured["url"] == "http://127.0.0.1:11434/api/embed"
    assert captured["body"] == {
        "model": "bge-m3",
        "input": ["Doan 1", "Doan 2"],
        "truncate": True,
    }
    assert vectors == [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]


def test_bge_m3_embedder_reports_missing_model_clearly() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model 'bge-m3' not found"})

    client = httpx.Client(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(handler),
    )
    embedder = BgeM3Embedder(model="bge-m3", client=client)

    with pytest.raises(RuntimeError, match="ollama pull bge-m3"):
        embedder.embed_query("Kiem tra")


def test_chroma_ingest_is_idempotent_and_uses_cosine(tmp_path: Path) -> None:
    persist_dir = tmp_path / "chroma_data"
    fake_embedder = _DeterministicFakeEmbedder()

    first = ingest_guidelines_to_chroma(
        persist_directory=persist_dir,
        embedder=fake_embedder,
    )
    second = ingest_guidelines_to_chroma(
        persist_directory=persist_dir,
        embedder=fake_embedder,
    )

    assert first.similarity_metric == "cosine"
    assert first.count_before == 0
    assert first.count_after == 11
    assert first.embedding_dim == 4

    # Nạp lại lần 2 không được sinh thêm bản trùng.
    assert second.count_before == 11
    assert second.count_after == 11

    # Mở lại bằng PersistentClient mới vẫn còn nguyên 11 đoạn và metadata truy nguồn.
    reopened = ChromaKnowledgeStore(persist_directory=persist_dir)
    assert reopened.count() == 11
    assert reopened.list_ids() == [f"SRC-{idx:03d}" for idx in range(1, 12)]
    assert (reopened.collection.metadata or {}).get("hnsw:space") == "cosine"

    src_006 = reopened.get_by_id("src-006")
    assert src_006.source_id == "SRC-006"
    assert src_006.doc_id == "DOC-01"
    assert src_006.defect_type == "damp_seepage"
    assert src_006.page == 5
    assert src_006.source_file == "rag/knowledge_base/guidelines/sources.md"
    assert src_006.line_number == 29
    assert "Vệt ố nước" in src_006.content


def test_chroma_query_returns_top_5_sorted_by_cosine_score(tmp_path: Path) -> None:
    persist_dir = tmp_path / "chroma_data"
    fake_embedder = _DeterministicFakeEmbedder()
    chunks = build_guideline_chunks()
    chunk_vectors = fake_embedder.embed_texts([chunk.embed_text for chunk in chunks])
    vector_by_id = {
        chunk.chunk_id: vec
        for chunk, vec in zip(chunks, chunk_vectors, strict=True)
    }

    store = ChromaKnowledgeStore(persist_directory=persist_dir)
    store.upsert_chunks(chunks, chunk_vectors)

    query_vec = fake_embedder.embed_texts(["Vết nứt tường cần đo bằng thẻ so sánh"])[0]
    matches = store.query(query_vec, top_k=5)

    assert len(matches) == 5
    scores = [match.cosine_score for match in matches]
    assert all(score is not None for score in scores)
    assert scores == sorted(scores, reverse=True)

    # Đối chiếu điểm cosine từ ChromaDB với hàm numpy tính độc lập.
    for match in matches:
        expected = cosine_similarity(query_vec, vector_by_id[match.chunk_id])
        assert match.cosine_score == pytest.approx(expected, abs=1e-4)
