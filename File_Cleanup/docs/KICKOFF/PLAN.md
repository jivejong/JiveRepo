# PLAN: local-file-cleanup-agent (SPEC version: 0.1)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Spike `SP-001`: verify Ollama Gemma tags, `/v1` JSON Schema, and vision | R-005, R-007, R-014 | Locked default text/vision model tag(s) proven on local RTX 5060 Ti | `ollama list` + `python` probe to `http://localhost:11434/v1/chat/completions`: exits 0, text and image payloads validate as `FileDecision` with 0 schema errors and VRAM < 16GB; `SP-001` Result and log SPIKE entry recorded | S | none |
| S-002 | Walking skeleton: CLI args, recursive scan with ignores, dry-run CSV plan | R-001, R-002, R-008 | Runnable CLI scanning a directory and writing dry-run CSV plan without touching files | `pytest tests/test_skeleton.py` passes (missing source exits non-zero; nested files included; `.git` excluded; dry-run writes `<dest>/_logs/plan_<run_id>.csv` with 0 source mutations) | M | S-001 |
| S-003 | Exact duplicate detection and SQLite manifest cache | R-003, R-013 | Size-grouped SHA-256 deduplication (`_Duplicates`) and cached re-scans | `pytest tests/test_dedupe_cache.py` passes (duplicate files -> 1 primary + 1 `_Duplicates` without LLM; unique-size files unhashed; re-scan on unchanged files performs 0 hash recomputations) | S | S-002 |
| S-004 | Tier 1 born-digital content extraction | R-004 | Bounded text snippet extraction for `.txt`, `.md`, `.csv`, `.pdf`, `.docx` | `pytest tests/test_tier1_extract.py` passes (text PDF `scan_001.pdf`, DOCX, TXT, MD, CSV populate truncated `snippet` with `tier1_text`; image-only PDF yields `< 50` non-whitespace chars and flags Tier 2) | S | S-003 |
| S-005 | Ollama text classifier, guided taxonomy, and low-confidence routing | R-006, R-007, R-012, R-013, R-014 | Structured `FileDecision` classification constrained by taxonomy and confidence threshold | `pytest tests/test_classifier.py` passes (valid JSON validates; unapproved folder -> `_Review`; confidence `0.55` < `0.7` -> `_Review`; CLI/env overrides change endpoint/model; cached decisions reused on re-run) | M | S-004 |
| S-006 | Tier 2 scanned PDF and image handling (vision default + OCR toggle) | R-005 | Vision and local OCR classification for scanned PDFs and raster images | `pytest tests/test_tier2.py` passes (image-only PDF and `.png` receipt trigger Tier 2 below 50 non-whitespace chars; default `vision` sends base64 PNG with `tier2_vision`; `--tier2-mode ocr` runs RapidOCR with `tier2_ocr`) | M | S-005 |
| S-007 | Collision-safe `--apply`, `_Quarantine` routing, and reversible `--undo` | R-008, R-009, R-010, R-011 | End-to-end safe moves, append-only `undo.jsonl`, and non-overwriting undo | `pytest tests/test_apply_undo.py` passes (`--apply` moves files and routes `quarantine` to `_Quarantine` with 0 deletions; duplicate target becomes `invoice_1.pdf`; `undo.jsonl` logs `N` moves; `--undo` restores `N` files without overwriting) | M | S-006 |

Notes:
- Total size estimate: 5.5 sessions (3 S at 0.5 + 4 M at 1.0); no appetite constraint in SPEC.md.
- `--undo <log_path>` reverses the latest `run_id` by default (or a specified `--run-id`), in reverse order, refusing to overwrite any existing file at `src_path`.
- `validate_decision` enforces: `confidence < threshold` or unapproved `target_folder` -> `action="move", target_folder="_Review"`; `action="quarantine"` with `confidence >= threshold` -> `target_folder="_Quarantine"`.

## S-001 Spike SP-001: verify Ollama Gemma tags, `/v1` JSON Schema, and vision

Builds: Confirms available local Gemma/Ollama model tag(s) on the RTX 5060 Ti, verifies `/v1/chat/completions` accepts `response_format` JSON Schema for `FileDecision` and base64 image input within 16GB VRAM, and records the locked default text and vision model names (`R-005`, `R-007`, `R-014`).
Touches: `classifier` (throwaway probe only), `docs/KICKOFF/DESIGN.md` (`SP-001` Result), `docs/ENGINEERING_LOG.md`.
Interfaces: Ollama `POST /v1/chat/completions` (`D-003`, `R-007`), `FileDecision` JSON Schema (`DC-02`, `R-007`), default `CLEANUP_TEXT_MODEL` and `CLEANUP_VISION_MODEL` values (`R-014`, `D-005`).
Not in this slice: Package scaffold or CLI (`S-002`), production classifier implementation (`S-005`, `S-006`).

