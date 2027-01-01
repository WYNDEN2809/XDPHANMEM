# rag/src/ingest/guidelines_loader.py — Nạp bộ tài liệu hướng dẫn ban đầu từ
# rag/knowledge_base/guidelines/
# Owner: P4 · Gate: Tuần 3 · Trạng thái: active

"""Đọc và chuẩn hóa bảng nguồn hướng dẫn RAG từ ``sources.md``."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SOURCE_ID_RE = re.compile(r"^SRC-[0-9]{3}$")
DOC_ID_RE = re.compile(r"^DOC-[0-9]{2}$")
MARKDOWN_LINK_RE = re.compile(r"^\[(?P<label>[^\]]+)\]\((?P<url>[^)]+)\)$")
DOC_PAGE_RE = re.compile(r"^(?P<doc_id>DOC-[0-9]{2})\s*·\s*tr\.\s*(?P<page>[0-9]+)$")

DEFECT_HEADING_MAP: tuple[tuple[tuple[str, ...], str], ...] = (
    (("crack", "nứt tường"), "crack"),
    (("damp/seepage", "damp_seepage", "thấm nước", "ẩm mốc"), "damp_seepage"),
    (("paint peeling", "paint_peeling", "bong tróc sơn"), "paint_peeling"),
)


@dataclass(frozen=True, slots=True)
class DocumentCatalogEntry:
    """Thông tin một tài liệu gốc trong mục Danh mục tài liệu."""

    doc_id: str
    title: str
    base_url: str
    organization: str
    scope: str
    line_number: int


@dataclass(frozen=True, slots=True)
class GuidelineEntry:
    """Một đoạn hướng dẫn đã được gắn mã nguồn ``SRC-xxx`` và vị trí truy vết."""

    source_id: str
    doc_id: str
    doc_title: str
    doc_organization: str
    doc_scope: str
    defect_type: str
    defect_heading: str
    page: int
    section: str
    source_url: str
    content: str
    source_file: str
    line_number: int


@dataclass(frozen=True, slots=True)
class GuidelineCorpus:
    """Toàn bộ danh mục tài liệu và các đoạn hướng dẫn đọc từ ``sources.md``."""

    catalog: dict[str, DocumentCatalogEntry]
    entries: tuple[GuidelineEntry, ...]
    source_file: str

    def get(self, source_id: str) -> GuidelineEntry:
        """Tìm đúng một đoạn tài liệu theo mã ``SRC-xxx``."""
        normalized = source_id.strip().upper()
        for entry in self.entries:
            if entry.source_id == normalized:
                return entry
        available = ", ".join(entry.source_id for entry in self.entries)
        raise KeyError(
            f"Khong tim thay ma nguon '{source_id}'. Cac ma hop le: {available}"
        )


def repo_root() -> Path:
    """Trả về đường dẫn thư mục gốc kho mã nguồn ``XDPHANMEM``."""
    return Path(__file__).resolve().parents[3]


def default_sources_path() -> Path:
    """Trả về đường dẫn mặc định đến ``rag/knowledge_base/guidelines/sources.md``."""
    return repo_root() / "rag" / "knowledge_base" / "guidelines" / "sources.md"


def _to_repo_relative_posix(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(repo_root().resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def _split_markdown_row(line: str) -> list[str] | None:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return None
    cells = [cell.strip() for cell in stripped[1:-1].split("|")]
    return cells


def _is_separator_row(cells: list[str]) -> bool:
    return all(re.fullmatch(r":?-{3,}:?", cell) is not None for cell in cells)


def _parse_markdown_link(cell: str, *, line_number: int) -> tuple[str, str]:
    match = MARKDOWN_LINK_RE.match(cell.strip())
    if not match:
        raise ValueError(
            f"Dong {line_number}: khong doc duoc lien ket markdown tu '{cell}'."
        )
    return match.group("label").strip(), match.group("url").strip()


def _resolve_defect_type(heading: str) -> str | None:
    lowered = heading.lower()
    for keywords, defect_type in DEFECT_HEADING_MAP:
        if any(keyword in lowered for keyword in keywords):
            return defect_type
    return None


def load_guidelines(sources_path: Path | str | None = None) -> GuidelineCorpus:
    """Đọc bảng nguồn trong ``sources.md`` thành danh mục và danh sách ``GuidelineEntry``.

    Kiểm tra tính hợp lệ của mã nguồn ``SRC-xxx``, chống trùng mã ngay khi đọc,
    và giữ lại số dòng ``line_number`` để truy ngược trực tiếp tới tệp gốc.
    """
    path = Path(sources_path) if sources_path is not None else default_sources_path()
    if not path.is_file():
        raise FileNotFoundError(f"Khong tim thay tep nguon RAG: {path}")

    source_file = _to_repo_relative_posix(path)
    lines = path.read_text(encoding="utf-8").splitlines()

    catalog: dict[str, DocumentCatalogEntry] = {}
    entries: list[GuidelineEntry] = []
    seen_source_ids: set[str] = set()

    current_heading = ""
    current_defect_type: str | None = None
    in_catalog = False

    for line_number, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            current_heading = stripped[3:].strip()
            in_catalog = "danh mục tài liệu" in current_heading.lower()
            current_defect_type = (
                None if in_catalog else _resolve_defect_type(current_heading)
            )
            continue

        cells = _split_markdown_row(raw_line)
        if cells is None or _is_separator_row(cells):
            continue

        if in_catalog:
            if len(cells) != 4 or cells[0].lower() == "mã":
                continue
            doc_id = cells[0]
            if not DOC_ID_RE.match(doc_id):
                raise ValueError(
                    f"Dong {line_number}: ma tai lieu khong hop le '{doc_id}'."
                )
            title, base_url = _parse_markdown_link(cells[1], line_number=line_number)
            if doc_id in catalog:
                raise ValueError(f"Dong {line_number}: trung ma tai lieu '{doc_id}'.")
            catalog[doc_id] = DocumentCatalogEntry(
                doc_id=doc_id,
                title=title,
                base_url=base_url,
                organization=cells[2],
                scope=cells[3],
                line_number=line_number,
            )
            continue

        if current_defect_type is None:
            continue

        if len(cells) != 4 or cells[0].lower() == "mã nguồn":
            continue

        source_id = cells[0]
        if not SOURCE_ID_RE.match(source_id):
            raise ValueError(
                f"Dong {line_number}: ma nguon khong dung dinh dang SRC-xxx: '{source_id}'."
            )
        if source_id in seen_source_ids:
            raise ValueError(f"Dong {line_number}: trung ma nguon '{source_id}'.")

        doc_page_label, source_url = _parse_markdown_link(
            cells[1], line_number=line_number
        )
        doc_page_match = DOC_PAGE_RE.match(doc_page_label)
        if not doc_page_match:
            raise ValueError(
                f"Dong {line_number}: khong doc duoc DOC-xx va so trang tu '{doc_page_label}'."
            )

        doc_id = doc_page_match.group("doc_id")
        page = int(doc_page_match.group("page"))
        if page <= 0:
            raise ValueError(f"Dong {line_number}: so trang phai lon hon 0.")

        doc_entry = catalog.get(doc_id)
        if doc_entry is None:
            raise ValueError(
                f"Dong {line_number}: ma tai lieu '{doc_id}' chua khai bao trong Danh muc tai lieu."
            )

        section = cells[2]
        content = cells[3]
        if not section or not content:
            raise ValueError(
                f"Dong {line_number}: thieu vi tri doan hoac noi dung cho '{source_id}'."
            )

        seen_source_ids.add(source_id)
        entries.append(
            GuidelineEntry(
                source_id=source_id,
                doc_id=doc_id,
                doc_title=doc_entry.title,
                doc_organization=doc_entry.organization,
                doc_scope=doc_entry.scope,
                defect_type=current_defect_type,
                defect_heading=current_heading,
                page=page,
                section=section,
                source_url=source_url,
                content=content,
                source_file=source_file,
                line_number=line_number,
            )
        )

    if not entries:
        raise ValueError(f"Khong doc duoc doan huong dan nao tu '{source_file}'.")

    return GuidelineCorpus(
        catalog=catalog,
        entries=tuple(entries),
        source_file=source_file,
    )


def lookup_guideline(
    source_id: str,
    sources_path: Path | str | None = None,
) -> GuidelineEntry:
    """Mở đúng đoạn tài liệu theo mã nguồn ``SRC-xxx`` từ ``sources.md``."""
    corpus = load_guidelines(sources_path=sources_path)
    return corpus.get(source_id)


def _format_entry(entry: GuidelineEntry) -> str:
    return (
        f"Ma nguon   : {entry.source_id}\n"
        f"Tai lieu   : {entry.doc_id} — {entry.doc_title} ({entry.doc_organization})\n"
        f"Nhom loi   : {entry.defect_type} ({entry.defect_heading})\n"
        f"Trang PDF  : tr. {entry.page}\n"
        f"Vi tri     : {entry.section}\n"
        f"Lien ket   : {entry.source_url}\n"
        f"Tep nguon  : {entry.source_file}:{entry.line_number}\n"
        f"Noi dung   : {entry.content}"
    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Doc bang nguon RAG trong sources.md va tra cuu theo ma SRC-xxx."
    )
    parser.add_argument(
        "--sources",
        type=Path,
        default=None,
        help="Duong dan toi tep sources.md (mac dinh: rag/knowledge_base/guidelines/sources.md).",
    )
    parser.add_argument(
        "--show",
        type=str,
        default=None,
        help="Ma nguon can mo chi tiet (vi du: SRC-006).",
    )
    args = parser.parse_args()

    corpus = load_guidelines(args.sources)
    if args.show:
        print(_format_entry(corpus.get(args.show)))
        return

    print(
        f"Da nap {len(corpus.entries)} doan tu {corpus.source_file} "
        f"({len(corpus.catalog)} tai lieu goc)."
    )
    for entry in corpus.entries:
        print(
            f"- {entry.source_id} | {entry.defect_type:<13} | "
            f"{entry.doc_id} tr.{entry.page:<3} | dong {entry.line_number:<2} | {entry.section}"
        )


if __name__ == "__main__":
    main()
