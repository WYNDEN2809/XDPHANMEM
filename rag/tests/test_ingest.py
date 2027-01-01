"""Kiểm thử đơn vị cho nạp bảng nguồn ``sources.md`` và chia đoạn cố định mã."""

from __future__ import annotations

from pathlib import Path

import pytest

from rag.src.ingest import (
    build_guideline_chunks,
    chunk_guideline_entry,
    default_sources_path,
    load_guidelines,
    lookup_guideline,
)


def test_load_guidelines_reads_all_11_sources() -> None:
    corpus = load_guidelines()

    assert set(corpus.catalog.keys()) == {"DOC-01", "DOC-02", "DOC-03"}
    assert len(corpus.entries) == 11
    assert [entry.source_id for entry in corpus.entries] == [
        f"SRC-{idx:03d}" for idx in range(1, 12)
    ]
    assert corpus.source_file == "rag/knowledge_base/guidelines/sources.md"


def test_guideline_metadata_and_line_numbers_match_sources_md() -> None:
    sources_path = default_sources_path()
    lines = sources_path.read_text(encoding="utf-8").splitlines()
    corpus = load_guidelines(sources_path)

    for entry in corpus.entries:
        # Số dòng phải trỏ chính xác đến dòng bảng chứa mã SRC-xxx tương ứng.
        assert f"| {entry.source_id} |" in lines[entry.line_number - 1]
        assert entry.source_file == "rag/knowledge_base/guidelines/sources.md"
        assert entry.page > 0
        assert entry.source_url.endswith(f"#page={entry.page}")

    src_001 = corpus.get("SRC-001")
    assert src_001.doc_id == "DOC-01"
    assert src_001.defect_type == "crack"
    assert src_001.page == 6
    assert "3.2.1(b)(iii)" in src_001.section

    src_005 = corpus.get("SRC-005")
    assert src_005.doc_id == "DOC-03"
    assert src_005.defect_type == "crack"
    assert src_005.page == 281
    assert "3.6.5" in src_005.section

    src_006 = corpus.get("SRC-006")
    assert src_006.doc_id == "DOC-01"
    assert src_006.defect_type == "damp_seepage"
    assert src_006.page == 5

    src_010 = corpus.get("SRC-010")
    assert src_010.doc_id == "DOC-02"
    assert src_010.defect_type == "paint_peeling"
    assert src_010.page == 33


def test_lookup_guideline_is_case_insensitive_and_rejects_unknown() -> None:
    entry = lookup_guideline("src-009")
    assert entry.source_id == "SRC-009"
    assert entry.defect_type == "paint_peeling"
    assert entry.doc_id == "DOC-01"
    assert entry.page == 5

    with pytest.raises(KeyError, match="SRC-999"):
        lookup_guideline("SRC-999")


def test_build_guideline_chunks_produces_11_deterministic_chroma_chunks() -> None:
    chunks_first = build_guideline_chunks()
    chunks_second = build_guideline_chunks()

    assert len(chunks_first) == 11
    assert chunks_first == chunks_second
    assert [chunk.chunk_id for chunk in chunks_first] == [
        f"SRC-{idx:03d}" for idx in range(1, 12)
    ]

    required_keys = {
        "chunk_id",
        "source_id",
        "doc_id",
        "doc_title",
        "defect_type",
        "defect_heading",
        "page",
        "section",
        "source_url",
        "source_file",
        "line_number",
        "content",
        "content_sha256",
        "chunk_index",
        "total_chunks",
    }

    for chunk in chunks_first:
        metadata = chunk.to_chroma_metadata()
        assert set(metadata.keys()) == required_keys
        # ChromaDB chỉ chấp nhận kiểu nguyên thủy cho giá trị metadata.
        assert all(isinstance(value, (str, int, float, bool)) for value in metadata.values())
        assert chunk.source_id in chunk.embed_text
        assert chunk.content in chunk.embed_text


def test_chunk_guideline_entry_splits_long_content_deterministically() -> None:
    entry = lookup_guideline("SRC-002")
    chunks = chunk_guideline_entry(entry, max_chars=70)

    assert len(chunks) >= 2
    assert [chunk.chunk_id for chunk in chunks] == [
        f"SRC-002#c{idx:02d}" for idx in range(1, len(chunks) + 1)
    ]
    assert all(chunk.total_chunks == len(chunks) for chunk in chunks)
    assert all(chunk.source_id == "SRC-002" for chunk in chunks)


def test_load_guidelines_rejects_duplicate_source_id(tmp_path: Path) -> None:
    duplicate_md = tmp_path / "sources.md"
    duplicate_md.write_text(
        (
            "## Danh mục tài liệu\n"
            "| Mã | Tài liệu gốc | Cơ quan | Phạm vi sử dụng |\n"
            "|---|---|---|---|\n"
            "| DOC-01 | [Test Doc](https://example.com/doc1.pdf) | Org | Scope |\n"
            "\n"
            "## 1. Nứt tường (Crack)\n"
            "| Mã nguồn | Tài liệu và trang PDF | Vị trí đoạn hướng dẫn | Nội dung dùng cho RAG |\n"
            "|---|---|---|---|\n"
            "| SRC-001 | [DOC-01 · tr. 1](https://example.com/doc1.pdf#page=1) | Sec 1 | Noi dung A. |\n"
            "| SRC-001 | [DOC-01 · tr. 2](https://example.com/doc1.pdf#page=2) | Sec 2 | Noi dung B. |\n"
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="trung ma nguon"):
        load_guidelines(duplicate_md)
