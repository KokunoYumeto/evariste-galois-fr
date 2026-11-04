# French r2 deterministic build instructions

Version: `2026-08-14 r2`  
Release tag: `v2026.08.14-r2`  
English translation: https://github.com/KokunoYumeto/evariste-galois-en

The public reader is assembled from the exact frozen 78-page diplomatic PDF. The diplomatic PDF is never rewritten: four publication-identity and scope pages and a dynamically paginated set of reader-facing critical notes are generated around it. Structural QA derives the total page count and compares all diplomatic content streams, extracted text, page boxes, and rendered pixels with the frozen predecessor.

For a standalone source-archive replay, extract into a new directory and run `build/BUILD_R2.ps1`. That wrapper refuses pre-existing reader and render targets and never deletes anything. It requires Python 3 with `reportlab`, `pypdf`, and `Pillow`, plus Poppler `pdftoppm` and the standard Windows Arial, Times New Roman, and Courier New fonts.

The outer reciprocal release builder additionally requires the final English r2 output directory and its repository root. It verifies the English five-file manifest, PASS build receipt, two-build byte identity, archive safety, and public repository metadata before constructing `OTHER_TRANSLATIONS.zip`.

The French edition has the English edition as its translation; neither is a version or a part of the other.
