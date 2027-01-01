"""Chạy hai truy vấn thử SkyInspect từ thư mục gốc repo."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import httpx
from jsonschema import ValidationError

from .config import load_rag_config
from .embed.bge_m3 import BgeM3Embedder
from .generate.ollama_client import generate_report, resolve_model
from .retrieve.retriever import retrieve
from .store.chroma_client import ChromaKnowledgeStore

# Chỉ dùng mô tả đầu vào trong examples/sample_reports.md, kèm câu hỏi cho từng ảnh.
SAMPLES = [
    {
        "image_id": "IMG-001",
        "defect_types": ("damp_seepage", "paint_peeling"),
        "measurement_status": "not_applicable",
        "query": (
            "Ảnh rõ nét cho thấy một vệt ố nước kéo dài từ mép dưới cửa sổ xuống tường. "
            "Lớp sơn trong vùng ố bong thành từng mảng. Chưa có kết quả kiểm tra tại chỗ. "
            "Vệt ố nước và bong sơn có phải dấu hiệu thấm nước không? Cần kiểm tra những vị trí nào?"
        ),
    },
    {
        "image_id": "IMG-002",
        "defect_types": ("crack",),
        "measurement_status": "missing_scale",
        "query": (
            "Ảnh cho thấy một đường nứt chạy chéo từ góc trên cửa sổ. "
            "Ảnh không có thước tham chiếu, dữ liệu hiệu chuẩn hoặc số đo độc lập. "
            "Cần khảo sát gì và đo bề rộng vết nứt như thế nào khi ảnh thiếu chuẩn đo?"
        ),
    },
]


def run_samples() -> dict:
    cfg = load_rag_config()
    store = ChromaKnowledgeStore()
    results = []
    with (
        BgeM3Embedder() as embedder,
        httpx.Client(
            base_url=cfg.ollama_base_url,
            timeout=cfg.generation.timeout_seconds,
            trust_env=False,
        ) as client,
    ):
        model = resolve_model(client, cfg.generation)
        for sample in SAMPLES:
            matches = retrieve(sample["query"], store=store, embedder=embedder)
            result = generate_report(
                client, cfg.generation, model, matches=matches, **sample
            )
            results.append(
                {
                    "query": sample["query"],
                    "top_matches": [
                        {"source_id": m.source_id, "cosine": round(m.cosine_score, 6)}
                        for m in matches
                    ],
                    **asdict(result),
                }
            )
    return {
        "embedding_model": cfg.embedding.model,
        "collection": store.collection_name,
        "count": store.count(),
        "quantization": cfg.generation.quantization,
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, help="Ghi cả hai kết quả vào tệp JSON UTF-8."
    )
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        output = json.dumps(run_samples(), ensure_ascii=False, indent=2)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        print(output)
    except (
        ValueError,
        RuntimeError,
        OSError,
        httpx.HTTPError,
        ValidationError,
        KeyError,
    ) as exc:
        parser.exit(1, f"Lỗi chạy RAG: {exc}\n")


if __name__ == "__main__":
    main()
