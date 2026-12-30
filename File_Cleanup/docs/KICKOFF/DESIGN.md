# DESIGN: local-file-cleanup-agent (SPEC version: 0.1)

## Shape

Pure functional pipeline core with a thin I/O shell (`functional_purist`); all paths use `pathlib.Path` (`C1`).
- `config`: parses CLI args, env vars, and optional TOML taxonomy (`DC-03` default) into an immutable `RunConfig`.
- `scanner` + `cache`: recursively walks `source` (skipping ignored dirs) and reuses `sqlite3` cached metadata/hashes for unchanged `(src_path, size_bytes, modified_at)`.
- `deduper` (pure): groups records by `size_bytes`, requests SHA-256 only on collisions, retains primary, and routes extras to `_Duplicates` prior to any LLM call.
- `extractor`: Tier 1 extracts bounded text (`.txt`, `.md`, `.csv`, `.pdf`, `.docx`); files below 50 non-whitespace chars or raster images route to Tier 2 (`vision` default via first-page PNG, or `ocr` via RapidOCR).
- `classifier` + `validator`: `httpx` posts text/image + approved taxonomy to Ollama `/v1/chat/completions`, validates `FileDecision` via Pydantic, and routes unapproved folders or confidence < threshold to `_Review`.
- `planner` (pure): builds an immutable move plan and writes dry-run CSV under `<destination>/_logs/`.
- `executor`: gated by `--apply`, performs collision-safe moves (`_Quarantine` instead of delete), appends `UndoLogEntry` JSONL, and reverses logs via `--undo` without overwrites.

## Decisions

### D-001 Tier 1 & Tier 2 extraction and OCR libraries

Decision: Use `pymupdf` (Tier 1 PDF text and Tier 2 first-page PNG rendering), `python-docx` (DOCX text), and `rapidocr-onnxruntime` (local CPU OCR).
Options: `pypdf` + `pdf2image` + `pytesseract`, requires external Poppler and Tesseract OS binaries (`C1`) | `docling`, heavy PyTorch/ML dependency stack (`C5`)
Why: Ships as pure pip wheels across Windows, macOS, and Linux (`C1`), keeps extraction lightweight (`C5`), and runs OCR on CPU so 16GB VRAM stays free for Ollama (`C2`).
Basis: ACTUAL
Traces: R-004, R-005 | constraint: C1, C2, C5
Revisit when: `rapidocr-onnxruntime` fails to install on a target OS or misses OCR accuracy on scanned receipts/PDFs.
Status: active

### D-002 Default Tier 2 inspection mode

Decision: Default Tier 2 to direct Ollama `vision` mode, toggleable to local `ocr` via `--tier2-mode vision|ocr`.
Options: Default `ocr`, leaves non-text photos relying on filename/metadata unless toggled | Default `auto`, adds a third mode branch and swaps models in VRAM when text and vision models differ (`C2`)
Why: Handles both scanned PDFs and photos visually by default (`R-005`) while allowing a single multimodal model in 16GB VRAM (`C2`) and preserving modular OCR toggling (`C5`).
Basis: ACTUAL
Traces: R-005 | constraint: C2, C5
Revisit when: Vision latency per scanned PDF is unacceptable in bulk runs or the chosen multimodal model underperforms OCR on dense text scans.
Status: active

### D-003 Ollama HTTP client and structured JSON validation

Decision: Use `httpx` against Ollama's `/v1/chat/completions` endpoint passing `FileDecision.model_json_schema()` in `response_format` and validating responses with Pydantic `model_validate_json()`.
Options: `openai` Python SDK, heavier SDK surface and transitive dependencies than needed | `ollama` Python SDK, calls native `/api/chat` and bypasses `C3`'s OpenAI-compatible `/v1` constraint
Why: Minimizes dependencies, aligns directly with `C3` and `C6`, supports base64 image payloads for `R-005`, and keeps the I/O boundary explicit for `functional_purist`.
Basis: ACTUAL
Traces: R-005, R-007, R-014 | constraint: C3, C6
Revisit when: `SP-001` shows Ollama's `/v1/chat/completions` rejects JSON Schema `response_format` or image payloads for the target model.
Status: active

### D-004 Manifest cache, dry-run plan, and undo log storage

