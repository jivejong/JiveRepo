# Engineering log: local-file-cleanup-agent

Opened: 2026-12-29
SPEC version: 0.1
Lock: tier T1; situation greenfield; style functional_purist
Standard: engineering-log-standard 1.1

## L-001 Choose extraction and OCR library stack

Date: 2026-12-29
Stage: design
Type: DECISION
What: Use `pymupdf`, `python-docx`, and `rapidocr-onnxruntime` for Tier 1 text extraction, PDF page rasterization, and Tier 2 local OCR.
Why: Pure pip wheels satisfy cross-platform portability without native OS binaries while keeping OCR on CPU so 16GB VRAM remains free for Ollama.
Basis: ACTUAL
Evidence: R-004, R-005; constraints C1, C2, C5; user choice on 2026-12-29; DESIGN.md D-001.
Traces: R-004, R-005, D-001
Status: active

## L-002 Default Tier 2 mode to vision with OCR toggle

Date: 2026-12-29
Stage: design
Type: DECISION
What: Default Tier 2 inspection to direct Ollama `vision` mode, toggleable to local `ocr` via `--tier2-mode vision|ocr`.
Why: Handles scanned PDFs and raster images uniformly by default while keeping modular OCR fallback available.
Basis: ACTUAL
Evidence: R-005; constraints C2, C5; user choice on 2026-12-29; DESIGN.md D-002.
Traces: R-005, D-002
Status: active

## L-003 Use httpx for Ollama `/v1` client and Pydantic JSON Schema validation

Date: 2026-12-29
Stage: design
Type: DECISION
What: Call Ollama's `/v1/chat/completions` directly with `httpx`, sending `FileDecision.model_json_schema()` in `response_format` and validating via Pydantic.
Why: Minimizes dependencies, adheres strictly to the OpenAI-compatible `/v1` endpoint, and keeps the I/O shell explicit for `functional_purist`.
Basis: ACTUAL
Evidence: R-005, R-007, R-014; constraints C3, C6; user choice on 2026-12-29; DESIGN.md D-003.
Traces: R-005, R-007, R-014, D-003
Status: active

## L-004 Store manifest cache in SQLite, dry-run plan as CSV, and undo log as JSONL

Date: 2026-12-29
Stage: design
Type: DECISION
What: Write operational artifacts under `<destination>/_logs/`: `manifest.sqlite` via stdlib `sqlite3`, `plan_<run_id>.csv` via stdlib `csv`, and `undo.jsonl` as append-only JSONL.
Why: Provides indexed cache reuse, spreadsheet-reviewable dry-run plans, and exact DC-04 compliance with zero extra dependencies.
Basis: ACTUAL
Evidence: R-008, R-010, R-013; constraint C4; user choice on 2026-12-29; DESIGN.md D-004.
Traces: R-008, R-010, R-013, D-004
Status: active

## L-005 Use stdlib argparse and tomllib for CLI and taxonomy configuration

Date: 2026-12-29
Stage: design
Type: DECISION
What: Parse CLI flags with stdlib `argparse`, load optional `--taxonomy` overrides from TOML via Python 3.11 stdlib `tomllib` (falling back to built-in DC-03), and read runtime defaults from environment variables.
Why: Requires zero third-party dependencies on Python 3.11+ while allowing commented user-editable taxonomy files.
Basis: ACTUAL
Evidence: R-001, R-006, R-012, R-014; constraint C1; user choice on 2026-12-29; DESIGN.md D-005.
Traces: R-001, R-006, R-012, R-014, D-005
Status: active

## L-006 SP-001: gemma4:12b handles text, vision and JSON Schema over `/v1`

Date: 2026-12-29
Stage: build
Type: SPIKE
What: `gemma4:12b` is the locked default for both `CLEANUP_TEXT_MODEL` and `CLEANUP_VISION_MODEL`. Ollama 0.40.26 `/v1/chat/completions` returned schema-valid `FileDecision` JSON for text and base64 PNG input at 100% GPU.
Why: One multimodal model avoids swapping models in 16 GB of VRAM, and D-003 holds with no change.
Basis: ACTUAL
Evidence: `uv run --no-project --with httpx --with pydantic --with pymupdf python spikes/sp001_probe.py` exited 0 on 2026-12-29: 6/6 replies valid, errors 0, GPU memory used 9978 MiB of 16311. `ollama list` shows gemma4:12b (8.0 GB).
Traces: S-001, SP-001, R-005, R-007, R-014, D-003
Status: active

## L-007 Skip a nested destination and all links during the scan

Date: 2026-12-29
Stage: build
Type: DECISION
What: A destination folder inside the source is excluded from the scan. Symbolic links and Windows junctions, to files or folders, are neither listed nor followed.
Why: Re-runs must not rescan sorted files and plan CSVs, and nothing outside the source may be touched. SPEC and DESIGN were silent on both.
Basis: ACTUAL
Evidence: User answers on 2026-12-29; `file_cleanup/scanner.py` `is_scanned_folder` and `is_link`.
Traces: R-001, R-002, S-002
Status: active

## L-008 Add pytest as the only dev dependency

Date: 2026-12-29
Stage: build
Type: DECISION
What: `pyproject.toml` lists `pytest` under the `dev` extra. S-002 adds no runtime dependency.
Why: PLAN.md done checks are pytest commands.
Basis: ACTUAL
Evidence: PLAN.md S-002 done check; `pyproject.toml`.
Traces: S-002
Status: active

## L-009 `build_plan` takes only records until decisions exist

