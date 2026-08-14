from __future__ import annotations

import csv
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
POST_P13 = ROOT / "evidence" / "post_p13" / "r2_authority" / "ledgers"
REPORT = ROOT / "evidence" / "READER_STRUCTURAL_QA.json"
EXACT_DOI = "10.5281/zenodo.21925876"
CONCEPT_DOI = "10.5281/zenodo.21923856"
R1_EXACT_DOI = "10.5281/zenodo.21923857"


def rows(name: str) -> list[dict[str, str]]:
    with (POST_P13 / name).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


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
    names: list[str] = []
    for _, ref in fonts.get_object().items():
        base = ref.get_object().get("/BaseFont")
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
    if len(original_reader.pages) != 78:
        raise RuntimeError(f"Expected 78 diplomatic pages, found {len(original_reader.pages)}")
    if len(final_reader.pages) <= 82:
        raise RuntimeError("Final reader has no derived critical supplement")
    supplement_pages = len(final_reader.pages) - 82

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
        (final_reader.pages[i].extract_text() or "")
        for i in range(82, len(final_reader.pages))
    )
    all_text = front_text + "\n" + supplement_text
    metadata = {str(k): str(v) for k, v in (final_reader.metadata or {}).items()}
    outline_titles = flatten_outline(final_reader.outline)
    contents_annotations = final_reader.pages[1].get("/Annots") or []
    contents_link_count = sum(
        str(ref.get_object().get("/Subtype")) == "/Link" for ref in contents_annotations
    )
    all_link_count = 0
    for page in final_reader.pages:
        for ref in page.get("/Annots") or []:
            all_link_count += str(ref.get_object().get("/Subtype")) == "/Link"

    errata = rows("CRITICAL_ERRATA_CATALOGUE.csv")
    tasks = rows("MASTER_21_TASK_LEDGER.csv")
    open_records = rows("OPEN_AFTER_21_TASKS.csv")
    prior_notice = rows("BIBLIOGRAPHIC_PRIOR_NOTICE_MATRIX.csv")
    status_counts: dict[str, int] = {}
    for row in tasks:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    exact_open = {"W01-U001", "W01-U002", "W01-U003"}

    blank_candidates = []
    unexpected_blank_candidates = []
    page_text_lengths = []
    page_content_lengths = []
    page_fonts = []
    page_boxes = []
    for idx, page in enumerate(final_reader.pages, start=1):
        text_len = len((page.extract_text() or "").strip())
        contents = page.get_contents()
        content_len = len(b"" if contents is None else contents.get_data())
        page_text_lengths.append(text_len)
        page_content_lengths.append(content_len)
        page_fonts.append(font_names(page))
        page_boxes.append([round(float(x), 3) for x in page.mediabox])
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

    required_outlines = {
        "Identité de la publication",
        "Sommaire",
        "Portée de la publication",
        "Vérification de l’édition",
        "Transcription diplomatique de 1897",
        "Notes critiques et corrections",
        "Comment lire ces notes",
        "Corrections et précisions",
        "Résultats de l’examen approfondi",
        "Ce que nous ne savons pas",
        "Préparation de l’édition",
    }
    stale_phrases = (
        "21 explicitly deferred",
        "21 openly deferred",
        "Deferred proof-repair",
        "18-page critical supplement",
        "reader is 100 pages",
        "GPT Critical Note [",
        "POST-P13-A",
        "P13-D00",
        "Status:",
        "Evidence:",
        "9/8/2/2",
    )
    assertions = {
        "page_count_is_dynamic_sum": len(final_reader.pages) == 4 + 78 + supplement_pages,
        "derived_supplement_present": supplement_pages > 0,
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
        "front_contains_exact_doi": EXACT_DOI in front_text,
        "front_contains_concept_doi": CONCEPT_DOI in front_text,
        "front_contains_human_validation_banner": "TRANSCRIPTION ET NOTES CRITIQUES : VÉRIFIÉES" in front_text,
        "supplement_contains_exact_doi": EXACT_DOI in supplement_text,
        "supplement_contains_human_scope": all(
            token in supplement_text
            for token in (
                "trente-six erreurs",
                "vingt et une questions",
                "deux affirmations ont dû être rejetées",
                "Trois lectures iconographiques héritées demeurent ouvertes",
            )
        ),
        "supplement_contains_three_human_open_titles": all(
            title in supplement_text
            for title in (
                "La signature pâle sous le portrait",
                "Deux images du portrait, une relation encore inconnue",
                "La devise difficile à lire de l’ornement d’éditeur",
            )
        ),
        "frozen_ledgers_exact": (
            len(errata) == 36
            and all(row["critical_layer_state"] == "closed" for row in errata)
            and all(row["diplomatic_layer_mutated"] == "no" for row in errata)
            and len(tasks) == 21
            and status_counts
            == {
                "repaired": 10,
                "proved": 9,
                "rejected": 2,
            }
            and {row["record_id"] for row in open_records} == exact_open
            and len(prior_notice) == 52
        ),
        "stale_deferred_and_fixed_page_claims_absent": not any(
            phrase in all_text for phrase in stale_phrases
        ),
        "internal_task_codes_not_used_as_headings": not any(
            f"GPT Critical Note [{task_id}]" in all_text
            for task_id in (row["task_id"] for row in tasks)
        ),
        "r1_exact_doi_absent": R1_EXACT_DOI not in all_text,
        "metadata_contains_exact_doi": metadata.get("/DOI") == EXACT_DOI,
        "metadata_contains_concept_doi": metadata.get("/ConceptDOI") == CONCEPT_DOI,
        "metadata_is_human_facing": (
            metadata.get("/Title")
            == "Évariste Galois — Œuvres mathématiques (1897) : transcription diplomatique, corrections et notes critiques"
            and metadata.get("/Subject")
            == "Transcription diplomatique française fidèle à la source, accompagnée de corrections et de notes critiques distinctes"
            and "GPT" not in metadata.get("/Keywords", "")
        ),
        "language_metadata_is_fr": str(final_reader.trailer["/Root"].get("/Lang")) == "fr",
        "outline_has_required_sections": required_outlines.issubset(set(outline_titles)),
        "contents_page_has_four_internal_links": contents_link_count == 4,
        "all_links_preserved": all_link_count >= 4,
        "no_unexpected_structurally_blank_pages": not unexpected_blank_candidates,
        "not_encrypted": not final_reader.is_encrypted,
    }
    if not all(assertions.values()):
        failed = [name for name, passed in assertions.items() if not passed]
        raise RuntimeError(f"Reader structural QA failed: {failed}")

    report = {
        "schema_version": 2,
        "qa_role": "structural and semantic-release assertions; visual inspection is separate",
        "final_reader": str(FINAL),
        "source_diplomatic_pdf": str(ORIGINAL),
        "assertions": assertions,
        "page_count": len(final_reader.pages),
        "front_pages": 4,
        "diplomatic_pages": 78,
        "supplement_pages": supplement_pages,
        "post_p13_counts": {
            "errata_closed": 36,
            "tasks": 21,
            "task_dispositions": status_counts,
            "open_records": sorted(exact_open),
            "prior_notice_records": 52,
        },
        "outline_titles": outline_titles,
        "contents_internal_link_count": contents_link_count,
        "all_link_annotation_count": all_link_count,
        "blank_candidates": blank_candidates,
        "unexpected_blank_candidates": unexpected_blank_candidates,
        "page_text_lengths": page_text_lengths,
        "page_content_stream_lengths": page_content_lengths,
        "page_fonts": page_fonts,
        "page_boxes": page_boxes,
        "diplomatic_identity_checks": diplomatic_checks,
        "metadata": metadata,
        "result": "PASS",
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "PASS", "assertions": assertions}, indent=2))


if __name__ == "__main__":
    main()
