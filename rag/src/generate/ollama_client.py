"""Sinh nhận xét có trích nguồn qua API chat cục bộ của Ollama."""

import json
import re
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import httpx
from jsonschema import Draft202012Validator

from ..config import GenerationConfig
from ..retrieve.retriever import MAX_CONTEXT
from ..store.chroma_client import StoredChunkMatch

RAG_DIR = Path(__file__).resolve().parents[2]
SCHEMA = json.loads(
    (RAG_DIR / "schemas/report_schema.json").read_text(encoding="utf-8")
)
PROMPT = (RAG_DIR / "prompts/report_vi.md").read_text(encoding="utf-8")
BASE_PROMPT, *SECTIONS = PROMPT.split("\n## ")
GUIDANCE = dict(section.split("\n", 1) for section in SECTIONS)


# Không gửi các đáp án mẫu trong schema cho mô hình.
def draft_schema(context: Sequence[StoredChunkMatch]) -> dict:
    """Tận dụng mục trong tài liệu để tách dấu hiệu khỏi hướng dẫn khảo sát."""

    # Mỗi nhóm lấy dấu hiệu có cosine cao nhất. Ghép Possible Causes
    # cùng mục của tài liệu, vẫn cho phép hướng dẫn đo từ tài liệu khác.
    symptoms = {}
    for match in context:
        if "Symptoms/Phenomenon" in match.section:
            symptoms.setdefault(match.defect_type, match)
    sections = {(m.doc_id, m.section.split(" · ")[0]) for m in symptoms.values()}
    guidance = {
        m.source_id
        for m in context
        if "Symptoms/Phenomenon" not in m.section
        and (
            "Possible Causes" not in m.section
            or (m.doc_id, m.section.split(" · ")[0]) in sections
        )
    }

    def references(ids: set[str], *, require_all: bool = False) -> dict:
        ids = ids or {m.source_id for m in context}
        count = min(len(ids), 2)
        return {
            "type": "array",
            "minItems": count if require_all else 1,
            "maxItems": count,
            "uniqueItems": True,
            "items": {"type": "string", "enum": sorted(ids)},
        }

    fields = {
        "reasoning": {"type": "string"},
        "reasoning_sources": references(
            {m.source_id for m in symptoms.values()}, require_all=True
        ),
        "recommendation": {"type": "string"},
        "recommendation_sources": references(guidance),
        "confidence": {"type": "string"},
    }
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


@dataclass(frozen=True)
class GenerationResult:
    model_version: str
    prompt_version: str
    latency_ms: float
    report: dict


def resolve_model(client: httpx.Client, config: GenerationConfig) -> str:
    """Chỉ dùng tag cài sẵn có đúng mức lượng tử hóa đã cấu hình."""
    tags = client.get("/api/tags").raise_for_status().json()["models"]
    explicit = f"{config.model}-instruct-{config.quantization.replace('Q', 'q')}"
    for candidate in (explicit, config.model):
        for tag in tags:
            if (
                tag["name"].lower() == candidate.lower()
                and tag["details"]["quantization_level"] == config.quantization
            ):
                return tag["name"]
    raise RuntimeError(
        f"Thiếu mô hình {config.quantization}. Chạy ollama pull {explicit}"
    )


def generate_report(
    client: httpx.Client,
    config: GenerationConfig,
    model: str,
    *,
    image_id: str,
    defect_types: Sequence[str],
    query: str,
    measurement_status: str,
    matches: Sequence[StoredChunkMatch],
) -> GenerationResult:
    """Tạo nháp khi chưa có thang phân mức hoặc số đo độc lập."""
    if not image_id.strip() or not query.strip() or not matches:
        raise ValueError("Cần mã ảnh, truy vấn và ít nhất một đoạn hướng dẫn.")
    if measurement_status not in GUIDANCE:
        raise ValueError("Chỉ hỗ trợ mẫu chưa có số đo hoặc không cần đo.")
    context = matches[:MAX_CONTEXT]
    passages = "\n".join(f"{m.source_id}: {m.content}" for m in context)
    relevant = [m for m in context if m.defect_type in defect_types]
    if not relevant:
        raise ValueError("Không có hướng dẫn cùng nhóm khuyết tật trong ngữ cảnh.")
    schema = draft_schema(relevant)
    payload = {
        "model": model,
        "stream": False,
        "format": schema,
        "options": {"temperature": config.temperature, "seed": 42},
        "messages": [
            {"role": "system", "content": BASE_PROMPT + GUIDANCE[measurement_status]},
            {
                "role": "user",
                "content": (
                    f"Tài liệu tham khảo:\n{passages}\n\nCâu hỏi {image_id} ({measurement_status}):\n"
                    f"{query}\nViết ngắn gọn. Chỉ ghi mã nguồn trong các mảng *_sources."
                ),
            },
        ],
    }
    start = time.perf_counter()
    response = client.post("/api/chat", json=payload, timeout=config.timeout_seconds)
    data = response.raise_for_status().json()
    latency = (time.perf_counter() - start) * 1000
    if not data.get("done") or data.get("done_reason") == "length":
        raise RuntimeError("Ollama trả về nhận xét chưa hoàn tất.")
    draft = json.loads(data["message"]["content"])
    Draft202012Validator(schema).validate(draft)
    if any(
        not draft[key].strip() for key in ("reasoning", "recommendation", "confidence")
    ):
        raise ValueError("Qwen trả về trường nhận xét trống.")

    # Chỉ chấp nhận mã thật xuất hiện trong các đoạn đã gửi.
    citations = set()
    for field in ("reasoning", "recommendation"):
        refs = draft.pop(f"{field}_sources")
        citations.update(refs)
        draft[field] = f"{draft[field].strip()} ({', '.join(refs)})"
    inline = set(re.findall(r"\bSRC-\d+\b", " ".join(draft.values())))
    if inline != citations:
        raise ValueError("Mã nguồn trong nhận xét không khớp với trích dẫn.")
    report = {
        "image_id": image_id,
        **draft,
        "sources": sorted(citations),
        "severity": "unknown",
        "review_required": True,
        "measurement_status": measurement_status,
        "width_mm": None,
    }
    Draft202012Validator(SCHEMA).validate(report)
    return GenerationResult(
        data["model"], config.prompt_version, round(latency, 1), report
    )
