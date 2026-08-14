# French r2 deterministic build instructions

Exact French DOI: `10.5281/zenodo.21925876`  
French concept DOI: `10.5281/zenodo.21923856`  
Version: `2026-08-14 r2`  
Release tag: `v2026.08.14-r2`  
English concept/exact DOI: `10.5281/zenodo.21924301` / `10.5281/zenodo.21926209`

The public reader is assembled from the exact frozen 78-page diplomatic PDF. The diplomatic PDF is never rewritten: four publication-identity and scope pages and a dynamically paginated set of reader-facing critical notes are generated around it. Structural QA derives the total page count and compares all diplomatic content streams, extracted text, page boxes, and rendered pixels with the frozen predecessor.

For a standalone source-archive replay, extract into a new directory and run `build/BUILD_R2.ps1`. That wrapper refuses pre-existing reader and render targets and never deletes anything. It requires Python 3 with `reportlab`, `pypdf`, and `Pillow`, plus Poppler `pdftoppm` and the standard Windows Arial, Times New Roman, and Courier New fonts.

The outer reciprocal release builder additionally requires the final English r2 output directory and its repository root. It verifies the English five-file manifest, PASS build receipt, two-build byte identity, archive safety, and public repository metadata before constructing `OTHER_TRANSLATIONS.zip`.

Canonical relation direction: French `HasTranslation` English. Zenodo fallback: French `isSourceOf` English. Neither direction is a cross-language version or containment relation.
