"""Nhúng câu hỏi và lấy tối đa năm đoạn hướng dẫn theo cosine giảm dần."""

from ..config import load_rag_config
from ..embed.bge_m3 import BgeM3Embedder
from ..store.chroma_client import ChromaKnowledgeStore, StoredChunkMatch

MAX_CONTEXT = 5


def retrieve(
    query: str,
    *,
    store: ChromaKnowledgeStore,
    embedder: BgeM3Embedder,
    top_k: int | None = None,
) -> list[StoredChunkMatch]:
    query = query.strip()
    if not query:
        raise ValueError("Câu truy vấn không được để trống.")
    if top_k is None:
        top_k = load_rag_config().retrieval.top_k
    if top_k < 1:
        raise ValueError("top_k phải lớn hơn 0.")
    if store.similarity_metric != "cosine":
        raise ValueError("Kho truy xuất phải dùng cosine.")
    if not store.count():
        raise RuntimeError(
            "Kho trống. Hãy chạy python -m rag.src.store.chroma_client ingest"
        )

    vector = embedder.embed_query(query)
    return store.query(vector, top_k=min(top_k, MAX_CONTEXT))