## S-002 Walking skeleton: CLI args, recursive scan with ignores, dry-run CSV plan

Builds: Creates the Python 3.11+ package scaffold (`pyproject.toml`, `pathlib`-only paths). Parses `<source>` and `<destination>` CLI arguments, failing non-zero with a clear message if `<source>` is missing (`R-001`). Recursively scans `<source>` skipping hidden dirs (leading `.`) and configured ignore dirs (`.git`, `node_modules`, `__pycache__`, `.venv`, `venv`) into `FileRecord` values (`R-002`). Runs in dry-run mode by default, leaving source untouched and writing `<destination>/_logs/plan_<run_id>.csv` (`R-008`).
Touches: `config`, `scanner`, `planner`.
Interfaces: CLI `python -m file_cleanup <source> <destination> [--ignore-dir DIR]` (`R-001`, `R-002`, `R-008`, `D-005`); immutable `RunConfig` (`D-005`, `R-001`); immutable `FileRecord` (`DC-01`, `R-002`); pure `build_plan(records, decisions, config) -> tuple[PlanRow, ...]` and CSV writer to `<destination>/_logs/plan_<run_id>.csv` with columns `src_path,action,target_folder,confidence,reason,extraction_tier` (`R-008`, `D-004`).
Not in this slice: Duplicate detection and cache (`S-003`), content extraction (`S-004`, `S-006`), Ollama calls (`S-005`), `--apply` / `--undo` (`S-007`), renaming (`non_goals`).

## S-003 Exact duplicate detection and SQLite manifest cache

Builds: Persists scan records and SHA-256 hashes in `<destination>/_logs/manifest.sqlite`, reusing cached values when `(src_path, size_bytes, modified_at)` match (`R-013`). Groups records purely by `size_bytes`, hashes only size collisions with SHA-256, keeps the earliest `modified_at` copy (tie-break: lexicographically smallest POSIX `src_path`), and assigns extra copies to `action="move"`, `target_folder="_Duplicates"`, `confidence=1.0` prior to LLM classification (`R-003`).
Touches: `cache`, `deduper`, `planner`.
Interfaces: SQLite table `files(src_path TEXT PRIMARY KEY, size_bytes INTEGER, extension TEXT, modified_at TEXT, sha256 TEXT, extraction_tier TEXT, snippet TEXT, decision_json TEXT)` (`DC-01`, `D-004`, `R-013`); pure `find_size_collisions(records) -> tuple[FileRecord, ...]` and `partition_duplicates(records) -> tuple[tuple[FileRecord, ...], tuple[tuple[FileRecord, FileDecision], ...]]` (`R-003`, `DC-01`, `DC-02`).
Not in this slice: Tier 1/2 content extraction (`S-004`, `S-006`), LLM classification (`S-005`), moving `_Duplicates` on disk (`S-007`).

## S-004 Tier 1 born-digital content extraction

Builds: Extracts bounded UTF-8 text snippets (default `2000` chars) from `.txt`, `.md`, `.csv`, `.pdf` (via `pymupdf`), and `.docx` (via `python-docx`), setting `extraction_tier="tier1_text"` when non-whitespace length meets `min_chars` (default `50`), or `"none"` otherwise, and caching results in `manifest.sqlite` (`R-004`).
Touches: `config`, `extractor`, `cache`.
Interfaces: CLI flag `--snippet-chars` (default `2000`) (`D-005`, `R-004`); pure `normalize_snippet(raw_text, max_chars) -> str` and `needs_tier2(record, min_chars) -> bool` (`R-004`, `R-005`, `DC-01`); `extract_tier1(path, max_chars) -> tuple[str, str]` using `pymupdf` and `python-docx` (`D-001`, `R-004`, `DC-01`).
Not in this slice: Tier 2 PDF rasterization, OCR, or vision (`S-006`), LLM classification (`S-005`), applying moves (`S-007`).

## S-005 Ollama text classifier, guided taxonomy, and low-confidence routing

Builds: Loads approved folder taxonomy from built-in `DC-03` tuple or optional `--taxonomy <path>` TOML file (`folders = [...]`) (`R-006`). Sends file metadata, Tier 1 snippet, and approved folders via `httpx` to configurable Ollama `/v1/chat/completions` (`R-007`, `R-014`). Validates response with Pydantic `FileDecision` (`R-007`), routes unapproved folders or `confidence < threshold` (default `0.7`) to `action="move", target_folder="_Review"` (`R-006`, `R-012`), forces `quarantine` targets to `_Quarantine`, and caches decisions in `manifest.sqlite` (`R-013`).
Touches: `config`, `classifier`, `validator`, `cache`, `planner`.
Interfaces: Pydantic `FileDecision` (`DC-02`, `R-007`, `D-003`); pure `validate_decision(decision, approved_folders, confidence_threshold) -> FileDecision` (`R-006`, `R-012`, `DC-02`, `DC-03`); `classify_text(record, taxonomy, config, client) -> FileDecision` (`R-007`, `D-003`, `DC-01`, `DC-02`); CLI/env config `--ollama-url`/`CLEANUP_OLLAMA_URL`, `--text-model`/`CLEANUP_TEXT_MODEL`, `--vision-model`/`CLEANUP_VISION_MODEL`, `--taxonomy` (TOML), `--confidence-threshold` (`R-006`, `R-012`, `R-014`, `D-005`).
Not in this slice: Tier 2 image/scanned-PDF OCR and vision (`S-006`), filesystem moves (`S-007`), two-pass model escalation (`later`).

