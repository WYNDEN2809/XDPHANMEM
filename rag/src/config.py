# rag/src/config.py — Đọc cấu hình pipeline Local RAG từ rag/configs/rag.yaml
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Tải cấu hình dùng chung cho nhúng ``bge-m3``, ChromaDB và Ollama."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

from .ingest.guidelines_loader import repo_root


@dataclass(frozen=True, slots=True)
class EmbeddingConfig:
    model: str
    similarity_metric: str


@dataclass(frozen=True, slots=True)
class VectorStoreConfig:
    provider: str
    persist_directory: Path
    collection_name: str


@dataclass(frozen=True, slots=True)
class RetrievalConfig:
    top_k: int
    use_rerank: bool


@dataclass(frozen=True, slots=True)
class GenerationConfig:
    provider: str
    model: str
    quantization: str
    temperature: float
    timeout_seconds: int
    prompt_version: str


@dataclass(frozen=True, slots=True)
class RagConfig:
    embedding: EmbeddingConfig
    vector_store: VectorStoreConfig
    retrieval: RetrievalConfig
    generation: GenerationConfig
    ollama_base_url: str


def default_config_path() -> Path:
    """Trả về đường dẫn mặc định đến ``rag/configs/rag.yaml``."""
    return repo_root() / "rag" / "configs" / "rag.yaml"


def resolve_ollama_base_url() -> str:
    """Lấy địa chỉ Ollama cục bộ từ biến môi trường hoặc mặc định ``127.0.0.1:11434``."""
    raw = (
        os.environ.get("SKYINSPECT_OLLAMA_URL")
        or os.environ.get("OLLAMA_HOST")
        or "http://127.0.0.1:11434"
    ).strip()
    if not raw.startswith(("http://", "https://")):
        raw = f"http://{raw}"
    return raw.rstrip("/")


def load_rag_config(config_path: Path | str | None = None) -> RagConfig:
    """Đọc tệp ``rag.yaml`` và chuẩn hóa các đường dẫn tương đối theo gốc repo."""
    path = Path(config_path) if config_path is not None else default_config_path()
    if not path.is_file():
        raise FileNotFoundError(f"Khong tim thay tep cau hinh RAG: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    emb_raw = raw.get("embedding", {})
    vs_raw = raw.get("vector_store", {})
    ret_raw = raw.get("retrieval", {})
    gen_raw = raw.get("generation", {})

    persist_raw = Path(vs_raw.get("persist_directory", "rag/chroma_data"))
    persist_directory = (
        persist_raw if persist_raw.is_absolute() else (repo_root() / persist_raw)
    )

    return RagConfig(
        embedding=EmbeddingConfig(
            model=str(emb_raw.get("model", "bge-m3")),
            similarity_metric=str(emb_raw.get("similarity_metric", "cosine")),
        ),
        vector_store=VectorStoreConfig(
            provider=str(vs_raw.get("provider", "chromadb")),
            persist_directory=persist_directory,
            collection_name=str(vs_raw.get("collection_name", "skyinspect_kb")),
        ),
        retrieval=RetrievalConfig(
            top_k=int(ret_raw.get("top_k", 5)),
            use_rerank=bool(ret_raw.get("use_rerank", False)),
        ),
        generation=GenerationConfig(
            provider=str(gen_raw.get("provider", "ollama")),
            model=str(gen_raw.get("model", "qwen2.5:3b")),
            quantization=str(gen_raw.get("quantization", "Q4_K_M")),
            temperature=float(gen_raw.get("temperature", 0.1)),
            timeout_seconds=int(gen_raw.get("timeout_seconds", 30)),
            prompt_version=str(gen_raw.get("prompt_version", "v0.1.0")),
        ),
        ollama_base_url=resolve_ollama_base_url(),
    )
