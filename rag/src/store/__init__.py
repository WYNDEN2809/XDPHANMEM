# rag/src/store/__init__.py — Gói lưu trữ vector ChromaDB
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Gói lưu trữ và truy vấn vector cosine trên ChromaDB cục bộ."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .chroma_client import (
        ChromaKnowledgeStore,
        IngestResult,
        StoredChunkMatch,
        ingest_guidelines_to_chroma,
    )

__all__ = [
    "ChromaKnowledgeStore",
    "IngestResult",
    "StoredChunkMatch",
    "ingest_guidelines_to_chroma",
]


def __getattr__(name: str) -> Any:
    if name in __all__:
        from . import chroma_client

        return getattr(chroma_client, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
