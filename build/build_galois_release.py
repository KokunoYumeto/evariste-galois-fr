from __future__ import annotations

import csv
import html
import re
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject, TextStringObject
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
EXACT_DOI = "10.5281/zenodo.21923857"
CONCEPT_DOI = "10.5281/zenodo.21923856"
VERSION = "2026-08-13 r1 (P13R)"

DIPLOMATIC_PDF = (
    ROOT
    / "source"
    / "diplomatic"
    / "GAL1897_1897_SOURCE_FAITHFUL_CANDIDATE_P13R_AUDIT_BUILD.pdf"
)
LEDGER_CSV = ROOT / "source" / "critical" / "ERRATA_AND_UNRESOLVED_LEDGER.csv"
VARIANTS_CSV = ROOT / "source" / "critical" / "WITNESS_VARIANTS.csv"
DEFERRED_CSV = ROOT / "source" / "critical" / "DEFERRED_AUDIT_REGISTER.csv"

BUILD_DIR = ROOT / "work_build"
FRONT_PDF = BUILD_DIR / "front_matter.pdf"
SUPPLEMENT_PDF = BUILD_DIR / "gpt_critical_supplement.pdf"
FINAL_PDF = ROOT / "reader" / "00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf"


def register_fonts() -> None:
    font_dir = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("Arial", str(font_dir / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(font_dir / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("TimesNewRoman", str(font_dir / "times.ttf")))
    pdfmetrics.registerFont(TTFont("TimesNewRoman-Bold", str(font_dir / "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("CourierNew", str(font_dir / "cour.ttf")))


def safe(value: object) -> str:
    text = "" if value is None else str(value)
    return html.escape(text).replace("\n", "<br/>")


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def supplement_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="SupplementTitle",
            parent=styles["Title"],
            fontName="Arial-Bold",
            fontSize=23,
            leading=28,
            textColor=colors.HexColor("#17365D"),
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SupplementSubtitle",
            parent=styles["Normal"],
            fontName="Arial",
            fontSize=11.5,
            leading=16,
            textColor=colors.HexColor("#40566F"),
            alignment=TA_CENTER,
            spaceAfter=15,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading1"],
            fontName="Arial-Bold",
            fontSize=17,
            leading=21,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=8,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Record",
            parent=styles["Heading2"],
            fontName="Arial-Bold",
            fontSize=12.2,
            leading=15,
            textColor=colors.HexColor("#1E4E79"),
            keepWithNext=True,
            spaceBefore=10,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyUnicode",
            parent=styles["BodyText"],
            fontName="TimesNewRoman",
            fontSize=9.4,
            leading=13.1,
            textColor=colors.HexColor("#202020"),
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Field",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8.5,
            leading=11.5,
            leftIndent=5 * mm,
            firstLineIndent=-5 * mm,
            spaceAfter=3,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Small",
            parent=styles["BodyText"],
            fontName="Arial",
            fontSize=8,
            leading=10.5,
            textColor=colors.HexColor("#4C4C4C"),
            spaceAfter=4,
        )
    )
    return styles


def supplement_page(canvas_obj: canvas.Canvas, doc: BaseDocTemplate) -> None:
    canvas_obj.saveState()
    width, height = A4
    canvas_obj.setStrokeColor(colors.HexColor("#C8D3DF"))
    canvas_obj.line(20 * mm, 16 * mm, width - 20 * mm, 16 * mm)
    canvas_obj.setFont("Arial", 7.5)
    canvas_obj.setFillColor(colors.HexColor("#52677D"))
    canvas_obj.drawString(20 * mm, 10 * mm, "Évariste Galois — GPT critical supplement")
    canvas_obj.drawRightString(
        width - 20 * mm, 10 * mm, f"Supplement page {doc.page} · {EXACT_DOI}"
    )
    canvas_obj.restoreState()


def build_supplement(
    ledger: list[dict[str, str]],
    variants: list[dict[str, str]],
    deferred: list[dict[str, str]],
) -> int:
    styles = supplement_styles()
    width, height = A4
    frame = Frame(
        20 * mm,
        20 * mm,
        width - 40 * mm,
        height - 38 * mm,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc = BaseDocTemplate(
        str(SUPPLEMENT_PDF),
        pagesize=A4,
        title="Évariste Galois — GPT Critical Supplement",
        author="Manuscript Typesetting Project with OpenAI Codex",
        subject="Critical apparatus to the source-faithful transcription of the 1897 Oeuvres mathématiques",
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
    )
    doc.addPageTemplates(PageTemplate(id="supplement", frames=[frame], onPage=supplement_page))

    proved = [row for row in ledger if row.get("source_disposition") == "source_error"]
    unresolved = [row for row in ledger if row.get("source_disposition") != "source_error"]
    story = [
        Spacer(1, 18 * mm),
        Paragraph("GPT Critical Supplement", styles["SupplementTitle"]),
        Paragraph(
            "to Évariste Galois, <i>Œuvres mathématiques</i> (Paris, 1897)",
            styles["SupplementSubtitle"],
        ),
        HRFlowable(width="70%", thickness=0.8, color=colors.HexColor("#7C93AA")),
        Spacer(1, 8 * mm),
        Paragraph(
            f"Exact release DOI: <b>{EXACT_DOI}</b><br/>"
            f"Stable concept DOI: <b>{CONCEPT_DOI}</b><br/>"
            f"Release: <b>{VERSION}</b>",
            styles["SupplementSubtitle"],
        ),
        Spacer(1, 4 * mm),
        Paragraph(
            "This supplement publishes the bounded critical findings produced during the "
            "web-session transcription and audit. It is deliberately separate from the "
            "diplomatic text: the 1897 printed form remains unchanged in the reader, while "
            "each correction, counterexample, missing hypothesis, or unresolved reading is "
            "identified here by a stable record ID and evidence pointer.",
            styles["BodyUnicode"],
        ),
        Paragraph(
            f"Published state: <b>{len(proved)} proved printed or mathematical source-error "
            f"records</b>, <b>{len(unresolved)} unresolved readings/topology records</b>, "
            f"<b>{len(variants)} witness/editorial variants</b>, and "
            f"<b>{len(deferred)} explicitly deferred proof-repair or provenance tasks</b>. "
            "Deferred work is disclosed scope, not a human-review gate.",
            styles["BodyUnicode"],
        ),
        PageBreak(),
        Paragraph("1. Proved critical records", styles["Section"]),
        Paragraph(
            "The following records have source disposition <b>source_error</b>. The field "
            "‘Critical form or repair’ is the web session’s bounded correction or repair; it "
            "was not silently substituted into the diplomatic 1897 layer.",
            styles["BodyUnicode"],
        ),
    ]

    def add_record(row: dict[str, str]) -> None:
        rid = row.get("record_id") or "UNNAMED"
        coords = f"PDF {row.get('pdf_pages', '')} / {row.get('jp2_leaves', '')}".strip(" /")
        story.append(Paragraph(f"{safe(rid)} — {safe(coords)}", styles["Record"]))
        for label, key in [
            ("Region", "region"),
            ("Diplomatic form", "diplomatic_form_or_description"),
            ("Critical form or repair", "critical_form_or_alternatives_not_applied"),
            ("Classification", "classification"),
            ("Proof status", "proof_status"),
            ("Editorial instruction", "editorial_instruction"),
            ("Certificate", "proof_artifact"),
        ]:
            value = row.get(key, "")
            if value:
                story.append(
                    Paragraph(
                        f"<b>{label}:</b> {safe(value)}",
                        styles["Field"],
                    )
                )
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    for record in proved:
        add_record(record)

    story.extend(
        [
            PageBreak(),
            Paragraph("2. Unresolved readings and topology", styles["Section"]),
            Paragraph(
                "These records remain unresolved by design. No character, formula, or page "
                "topology is guessed merely to make the edition look complete.",
                styles["BodyUnicode"],
            ),
        ]
    )
    for record in unresolved:
        add_record(record)

    story.extend(
        [
            PageBreak(),
            Paragraph("3. Witness and editorial variants", styles["Section"]),
            Paragraph(
                "Variants from other witnesses are preserved as evidence and are not fused "
                "into the 1897 target witness.",
                styles["BodyUnicode"],
            ),
        ]
    )
    for row in variants:
        rid = row.get("record_id") or row.get("variant_id") or "VARIANT"
        story.append(Paragraph(safe(rid), styles["Record"]))
        for label, keys in [
            ("Location", ("pdf_pages", "jp2_leaves")),
            ("1897 reading", ("diplomatic_form_or_description", "target_reading")),
            ("Variant", ("witness_form_or_description", "variant_reading")),
            ("Disposition", ("source_disposition", "classification")),
            ("Evidence", ("proof_artifact", "evidence_ids")),
        ]:
            value = next((row.get(k, "") for k in keys if row.get(k, "")), "")
            if value:
                story.append(Paragraph(f"<b>{label}:</b> {safe(value)}", styles["Field"]))
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    story.extend(
        [
            PageBreak(),
            Paragraph("4. Deferred proof-repair and provenance program", styles["Section"]),
            Paragraph(
                "The web session froze the following next-stage tasks after completing the "
                "diplomatic candidate and cold re-audit. They document what this version does "
                "not yet claim: a full historical prior-notice search and complete propagation "
                "of every repaired theorem through all downstream arguments.",
                styles["BodyUnicode"],
            ),
        ]
    )
    for row in deferred:
        aid = row.get("audit_id", "TASK")
        story.append(Paragraph(safe(aid), styles["Record"]))
        for label, key in [
            ("Scope", "source_scope"),
            ("Task", "task"),
            ("Required output", "output"),
            ("Start condition", "start_condition"),
        ]:
            value = row.get(key, "")
            if value:
                story.append(Paragraph(f"<b>{label}:</b> {safe(value)}", styles["Field"]))
        story.append(HRFlowable(width="100%", thickness=0.35, color=colors.HexColor("#D7DEE6")))

    doc.build(story)
    return len(PdfReader(str(SUPPLEMENT_PDF)).pages)


def draw_wrapped(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    font: str,
    size: float,
    leading: float,
    color=colors.HexColor("#252525"),
) -> float:
    words = text.split()
    line: list[str] = []
    lines: list[str] = []
    for word in words:
        trial = " ".join(line + [word])
        if pdfmetrics.stringWidth(trial, font, size) <= width or not line:
            line.append(word)
        else:
            lines.append(" ".join(line))
            line = [word]
    if line:
        lines.append(" ".join(line))
    c.setFont(font, size)
    c.setFillColor(color)
    for item in lines:
        c.drawString(x, y, item)
        y -= leading
    return y


def front_header(c: canvas.Canvas, label: str) -> None:
    width, height = A4
    c.setFillColor(colors.HexColor("#17365D"))
    c.rect(0, height - 18 * mm, width, 18 * mm, fill=1, stroke=0)
    c.setFont("Arial-Bold", 9)
    c.setFillColor(colors.white)
    c.drawString(18 * mm, height - 11.5 * mm, label)
    c.setStrokeColor(colors.HexColor("#C8D3DF"))
    c.line(18 * mm, 16 * mm, width - 18 * mm, 16 * mm)
    c.setFont("Arial", 7.5)
    c.setFillColor(colors.HexColor("#52677D"))
    c.drawString(18 * mm, 10 * mm, f"{VERSION} · {EXACT_DOI}")


def build_front_matter(diplomatic_pages: int, supplement_pages: int) -> None:
    width, height = A4
    c = canvas.Canvas(
        str(FRONT_PDF),
        pagesize=A4,
        pageCompression=1,
        invariant=1,
    )
    c.setTitle("Évariste Galois — Œuvres mathématiques (1897): linked reader")
    c.setAuthor("Manuscript Typesetting Project with OpenAI Codex")

    # Page 1: title and publication identity.
    c.setFillColor(colors.HexColor("#17365D"))
    c.rect(0, 0, width, height, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.setFont("Arial", 10)
    c.drawCentredString(width / 2, height - 32 * mm, "MANUSCRIPT TYPESETTING PROJECT")
    c.setFillColor(colors.white)
    c.setFont("TimesNewRoman-Bold", 28)
    c.drawCentredString(width / 2, height - 62 * mm, "Évariste Galois")
    c.setFont("TimesNewRoman-Bold", 23)
    c.drawCentredString(width / 2, height - 77 * mm, "Œuvres mathématiques (1897)")
    c.setStrokeColor(colors.HexColor("#7FA6C9"))
    c.setLineWidth(1)
    c.line(40 * mm, height - 88 * mm, width - 40 * mm, height - 88 * mm)
    c.setFont("Arial", 13)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.drawCentredString(width / 2, height - 103 * mm, "Transcription diplomatique et supplément critique GPT")
    c.setFont("Arial", 10.5)
    c.drawCentredString(width / 2, height - 116 * mm, "Diplomatic transcription and GPT critical supplement")
    c.setFillColor(colors.HexColor("#EFF5FA"))
    c.roundRect(32 * mm, height - 186 * mm, width - 64 * mm, 46 * mm, 4 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#17365D"))
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 153 * mm, "Stable concept DOI")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 153 * mm, CONCEPT_DOI)
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 165 * mm, "Exact release DOI")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 165 * mm, EXACT_DOI)
    c.setFont("Arial-Bold", 10.5)
    c.drawString(40 * mm, height - 177 * mm, "Version")
    c.setFont("Arial", 10.5)
    c.drawString(89 * mm, height - 177 * mm, VERSION)
    c.setFillColor(colors.HexColor("#DCE8F3"))
    c.setFont("Arial", 9.5)
    c.drawCentredString(
        width / 2,
        29 * mm,
        "French source-faithful edition · 1897 witness preserved · public critical apparatus",
    )
    c.showPage()

    # Page 2: linked contents; link rectangles are added after merge.
    front_header(c, "CONTENTS")
    c.setFont("TimesNewRoman-Bold", 22)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "Reader contents")
    entries = [
        ("Publication scope and editorial architecture", 3, height - 65 * mm),
        ("Validation and provenance", 4, height - 88 * mm),
        ("1897 diplomatic transcription", 5, height - 111 * mm),
        ("GPT critical supplement", 5 + diplomatic_pages, height - 134 * mm),
    ]
    for title, page_no, y in entries:
        c.setFillColor(colors.HexColor("#F2F6FA"))
        c.roundRect(22 * mm, y - 9 * mm, width - 44 * mm, 15 * mm, 2.5 * mm, fill=1, stroke=0)
        c.setFont("Arial-Bold", 10.5)
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.drawString(28 * mm, y - 1 * mm, title)
        c.setFont("Arial", 10.5)
        c.drawRightString(width - 28 * mm, y - 1 * mm, str(page_no))
    c.setFont("Arial", 9)
    c.setFillColor(colors.HexColor("#52677D"))
    c.drawString(22 * mm, height - 163 * mm, "The blue navigation entries are clickable in the final PDF.")
    c.showPage()

    # Page 3: editorial architecture.
    front_header(c, "PUBLICATION SCOPE")
    c.setFont("TimesNewRoman-Bold", 21)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "What this version publishes")
    y = height - 53 * mm
    paragraphs = [
        (
            "Diplomatic layer.",
            "A complete 78-page modern LaTeX transcription of physical source-PDF pages 001–096 of the 1897 Oeuvres mathématiques. Printed errors and witness-specific forms remain unchanged in that layer.",
        ),
        (
            "GPT critical layer.",
            "A separate apparatus containing 36 proved printed or mathematical source-error records, four unresolved readings or topology records, 15 witness/editorial variants, and 21 openly deferred proof-repair or provenance tasks.",
        ),
        (
            "Authority.",
            "The 600-ppi image-master packet controls formulas, tables, marginalia, cancellations, and manuscript notation. Derivative PDFs and OCR are locator witnesses only.",
        ),
        (
            "Boundary of claim.",
            "This release publishes the completed bounded web-session result. It does not claim that the post-P13 literature search or every downstream theorem-propagation task has already been completed.",
        ),
    ]
    for heading, body in paragraphs:
        c.setFont("Arial-Bold", 10.5)
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.drawString(22 * mm, y, heading)
        y = draw_wrapped(c, body, 22 * mm, y - 6 * mm, width - 44 * mm, "Arial", 9.2, 4.8 * mm)
        y -= 6 * mm
    c.showPage()

    # Page 4: validation and provenance.
    front_header(c, "VALIDATION AND PROVENANCE")
    c.setFont("TimesNewRoman-Bold", 21)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, height - 38 * mm, "Evidence-closed release state")
    c.setFillColor(colors.HexColor("#E8F3EC"))
    c.roundRect(22 * mm, height - 78 * mm, width - 44 * mm, 28 * mm, 3 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1D6434"))
    c.setFont("Arial-Bold", 18)
    c.drawCentredString(width / 2, height - 63 * mm, "P13R COLD RE-AUDIT: PASS 74 / 74")
    c.setFont("Arial", 9.2)
    c.setFillColor(colors.HexColor("#252525"))
    lines = [
        "P13-D001 closed: the repaired W02 source renders ‘publiées en 1846’; only candidate page 6 changed.",
        "P13-D002 closed: all expanded worker-return evidence locators resolve inside the package.",
        "P13-D003 closed: the exact P06 hypothesis-recheck certificate is restored at package root.",
        "Two clean full builds are byte-identical; all 95 physical-page transitions and ten worker boundaries passed.",
        "Forty source/PDF/candidate samples passed; renderer parity covers all 78 diplomatic pages.",
        "Latest cumulative handoff SHA-256: 05C2247E2127BF816B838DA668EB9EF05AC6981D09862FB819470D79DFE3E74B.",
        "Active repaired candidate SHA-256: 4909FB4852F2178C583CCD425451E8BD5C7B02BD2346807F79F617BB3F2E645F.",
    ]
    y = height - 94 * mm
    for line in lines:
        c.setFillColor(colors.HexColor("#1E4E79"))
        c.circle(25 * mm, y + 1.4 * mm, 1.1 * mm, fill=1, stroke=0)
        y = draw_wrapped(c, line, 30 * mm, y + 3 * mm, width - 52 * mm, "Arial", 8.7, 4.5 * mm)
        y -= 4 * mm
    c.setFont("Arial-Bold", 9.5)
    c.setFillColor(colors.HexColor("#17365D"))
    c.drawString(22 * mm, 29 * mm, "Release closure does not depend on human review or waiting.")
    c.save()


def merge_reader(front_pages: int, diplomatic_pages: int, supplement_pages: int) -> None:
    writer = PdfWriter()
    for source in (FRONT_PDF, DIPLOMATIC_PDF, SUPPLEMENT_PDF):
        reader = PdfReader(str(source))
        for page in reader.pages:
            writer.add_page(page)

    writer.add_metadata(
        {
            "/Title": "Évariste Galois — Œuvres mathématiques (1897): transcription diplomatique et supplément critique GPT",
            "/Author": "Galois, Évariste; Manuscript Typesetting Project with OpenAI Codex",
            "/Subject": "Source-faithful French transcription with a separate GPT critical apparatus",
            "/Keywords": "Évariste Galois, Oeuvres mathématiques, diplomatic transcription, critical apparatus, GPT",
            "/DOI": EXACT_DOI,
            "/ConceptDOI": CONCEPT_DOI,
        }
    )
    writer.add_outline_item("Publication identity", 0)
    writer.add_outline_item("Contents", 1)
    writer.add_outline_item("Publication scope", 2)
    writer.add_outline_item("Validation and provenance", 3)
    writer.add_outline_item("1897 diplomatic transcription", front_pages)
    writer.add_outline_item("GPT critical supplement", front_pages + diplomatic_pages)

    # Clickable rectangles on visible contents page (page index 1).
    width, height = A4
    toc_targets = [
        (2, height - 74 * mm, height - 57 * mm),
        (3, height - 97 * mm, height - 80 * mm),
        (front_pages, height - 120 * mm, height - 103 * mm),
        (front_pages + diplomatic_pages, height - 143 * mm, height - 126 * mm),
    ]
    for target, y1, y2 in toc_targets:
        writer.add_annotation(
            page_number=1,
            annotation=Link(
                rect=(22 * mm, y1, width - 22 * mm, y2),
                target_page_index=target,
            ),
        )

    # Language and DOI metadata are useful even for offline copies.
    root = writer._root_object
    root[NameObject("/Lang")] = TextStringObject("fr")
    with FINAL_PDF.open("wb") as handle:
        writer.write(handle)


def main() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_PDF.parent.mkdir(parents=True, exist_ok=True)
    register_fonts()
    ledger = read_rows(LEDGER_CSV)
    variants = read_rows(VARIANTS_CSV)
    deferred = read_rows(DEFERRED_CSV)
    diplomatic_pages = len(PdfReader(str(DIPLOMATIC_PDF)).pages)
    supplement_pages = build_supplement(ledger, variants, deferred)
    build_front_matter(diplomatic_pages, supplement_pages)
    front_pages = len(PdfReader(str(FRONT_PDF)).pages)
    merge_reader(front_pages, diplomatic_pages, supplement_pages)
    final_pages = len(PdfReader(str(FINAL_PDF)).pages)
    expected = front_pages + diplomatic_pages + supplement_pages
    if final_pages != expected:
        raise RuntimeError(f"Page-count mismatch: {final_pages} != {expected}")
    print(
        f"Built {FINAL_PDF}\n"
        f"front={front_pages} diplomatic={diplomatic_pages} "
        f"supplement={supplement_pages} total={final_pages}"
    )


if __name__ == "__main__":
    main()
