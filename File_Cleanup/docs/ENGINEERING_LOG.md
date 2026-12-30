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