## S-006 Tier 2 scanned PDF and image handling (vision default + OCR toggle)

Builds: Handles raster images (`.png`, `.jpg`, `.jpeg`, `.webp`) and PDFs yielding `< min_chars` (default `50`) non-whitespace chars in Tier 1. Renders page 1 of scanned PDFs to PNG via `pymupdf` (`D-001`). In default `vision` mode, posts base64 image to Ollama `/v1/chat/completions` using `vision_model` (`extraction_tier="tier2_vision"`); in `ocr` mode, runs `rapidocr` (with `onnxruntime`) on CPU and classifies extracted text via `text_model` (`extraction_tier="tier2_ocr"`) (`R-005`).
Touches: `config`, `extractor`, `classifier`, `cache`.
Interfaces: CLI flags `--tier2-mode vision|ocr` (default `vision`) and `--min-chars` (default `50`) (`D-002`, `D-005`, `R-005`); `render_pdf_first_page_png(path) -> bytes` (`D-001`, `R-005`); `extract_tier2_ocr(image_bytes, max_chars) -> str` (`D-001`, `R-005`, `DC-01`); `classify_vision(record, image_bytes, mime_type, taxonomy, config, client) -> FileDecision` (`D-002`, `D-003`, `R-005`, `DC-02`).
Not in this slice: Multi-page PDF OCR/vision beyond page 1 (`later`), filesystem moves (`S-007`), automated file renaming (`non_goals`).

## S-007 Collision-safe `--apply`, `_Quarantine` routing, and reversible `--undo`

Builds: Executes planned moves only when `--apply` is provided (`R-008`). Routes `quarantine` items to `<destination>/_Quarantine/` with zero file deletions (`R-009`). Resolves filename collisions purely via `_1`, `_2`, ... suffixes before the extension (`R-011`). Appends each move as an `UndoLogEntry` JSONL line to `<destination>/_logs/undo.jsonl` (`R-010`). Implements `--undo <log_path> [--run-id ID]` to reverse moves in reverse order without overwriting existing files (`R-010`, `R-011`).
Touches: `config`, `planner`, `executor`.
Interfaces: CLI flags `--apply`, `--undo <log_path>`, `--run-id <id>` (`R-008`, `R-010`, `D-005`); pure `resolve_collision_path(target_path, existing_paths) -> Path` (`R-011`); `UndoLogEntry` JSONL schema (`DC-04`, `R-010`, `D-004`); `apply_plan(plan, destination, run_id) -> tuple[UndoLogEntry, ...]` and `undo_moves(log_path, run_id) -> tuple[Path, ...]` (`R-009`, `R-010`, `R-011`).
Not in this slice: Permanent deletion (`non_goals`), background folder watching (`non_goals`), automated file renaming (`non_goals`).

## Gate report (2026-12-29)

1. pass: All 14 active R-IDs (R-001 to R-014) map to slices S-001 through S-007.
2. pass: All 7 slices trace to active R-IDs.
3. pass: All 5 decisions (D-001 to D-005) have Basis ACTUAL and explicit traces.
4. pass: All design-blocking open questions are resolved or captured in spike SP-001.
5. pass: All 6 SPEC constraints (C1 to C6) appear verbatim with basis in AGENTS.md.
6. pass: No slice is size L (3 S, 4 M; 5.5 sessions total).
7. na: Greenfield situation; no to_delete or invariants_to_preserve items.
8. pass: docs/ENGINEERING_LOG.md opened with standard 1.1 header and DECISION entries L-001 to L-005.
9. pass: Every slice includes a detail block with D-ID, R-ID, and DC-ID references in Interfaces.
Summary: Locked T1 greenfield functional_purist design for local-file-cleanup-agent (SPEC v0.1). Chose pymupdf/python-docx/rapidocr-onnxruntime (D-001), default Tier 2 vision toggleable to ocr (D-002), httpx + Ollama /v1 JSON Schema + Pydantic (D-003), sqlite3 manifest + CSV dry-run plan + JSONL undo log under <dest>/_logs/ (D-004), and argparse + tomllib taxonomy config (D-005). Deferred Ollama model tag and /v1 vision/schema confirmation to spike SP-001 (S-001). Deferred renaming, two-pass escalation, multi-page vision/OCR, and daemon mode per SPEC later/non_goals.