Date: 2026-12-29
Stage: build
Type: DEVIATION
What: `build_plan(records)` omits the `decisions` and `config` parameters in the PLAN.md S-002 interface. Every row is `keep`, confidence 0.0, reason "not classified yet".
Why: Nothing produces a `FileDecision` before S-003, so both parameters would be unused. They arrive with their first use.
Basis: ACTUAL
Evidence: `file_cleanup/planner.py` `build_plan`.
Traces: R-008, S-002
Status: active

## L-010 S-002 walking skeleton: scan and dry-run CSV plan

Date: 2026-12-29
Stage: build
Type: SLICE
What: `python -m file_cleanup <source> <destination> [--ignore-dir DIR]` scans recursively and writes `<destination>/_logs/plan_<run_id>.csv` without touching the source.
Why: First end-to-end path for later slices to extend.
Basis: ACTUAL
Evidence: `python -m pytest tests/test_skeleton.py` -> 4 passed on Python 3.11 and 3.12, 2026-12-29.
Traces: S-002, R-001, R-002, R-008
Status: active

## L-011 Skip `<destination>/_logs` during the scan

Date: 2026-12-29
Stage: build
Type: CHANGE
What: When source and destination are the same folder, the scan now skips `_logs`, so plan CSVs and the manifest are never listed as files to sort.
Why: A second in-place run would otherwise plan moves for the tool's own artifacts.
Basis: ACTUAL
Evidence: User instruction "Skip _logs." on 2026-12-29; `test_r002_in_place_run_skips_the_logs_folder`.
Traces: R-002, S-002, L-007
Status: active

## L-012 Add pydantic as the first runtime dependency

Date: 2026-12-29
Stage: build
Type: DECISION
What: `pyproject.toml` requires `pydantic>=2`, and `FileDecision` is defined in `file_cleanup/validator.py`.
Why: S-003 is the first slice that produces a decision.
Basis: ACTUAL
Evidence: Constraint C6; DESIGN.md D-003; `pyproject.toml`.
Traces: R-007, S-003, D-003
Status: active

## L-013 S-003 duplicate detection and SQLite manifest cache

Date: 2026-12-29
Stage: build
Type: SLICE
What: Extra copies of identical files are planned for `_Duplicates`, hashing only size collisions, and `<destination>/_logs/manifest.sqlite` reuses results for unchanged files. `build_plan` now takes `decisions`; `config` is still omitted (L-009).
Why: Duplicates must be settled before any LLM call.
Basis: ACTUAL
Evidence: `python -m pytest tests` -> 8 passed on Python 3.11 and 3.12, 2026-12-29, including `tests/test_dedupe_cache.py`.
Traces: S-003, R-003, R-013
Status: active

## L-014 Add pymupdf (below 2.0) and python-docx

Date: 2026-12-29
Stage: build
Type: DECISION
What: `pyproject.toml` requires `pymupdf>=1.24.3,<2` and `python-docx>=1.2`.
Why: D-001 chose both, but pymupdf 2.3 pulls in onnxruntime, numpy, networkx and pymupdf4llm, against C5.
Basis: ACTUAL
Evidence: Dependency listing on 2026-12-29: pymupdf 2.3 requires onnxruntime among others, 1.28.2 requires nothing; user choice of D-001 on 2026-12-29.
Traces: R-004, S-004, D-001, C5
Status: active

## L-015 Warn and continue when a file cannot be read for text

Date: 2026-12-29
Stage: build
Type: DECISION
What: A damaged or password-protected file prints a warning naming it and the cause, stays in the plan without a snippet, and is retried next run.
Why: SPEC was silent, and one bad file must not block the rest of the folder.
Basis: ACTUAL
Evidence: User answer on 2026-12-29; `test_r004_unreadable_file_warns_and_stays_in_the_plan`.
Traces: R-004, S-004
Status: active

## L-016 Re-extract when the snippet cap changes

Date: 2026-12-29
Stage: build
Type: DEVIATION
What: `files` gains a `snippet_chars` column and `FileRecord` a matching field, so a new `--snippet-chars` re-extracts unchanged files. A manifest written before this column existed must be deleted.
Why: A cached snippet would otherwise ignore the new cap.
Basis: ACTUAL
Evidence: User answer on 2026-12-29; `file_cleanup/extractor.py` `add_snippet`.
Traces: R-004, R-013, S-004, D-004
Status: active

## L-017 `needs_tier2` takes no `min_chars` yet

Date: 2026-12-29
Stage: build
Type: DEVIATION
What: `needs_tier2(record)` reads the tier that `extract_tier1` set, replacing `needs_tier2(record, min_chars)` in the PLAN.md interface.
Why: The 50-character threshold is applied once, to the untruncated text, and has one value until S-006 adds `--min-chars`.
Basis: ACTUAL
Evidence: `file_cleanup/extractor.py` `MIN_CHARS`, `extract_tier1`, `needs_tier2`.
Traces: R-004, R-005, S-004
Status: active

## L-018 S-004 Tier 1 born-digital text extraction

Date: 2026-12-29
Stage: build
Type: SLICE
What: `.txt`, `.md`, `.csv`, `.pdf` and `.docx` files get a snippet of up to `--snippet-chars` characters (default 2000), cached in the manifest. Passing it to the classifier arrives with S-005.
Why: The classifier needs file content.
Basis: ACTUAL
Evidence: `python -m pytest tests` -> 17 passed on Python 3.11 and 3.12, 2026-12-29, including `tests/test_tier1_extract.py`.
Traces: S-004, R-004
Status: active
