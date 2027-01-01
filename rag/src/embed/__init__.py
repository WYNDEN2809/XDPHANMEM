# rag/src/embed/__init__.py — Gói tạo vector nhúng bge-m3
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Gói tạo vector nhúng bằng ``bge-m3`` và tính độ tương đồng cosine."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .bge_m3 import BgeM3Embedder, cosine_similarity

__all__ = ["BgeM3Embedder", "cosine_similarity"]


def __getattr__(name: str) -> Any:
    if name in __all__:
        from . import bge_m3

        return getattr(bge_m3, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
