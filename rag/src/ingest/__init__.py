# rag/src/ingest/__init__.py — Gói nạp và tiền xử lý tài liệu tri thức
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Gói nạp và chia đoạn tài liệu hướng dẫn cho pipeline Local RAG."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .chunking import GuidelineChunk, build_guideline_chunks, chunk_guideline_entry
    from .guidelines_loader import (
        DocumentCatalogEntry,
        GuidelineCorpus,
        GuidelineEntry,
        default_sources_path,
        load_guidelines,
        lookup_guideline,
    )

__all__ = [
    "DocumentCatalogEntry",
    "GuidelineChunk",
    "GuidelineCorpus",
    "GuidelineEntry",
    "build_guideline_chunks",
    "chunk_guideline_entry",
    "default_sources_path",
    "load_guidelines",
    "lookup_guideline",
]

_CHUNKING_EXPORTS = {
    "GuidelineChunk",
    "build_guideline_chunks",
    "chunk_guideline_entry",
}
_LOADER_EXPORTS = {
    "DocumentCatalogEntry",
    "GuidelineCorpus",
    "GuidelineEntry",
    "default_sources_path",
    "load_guidelines",
    "lookup_guideline",
}


def __getattr__(name: str) -> Any:
    if name in _CHUNKING_EXPORTS:
        from . import chunking

        return getattr(chunking, name)
    if name in _LOADER_EXPORTS:
        from . import guidelines_loader

        return getattr(guidelines_loader, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
