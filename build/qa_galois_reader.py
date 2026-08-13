from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "reader" / "00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf"
ORIGINAL = (
    ROOT
    / "source"
    / "diplomatic"
    / "GAL1897_1897_SOURCE_FAITHFUL_CANDIDATE_P13R_AUDIT_BUILD.pdf"
)
REPORT = ROOT / "evidence" / "READER_STRUCTURAL_QA.json"


def content_hash(page) -> str:
    contents = page.get_contents()
    data = b"" if contents is None else contents.get_data()
    return hashlib.sha256(data).hexdigest().upper()


def font_names(page) -> list[str]:
    resources = page.get("/Resources")
    if resources is None:
        return []
    resources = resources.get_object()
    fonts = resources.get("/Font")
    if fonts is None:
        return []
    fonts = fonts.get_object()
    names: list[str] = []
    for _, ref in fonts.items():
        font = ref.get_object()
        base = font.get("/BaseFont")
        if base:
            names.append(str(base))
    return sorted(set(names))


def flatten_outline(items) -> list[str]:
    titles: list[str] = []
    for item in items:
        if isinstance(item, list):
            titles.extend(flatten_outline(item))
        else:
            title = getattr(item, "title", None)
            if title:
                titles.append(str(title))
    return titles


def main() -> None:
    final_reader = PdfReader(str(FINAL))
    original_reader = PdfReader(str(ORIGINAL))
    if final_reader.is_encrypted:
        raise RuntimeError("Final reader must not be encrypted")
    if len(final_reader.pages) != 100:
        raise RuntimeError(f"Expected 100 final pages, found {len(final_reader.pages)}")
    if len(original_reader.pages) != 78:
        raise RuntimeError(f"Expected 78 diplomatic pages, found {len(original_reader.pages)}")

    diplomatic_checks = []
    for index, original_page in enumerate(original_reader.pages):
        final_page = final_reader.pages[index + 4]
        original_hash = content_hash(original_page)
        final_hash = content_hash(final_page)
        original_text = original_page.extract_text() or ""
        final_text = final_page.extract_text() or ""
        same_boxes = (
            tuple(float(x) for x in original_page.mediabox)
            == tuple(float(x) for x in final_page.mediabox)
            and tuple(float(x) for x in original_page.cropbox)
            == tuple(float(x) for x in final_page.cropbox)
        )
        diplomatic_checks.append(
            {
                "diplomatic_page": index + 1,
                "final_page": index + 5,
                "content_stream_sha256": original_hash,
                "content_stream_identical": original_hash == final_hash,
                "extracted_text_identical": original_text == final_text,
                "page_boxes_identical": same_boxes,
            }
        )

    front_text = "\n".join((final_reader.pages[i].extract_text() or "") for i in range(4))
    supplement_text = "\n".join(
        (final_reader.pages[i].extract_text() or "") for i in range(82, 100)
    )
    metadata = {str(k): str(v) for k, v in (final_reader.metadata or {}).items()}
    outline_titles = flatten_outline(final_reader.outline)
    annotations = final_reader.pages[1].get("/Annots") or []
    link_count = 0
    for ref in annotations:
        annotation = ref.get_object()
        if str(annotation.get("/Subtype")) == "/Link":
            link_count += 1

    blank_candidates = []
    unexpected_blank_candidates = []
    page_text_lengths = []
    page_content_lengths = []
    page_fonts = []
    for idx, page in enumerate(final_reader.pages, start=1):
        text_len = len((page.extract_text() or "").strip())
        contents = page.get_contents()
        content_len = len(b"" if contents is None else contents.get_data())
        fonts = font_names(page)
        page_text_lengths.append(text_len)
        page_content_lengths.append(content_len)
        page_fonts.append(fonts)
        if text_len == 0 and content_len < 100:
            blank_candidates.append(idx)
            diplomatic_index = idx - 5
            inherited_blank = False
            if 0 <= diplomatic_index < len(original_reader.pages):
                original_page = original_reader.pages[diplomatic_index]
                original_contents = original_page.get_contents()
                original_content_len = len(
                    b"" if original_contents is None else original_contents.get_data()
                )
                inherited_blank = (
                    len((original_page.extract_text() or "").strip()) == 0
                    and original_content_len < 100
                )
            if not inherited_blank:
                unexpected_blank_candidates.append(idx)

    assertions = {
        "page_count_100": len(final_reader.pages) == 100,
        "diplomatic_page_count_78": len(original_reader.pages) == 78,
        "all_diplomatic_content_streams_identical": all(
            row["content_stream_identical"] for row in diplomatic_checks
        ),
        "all_diplomatic_extracted_text_identical": all(
            row["extracted_text_identical"] for row in diplomatic_checks
        ),
        "all_diplomatic_page_boxes_identical": all(
            row["page_boxes_identical"] for row in diplomatic_checks
        ),
        "front_contains_exact_doi": "10.5281/zenodo.21923857" in front_text,
        "front_contains_concept_doi": "10.5281/zenodo.21923856" in front_text,
        "front_contains_audit_result": "74 / 74" in front_text,
        "supplement_contains_critical_count": "36 proved" in supplement_text,
        "supplement_contains_deferred_scope": "21 explicitly deferred" in supplement_text,
        "metadata_contains_exact_doi": metadata.get("/DOI") == "10.5281/zenodo.21923857",
        "metadata_contains_concept_doi": metadata.get("/ConceptDOI") == "10.5281/zenodo.21923856",
        "outline_has_required_sections": {
            "1897 diplomatic transcription",
            "GPT critical supplement",
            "Validation and provenance",
        }.issubset(set(outline_titles)),
        "contents_page_has_four_internal_links": link_count == 4,
        "no_unexpected_structurally_blank_pages": not unexpected_blank_candidates,
        "not_encrypted": not final_reader.is_encrypted,
    }
    if not all(assertions.values()):
        failed = [name for name, passed in assertions.items() if not passed]
        raise RuntimeError(f"Reader structural QA failed: {failed}")

    report = {
        "schema_version": 1,
        "final_reader": str(FINAL),
        "source_diplomatic_pdf": str(ORIGINAL),
        "assertions": assertions,
        "page_count": len(final_reader.pages),
        "front_pages": 4,
        "diplomatic_pages": 78,
        "supplement_pages": 18,
        "outline_titles": outline_titles,
        "contents_internal_link_count": link_count,
        "blank_candidates": blank_candidates,
        "unexpected_blank_candidates": unexpected_blank_candidates,
        "page_text_lengths": page_text_lengths,
        "page_content_stream_lengths": page_content_lengths,
        "page_fonts": page_fonts,
        "diplomatic_identity_checks": diplomatic_checks,
        "metadata": metadata,
        "result": "PASS",
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "PASS", "assertions": assertions}, indent=2))


if __name__ == "__main__":
    main()
