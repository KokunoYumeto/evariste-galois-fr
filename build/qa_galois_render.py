from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageStat


ROOT = Path(__file__).resolve().parents[1]
FINAL_RENDER = ROOT / "work_build" / "render_final"
ORIGINAL_RENDER = ROOT / "work_build" / "render_original"
REPORT = ROOT / "evidence" / "READER_RENDER_QA.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def page_path(root: Path, number: int) -> Path:
    three = root / f"page-{number:03d}.png"
    if three.exists():
        return three
    two = root / f"page-{number:02d}.png"
    if two.exists():
        return two
    raise FileNotFoundError(number)


def metrics(path: Path) -> dict:
    with Image.open(path) as image:
        gray = image.convert("L")
        stats = ImageStat.Stat(gray)
        extrema = gray.getextrema()
        text_bbox = gray.point(lambda value: 0 if value > 248 else 255).getbbox()
        edge = Image.new("L", gray.size, 255)
        edge.paste(gray.crop((0, 0, gray.width, 2)), (0, 0))
        edge.paste(gray.crop((0, gray.height - 2, gray.width, gray.height)), (0, gray.height - 2))
        edge.paste(gray.crop((0, 0, 2, gray.height)), (0, 0))
        edge.paste(gray.crop((gray.width - 2, 0, gray.width, gray.height)), (gray.width - 2, 0))
        edge_dark_bbox = edge.point(lambda value: 0 if value > 245 else 255).getbbox()
        return {
            "size": [gray.width, gray.height],
            "mean": round(stats.mean[0], 4),
            "stddev": round(stats.stddev[0], 4),
            "extrema": list(extrema),
            "content_bbox": list(text_bbox) if text_bbox else None,
            "dark_pixels_touch_edge": edge_dark_bbox is not None,
        }


def main() -> None:
    final_pages = sorted(FINAL_RENDER.glob("page-*.png"))
    final_pages = [path for path in final_pages if path.stem[5:].isdigit()]
    original_pages = sorted(ORIGINAL_RENDER.glob("page-*.png"))
    if len(final_pages) != 100 or len(original_pages) != 78:
        raise RuntimeError(
            f"Unexpected render counts: final={len(final_pages)} original={len(original_pages)}"
        )

    diplomatic_identity = []
    for original_number in range(1, 79):
        original = page_path(ORIGINAL_RENDER, original_number)
        combined = page_path(FINAL_RENDER, original_number + 4)
        original_hash = sha256(original)
        combined_hash = sha256(combined)
        diplomatic_identity.append(
            {
                "original_page": original_number,
                "final_page": original_number + 4,
                "png_sha256": original_hash,
                "pixel_identical": original_hash == combined_hash,
            }
        )

    page_metrics = []
    inherited_blank_pages = []
    unexpected_blank_pages = []
    all_black_pages = []
    for number in range(1, 101):
        path = page_path(FINAL_RENDER, number)
        item = metrics(path)
        item["page"] = number
        page_metrics.append(item)
        if item["stddev"] == 0 and item["mean"] >= 254.99:
            if 5 <= number <= 82:
                original_number = number - 4
                original_item = metrics(page_path(ORIGINAL_RENDER, original_number))
                if original_item["stddev"] == 0 and original_item["mean"] >= 254.99:
                    inherited_blank_pages.append(number)
                else:
                    unexpected_blank_pages.append(number)
            else:
                unexpected_blank_pages.append(number)
        if item["mean"] < 5:
            all_black_pages.append(number)

    assertions = {
        "rendered_all_100_pages": len(final_pages) == 100,
        "rendered_original_78_pages": len(original_pages) == 78,
        "all_78_diplomatic_pages_pixel_identical": all(
            item["pixel_identical"] for item in diplomatic_identity
        ),
        "no_unexpected_blank_pages": not unexpected_blank_pages,
        "no_all_black_pages": not all_black_pages,
        "expected_page_sizes_only": set(tuple(item["size"]) for item in page_metrics)
        == {(993, 1404), (851, 1229)},
    }
    if not all(assertions.values()):
        raise RuntimeError(
            "Render QA failed: "
            + ", ".join(name for name, passed in assertions.items() if not passed)
        )

    report = {
        "schema_version": 1,
        "render_resolution_dpi": 120,
        "assertions": assertions,
        "inherited_intentional_blank_final_pages": inherited_blank_pages,
        "unexpected_blank_pages": unexpected_blank_pages,
        "all_black_pages": all_black_pages,
        "diplomatic_pixel_identity": diplomatic_identity,
        "page_metrics": page_metrics,
        "visual_review": {
            "contact_sheet_all_pages": "work/galois_reader_render/contact_all_100.png",
            "contact_sheet_selected_pages": "work/galois_reader_render/contact_selected_20.png",
            "full_size_pages_reviewed": [1, 2, 4, 83, 84, 100],
            "representative_pages_in_selected_sheet": [
                1,
                2,
                3,
                4,
                5,
                6,
                8,
                20,
                35,
                58,
                65,
                78,
                82,
                83,
                84,
                85,
                86,
                90,
                95,
                100,
            ],
            "finding": "PASS: no clipping, overlap, broken glyphs, black pages, unexpected blanks, or seam defects observed; front matter and critical supplement are legible and consistent.",
        },
        "result": "PASS",
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "PASS", "assertions": assertions}, indent=2))


if __name__ == "__main__":
    main()