Decision: Store operational artifacts in `<destination>/_logs/`: stdlib `sqlite3` for the manifest cache (`manifest.sqlite`), stdlib `csv` for dry-run plans (`plan_<run_id>.csv`), and append-only JSONL for the undo log (`undo.jsonl`).
Options: `sqlite3` + JSONL plan, less ergonomic for spreadsheet review (`R-008`) | JSONL for manifest cache and plan, requires full-file rewrites on incremental cache updates (`R-013`)
Why: Zero extra dependencies, O(1) indexed cache reuse by `(src_path, size_bytes, modified_at)` (`R-013`), spreadsheet-reviewable dry-run plans (`R-008`), and exact compliance with `DC-04` (`R-010`).
Basis: ACTUAL
Traces: R-008, R-010, R-013 | constraint: C4
Revisit when: Dry-run plans require nested structured fields that do not flatten cleanly to CSV.
Status: active

### D-005 CLI interface and taxonomy configuration

Decision: Use Python 3.11 stdlib `argparse` for CLI flags, stdlib `tomllib` for an optional `--taxonomy <path>` TOML override of the built-in `DC-03` tuple, and environment variables for runtime defaults.
Options: `argparse` + JSON taxonomy, disallows `# comments` in user-edited taxonomy files | `typer` + `pyyaml` + `pydantic-settings`, adds three third-party dependencies for simple CLI/config parsing
Why: Zero extra dependencies on Python 3.11+ (`C1`), supports commented user taxonomy files (`R-006`), and satisfies flag/env configurability (`R-001`, `R-012`, `R-014`).
Basis: ACTUAL
Traces: R-001, R-006, R-012, R-014 | constraint: C1
Revisit when: CLI subcommands grow complex enough that `argparse` boilerplate obscures command definitions.
Status: active

## Spikes

### SP-001 Verify local Ollama model tags, `/v1` JSON Schema, and vision support

Blocks: R-005, R-007, R-014 / D-003
Timebox: one session
Exit: `ollama list` confirms installed Gemma/vision-capable tag(s); an `httpx` probe to `http://localhost:11434/v1/chat/completions` returns Pydantic-valid `FileDecision` JSON for one text snippet and one base64-encoded image with 0 schema errors and VRAM < 16GB, locking default text and vision model names.
Result: (2026-12-29, Ollama 0.40.26) `gemma4:12b` is the default for both text and vision. `/v1/chat/completions` enforced the `FileDecision` JSON Schema on 3 text and 3 image requests (0 schema errors, expected folder every time; the image request carried no text content), 100% GPU at context 4096, 9,978 MiB total GPU memory used. Latency: 122.1 s first request, 5.9-11.3 s after. Probe: `spikes/sp001_probe.py`.

## Assumptions

- Primary duplicate selection (`R-003`): Retain the duplicate with the earliest `modified_at` (tie-break: lexicographically smallest POSIX-normalized `src_path`); route all other copies to `_Duplicates`.
- Tier 1 snippet cap (`R-004`, `DC-01`): Default `2000` characters (configurable) to bound local prompt size.
- Tier 1 -> Tier 2 threshold (`R-005`): Default `50` non-whitespace characters (configurable; confirmed by user in Intake).
- Default ignore rules (`R-002`): Skip hidden directories (leading `.`), `.git`, `node_modules`, `__pycache__`, `.venv`, and `venv` (configurable).
- Dry-run artifact writes (`R-008`, `C4`): Dry-run writes only to `<destination>/_logs/` (plan CSV and manifest cache) and performs zero mutations to source files or destination category folders.

## Open questions

- None blocking design (`SP-001` isolates Ollama model selection and `/v1` structured-output/vision verification).
- Optional custom folders to add to default `DC-03` taxonomy (blocks: none; overrideable via `--taxonomy`).

## Rejected (do not revisit without new evidence)

- `pypdf` + `pdf2image` + `pytesseract`: requires native Poppler and Tesseract binaries per OS (`C1`).
- `docling`: heavy PyTorch/ML dependency tree conflicts with lightweight Tier 1/2 constraint (`C5`).
- `openai` Python SDK: unnecessary SDK surface and transitive dependencies vs. `httpx` (`C3`).
- `ollama` Python SDK: targets `/api/chat` instead of OpenAI-compatible `/v1` (`C3`).
- JSONL manifest cache: full-file rewrites on incremental updates (`R-013`).
- `typer` + `pyyaml` + `pydantic-settings`: unnecessary third-party dependencies vs. Python 3.11 stdlib `argparse` + `tomllib` (`C1`).
- Default Tier 2 `ocr` or `auto` mode: user chose `vision` default (with `ocr` toggleable) for uniform visual handling of images and scans (`R-005`).
