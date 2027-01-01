"""Kiểm thử ngoại tuyến phần truy xuất, API Ollama và hai kết quả đã lưu."""

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest
from jsonschema import Draft202012Validator, ValidationError

from rag.src.cli import SAMPLES
from rag.src.config import load_rag_config
from rag.src.generate.ollama_client import (
    SCHEMA,
    draft_schema,
    generate_report,
    resolve_model,
)
from rag.src.ingest import build_guideline_chunks
from rag.src.retrieve.retriever import retrieve
from rag.src.store import ChromaKnowledgeStore

MODEL = "qwen2.5:3b-instruct-q4_K_M"
CFG = load_rag_config().generation


def test_query_embedding_and_limits():
    store = Mock(similarity_metric="cosine")
    embedder = Mock()
    embedder.embed_query.return_value = [0.1, 0.2]
    for k, expected in [(None, 5), (15, 5), (2, 2)]:
        retrieve(" nứt chéo ", store=store, embedder=embedder, top_k=k)
        embedder.embed_query.assert_called_with("nứt chéo")
        store.query.assert_called_with([0.1, 0.2], top_k=expected)


def test_invalid_query_never_embedded():
    store = Mock(similarity_metric="cosine")
    embedder = Mock()
    with pytest.raises(ValueError):
        retrieve(" ", store=store, embedder=embedder)
    with pytest.raises(ValueError):
        retrieve("nứt", store=store, embedder=embedder, top_k=0)
    store.count.return_value = 0
    with pytest.raises(RuntimeError, match="ingest"):
        retrieve("nứt", store=store, embedder=embedder)
    embedder.embed_query.assert_not_called()


def test_check_quantization():
    def handler(request):
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200,
            json={
                "models": [
                    {"name": CFG.model, "details": {"quantization_level": "Q4_0"}},
                    {"name": MODEL, "details": {"quantization_level": "Q4_K_M"}},
                ]
            },
        )

    with httpx.Client(
        base_url="http://test", transport=httpx.MockTransport(handler)
    ) as client:
        assert resolve_model(client, CFG) == MODEL
        with pytest.raises(RuntimeError, match="ollama pull"):
            resolve_model(client, replace(CFG, quantization="Q8_0"))


@pytest.fixture(scope="module")
def matches(tmp_path_factory):
    store = ChromaKnowledgeStore(persist_directory=tmp_path_factory.mktemp("kb"))
    chunks = build_guideline_chunks()[:6]
    store.upsert_chunks(chunks, [[1, 0]] * len(chunks))
    return [store.get_by_id(chunk.chunk_id) for chunk in chunks]


def test_citations_respect_symptom_section(matches):
    # Vết nứt chéo ở cửa thuộc mục khác với nứt lớp hoàn thiện.
    fields = draft_schema(matches[:5])["properties"]
    assert fields["reasoning_sources"]["items"]["enum"] == ["SRC-001"]
    assert fields["recommendation_sources"]["items"]["enum"] == ["SRC-002", "SRC-005"]


@pytest.mark.parametrize("source", ["SRC-001", "SRC-006", "SRC-999"])
def test_chat_context_and_citations(matches, source):
    def handler(request):
        body = json.loads(request.content)
        assert request.url.path == "/api/chat"
        assert body["model"] == MODEL and body["stream"] is False
        text = body["messages"][1]["content"]
        assert SAMPLES[1]["query"] in text
        assert all(m.content in text for m in matches[:5])
        assert matches[5].content not in text
        draft = {
            "reasoning": "Nứt chéo ở góc cửa.",
            "reasoning_sources": [source],
            "recommendation": "Đo bằng thẻ so sánh.",
            "recommendation_sources": ["SRC-005"],
            "confidence": "Thiếu chuẩn đo.",
        }
        return httpx.Response(
            200,
            json={
                "model": MODEL,
                "done": True,
                "message": {"content": json.dumps(draft)},
            },
        )

    with httpx.Client(
        base_url="http://test", transport=httpx.MockTransport(handler)
    ) as client:
        if source != "SRC-001":
            with pytest.raises(ValidationError):
                generate_report(client, CFG, MODEL, matches=matches, **SAMPLES[1])
            return
        report = generate_report(
            client, CFG, MODEL, matches=matches, **SAMPLES[1]
        ).report
        assert report["sources"] == ["SRC-001", "SRC-005"]
        assert report["measurement_status"] == "missing_scale"
        assert report["width_mm"] is None and report["review_required"] is True


def test_saved_samples():
    path = Path(__file__).resolve().parents[1] / "examples/query_results.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["embedding_model"] == "bge-m3"
    assert data["quantization"] == "Q4_K_M"
    for sample, result in zip(SAMPLES, data["results"], strict=True):
        assert result["query"] == sample["query"]
        assert result["prompt_version"] == CFG.prompt_version
        hits = result["top_matches"]
        scores = [m["cosine"] for m in hits]
        assert len(hits) == 5 and scores == sorted(scores, reverse=True)
        report = result["report"]
        Draft202012Validator(SCHEMA).validate(report)
        assert report["image_id"] == sample["image_id"]
        assert set(report["sources"]) <= {m["source_id"] for m in hits}
        assert report["measurement_status"] == sample["measurement_status"]
        assert report["width_mm"] is None
        assert report["severity"] == "unknown" and report["review_required"] is True
