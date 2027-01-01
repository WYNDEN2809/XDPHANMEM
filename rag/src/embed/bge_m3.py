# rag/src/embed/bge_m3.py — Bao bọc mô hình bge-m3 tạo vector nhúng và đối chiếu công
# thức cosine similarity
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Nhúng văn bản bằng ``bge-m3`` qua Ollama cục bộ và tính độ tương đồng cosine."""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Sequence
from typing import Self

import httpx
import numpy as np

from ..config import load_rag_config


def cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    """Tính độ tương đồng cosine độc lập bằng NumPy để đối chiếu kết quả ChromaDB."""
    arr_a = np.asarray(vec_a, dtype=np.float64)
    arr_b = np.asarray(vec_b, dtype=np.float64)

    if arr_a.ndim != 1 or arr_b.ndim != 1:
        raise ValueError("Vector nhung phai la mang 1 chieu.")
    if arr_a.shape != arr_b.shape or arr_a.size == 0:
        raise ValueError(
            f"Kich thuoc hai vector khong khop hoac rong: {arr_a.shape} vs {arr_b.shape}."
        )
    if not (np.all(np.isfinite(arr_a)) and np.all(np.isfinite(arr_b))):
        raise ValueError("Vector nhung chua gia tri NaN hoac vo cuc.")

    norm_a = float(np.linalg.norm(arr_a))
    norm_b = float(np.linalg.norm(arr_b))
    if norm_a == 0.0 or norm_b == 0.0:
        raise ValueError("Khong the tinh cosine similarity cho vector 0.")

    score = float(np.dot(arr_a, arr_b) / (norm_a * norm_b))
    return max(-1.0, min(1.0, score))


class BgeM3Embedder:
    """Gọi Ollama cục bộ ``/api/embed`` với mô hình ``bge-m3`` (chạy hoàn toàn ngoại tuyến)."""

    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        timeout_seconds: float = 180.0,
        truncate: bool = True,
        client: httpx.Client | None = None,
    ) -> None:
        cfg = load_rag_config()
        self.model = model or cfg.embedding.model
        self.base_url = (base_url or cfg.ollama_base_url).rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.truncate = truncate
        self._owns_client = client is None
        self._client = client or httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout_seconds,
            trust_env=False,
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """Tạo danh sách vector nhúng cho nhiều văn bản cùng lúc."""
        cleaned = [text.strip() for text in texts]
        if not cleaned:
            return []
        if any(not item for item in cleaned):
            raise ValueError("Khong duoc nhung chuoi rong hoac chi chua khoang trang.")

        payload = {
            "model": self.model,
            "input": cleaned,
            "truncate": self.truncate,
        }
        try:
            response = self._client.post("/api/embed", json=payload)
        except httpx.ConnectError as exc:
            raise RuntimeError(
                f"Khong ket noi duoc Ollama tai {self.base_url}. "
                "Hay mo ung dung Ollama hoac chay 'ollama serve'."
            ) from exc
        except httpx.TimeoutException as exc:
            raise RuntimeError(
                f"Het thoi gian cho Ollama /api/embed ({self.timeout_seconds:.0f}s) "
                "khi nap mo hinh lan dau. Hay thu chay lai lenh mot lan nua."
            ) from exc
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Loi goi Ollama /api/embed: {exc}") from exc

        if response.status_code == 404:
            raise RuntimeError(
                f"Chua tim thay mo hinh '{self.model}' tren Ollama ({self.base_url}). "
                f"Hay chay: ollama pull {self.model}"
            )
        if response.is_error:
            raise RuntimeError(
                f"Ollama /api/embed tra ve HTTP {response.status_code}: {response.text}"
            )

        data = response.json()
        embeddings = data.get("embeddings")
        if not isinstance(embeddings, list) or len(embeddings) != len(cleaned):
            raise RuntimeError(
                f"So luong vector tra ve ({len(embeddings) if isinstance(embeddings, list) else 'khong hop le'}) "
                f"khong khop so doan dau vao ({len(cleaned)})."
            )

        normalized: list[list[float]] = []
        for idx, vector in enumerate(embeddings):
            if not isinstance(vector, list) or not vector:
                raise RuntimeError(f"Vector nhung o vi tri {idx} bi rong hoac sai kieu.")
            floats = [float(value) for value in vector]
            if not all(math.isfinite(value) for value in floats):
                raise RuntimeError(f"Vector nhung o vi tri {idx} chua gia tri khong huu han.")
            normalized.append(floats)
        return normalized

    def embed_query(self, text: str) -> list[float]:
        """Tạo vector nhúng cho một câu truy vấn."""
        return self.embed_texts([text])[0]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Kiem tra nhanh viec nhung van ban bang bge-m3 tren Ollama cuc bo."
    )
    parser.add_argument(
        "--text",
        type=str,
        default="Vệt ố nước và bong tróc sơn dưới mép cửa sổ.",
        help="Van ban can nhung thu.",
    )
    parser.add_argument("--model", type=str, default=None, help="Ten model Ollama.")
    parser.add_argument("--base-url", type=str, default=None, help="Dia chi Ollama.")
    args = parser.parse_args()

    with BgeM3Embedder(model=args.model, base_url=args.base_url) as embedder:
        vector = embedder.embed_query(args.text)

    print(f"Model    : {embedder.model}")
    print(f"So chieu : {len(vector)}")
    print(f"5 so dau : {[round(v, 6) for v in vector[:5]]}")


if __name__ == "__main__":
    main()
