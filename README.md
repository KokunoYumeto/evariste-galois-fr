# Évariste Galois — Œuvres mathématiques (1897)

[Open the current linked reader](reader/00_GALOIS_1897_FR_CURRENT_LINKED_READER.pdf)

- Stable concept DOI: [`10.5281/zenodo.21923856`](https://doi.org/10.5281/zenodo.21923856)
- Exact release DOI: [`10.5281/zenodo.21923857`](https://doi.org/10.5281/zenodo.21923857)
- Declared scope: the complete 1897 Gauthier-Villars edition, physical source-PDF pages 001-096
- Family mode: fixed French work with a separately maintained critical apparatus
- Current reader: 100 pages (4 publication pages + 78 diplomatic pages + 18 GPT-critical pages)
- Language: French (`fr`; Zenodo `fra`)
- Source authority: [Internet Archive item `uvresmathmatiqu00frangoog`](https://archive.org/details/uvresmathmatiqu00frangoog), controlled locally by the 600-ppi JP2 master and its SHA-256 manifest
- Global project record: [`10.5281/zenodo.20393488`](https://doi.org/10.5281/zenodo.20393488)
- Release: `2026-08-13 r1 (P13R)`; Git tag `v2026.08.13-r1`

## What the web session completed

The bounded web-session pipeline split the 1897 volume into eleven source ranges, transcribed and checked them, integrated the ranges, cold-audited the candidate, repaired three blocking package/source-fidelity defects, and reran the audit. The final P13R result is **PASS 74/74**. All 78 diplomatic pages in this reader are content-stream and render identical to that audited P13R artifact.

The session also produced a critical ledger. This release publishes it as a separate supplement containing:

- 36 proved printed or mathematical source-error records;
- 4 unresolved readings or topology records;
- 15 witness/editorial variants;
- 21 explicitly deferred proof-repair or historical-provenance tasks.

The diplomatic text preserves the 1897 witness exactly. Corrections, counterexamples, missing hypotheses, and repairs appear only in the separate GPT critical supplement with stable identifiers and evidence pointers. The deferred program is disclosed scope, not a human-review gate.

## Repository structure

- `reader/`: the one-click public reader.
- `source/diplomatic/`: the audited French LaTeX source, figures, and exact 78-page predecessor PDF.
- `source/critical/`: the frozen critical, unresolved, witness-variant, and deferred-task ledgers.
- `evidence/`: source authority, component coverage, QA state, unresolved items, relations, and artifact hashes.
- `build/`: deterministic reader assembly and structural/render QA scripts.

Run `build/BUILD.ps1` from PowerShell with Python 3, `reportlab`, `pypdf`, `Pillow`, and Poppler's `pdftoppm` available. The build does not alter the diplomatic PDF; it wraps that exact artifact with publication front matter and the ledger-derived critical supplement.

## Rights

The 1897 work is public-domain source material. The Manuscript Typesetting Project dedicates its own typesetting, critical apparatus, metadata, scripts, and evidence to CC0 1.0 to the extent it owns those rights. This does not relicense third-party scans, catalogue metadata, or witness material. See [LICENSE](LICENSE).

Release closure is based on source replay, model/agent checks, deterministic builds, rendered inspection, hashes, evidence ledgers, and honest unresolved disclosure. Human review or waiting is not required.

