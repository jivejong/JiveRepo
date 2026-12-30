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
Status: superseded by L-026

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
Status: superseded by L-037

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

## L-019 Add httpx for the Ollama client

Date: 2026-12-30
Stage: build
Type: DECISION
What: `pyproject.toml` requires `httpx>=0.27`.
Why: D-003 chose it, and S-005 makes the first model call.
Basis: ACTUAL
Evidence: DESIGN.md D-003; user choice on 2026-12-29.
Traces: R-007, S-005, D-003
Status: active

## L-020 A bad model reply goes to _Review

Date: 2026-12-30
Stage: build
Type: DECISION
What: A reply that fails `FileDecision` validation warns, plans the file for `_Review` and is not cached. An unreachable server or HTTP error ends the run with exit 1.
Why: One malformed reply must not block the folder.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `test_r013_cached_decision_is_reused_until_the_inputs_change`, `test_r007_ollama_failure_exits_without_a_plan`.
Traces: R-007, S-005
Status: active

## L-021 Reclassify when the request changes

Date: 2026-12-30
Stage: build
Type: DECISION
What: `decision_json` stores the model's unrouted decision with a SHA-256 of the request, so a new model, folder list or snippet re-asks and a new threshold only re-routes.
Why: Cached decisions must not hide changed settings; the existing column holds both, so the schema is unchanged.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `file_cleanup/classifier.py` `classify_cached`.
Traces: R-013, R-014, S-005
Status: active

## L-022 Only the hash check fills _Duplicates

Date: 2026-12-30
Stage: build
Type: DECISION
What: `_Duplicates` is removed from the folders offered to and accepted from the model.
Why: A file that is not byte-identical is not a known duplicate.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `file_cleanup/config.py` `load_folders`.
Traces: R-003, R-006, S-005
Status: active

## L-023 S-005 interface and scope departures

Date: 2026-12-30
Stage: build
Type: DEVIATION
What: `classify_text(request, ollama_url, client)` replaces the planned signature, and `--vision-model` waits for S-006. Files that need Tier 2 stay "not classified yet".
Why: The request is built once for both the cache hash and the call, nothing uses a vision model yet, and a name-only guess for a scan would be cached.
Basis: ACTUAL
Evidence: `file_cleanup/classifier.py`; PLAN.md S-005 Interfaces and Not in this slice.
Traces: R-005, R-007, R-014, S-005, S-006
Status: active

## L-024 S-005 Ollama text classifier and routing

Date: 2026-12-30
Stage: build
Type: SLICE
What: Each non-duplicate text file is classified against the approved folders, with `_Review` routing below the confidence threshold. This also completes R-004's hand-off to the classifier.
Why: This is the first slice that decides where files go.
Basis: ACTUAL
Evidence: `python -m pytest tests` -> 34 passed on Python 3.11 and 3.12, 2026-12-30; a CLI run on 3 files against gemma4:12b exited 0 with expected folders, then re-ran from cache.
Traces: S-005, R-004, R-006, R-007, R-012, R-013, R-014
Status: active

## L-025 Show progress while classifying

Date: 2026-12-30
Stage: build
Type: PROPOSAL
What: Print one line per file as it is classified.
Why: A first run prints nothing until it ends, and each model call takes several seconds.
Basis: SPECULATIVE
Evidence: L-006 latency of 5.9 to 11.3 s per request; `file_cleanup/classifier.py` `classify_records`.
Traces: R-007
Status: open

## L-026 D-001 OCR package is now rapidocr

Date: 2026-12-30
Stage: build
Type: PLAN_CHANGE
What: `rapidocr` with `onnxruntime` replaces `rapidocr-onnxruntime` in D-001 and the S-006 plan block; pymupdf and python-docx are unchanged.
Why: `rapidocr-onnxruntime` 1.4.4 requires Python below 3.13, against C1.
Basis: ACTUAL
Evidence: PyPI metadata; the rapidocr 3.10.1 wheel bundles its three ONNX models; user choice on 2026-12-30.
Traces: R-005, S-006, D-001, L-001
Status: active

## L-027 Add rapidocr and onnxruntime

Date: 2026-12-30
Stage: build
Type: DECISION
What: `pyproject.toml` requires `rapidocr>=3.10` and `onnxruntime>=1.17`.
Why: They provide the `--tier2-mode ocr` path.
Basis: ACTUAL
Evidence: User choice on 2026-12-30; DESIGN.md D-001.
Traces: R-005, S-006, D-001
Status: active

## L-028 A damaged scan goes to _Review

Date: 2026-12-30
Stage: build
Type: DECISION
What: An image or scanned PDF that cannot be opened or read, or that Ollama rejects with HTTP 400, warns, is planned for `_Review` and is not cached.
Why: One damaged file must not stop the run.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `test_r005_damaged_scan_goes_to_review`.
Traces: R-005, S-006
Status: active

## L-029 S-006 interface departures

Date: 2026-12-30
Stage: build
Type: DEVIATION
What: `inspect_tier2` and the shared `build_request` replace `classify_vision`, and `extract_tier1` takes `min_chars`. PDF text and OCR are recomputed each run; model decisions are still cached.
Why: Text and image requests differ only in content, and a new `--min-chars` or `--tier2-mode` must apply to unchanged files.
Basis: ACTUAL
Evidence: `file_cleanup/extractor.py` `add_snippet`, `inspect_tier2`; `file_cleanup/classifier.py` `build_request`.
Traces: R-005, R-013, S-006
Status: active

## L-030 S-006 scanned PDF and image handling

Date: 2026-12-30
Stage: build
Type: SLICE
What: Images and PDFs with under `--min-chars` characters of text are classified from the first page by the vision model, or by local OCR plus the text model.
Why: Scans and photos had no usable text.
Basis: ACTUAL
Evidence: `python -m pytest tests` -> 40 passed on Python 3.11, 3.12 and 3.13, 2026-12-30; CLI runs on a PNG, a 12 MP JPEG and a scanned PDF against gemma4:12b filed all three as receipts in both modes.
Traces: S-006, R-005, R-014
Status: active

## L-031 An in-place re-run skips set-aside folders

Date: 2026-12-30
Stage: build
Type: DECISION
What: When source and destination are the same folder, `_logs`, `_Quarantine`, `_Duplicates` and `_Review` are not scanned, and a file already in its target folder is not moved.
Why: A re-run must not move set-aside files back out or renumber sorted ones.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `test_r011_in_place_rerun_leaves_sorted_files_alone`.
Traces: R-002, R-011, S-007
Status: active

## L-032 A failed move warns and the run continues

Date: 2026-12-30
Stage: build
Type: DECISION
What: A file that cannot be moved or restored, including one whose original path is now taken, is reported; the rest proceed and the run exits 1.
Why: One locked file must not stop the folder.
Basis: ACTUAL
Evidence: User answer on 2026-12-30; `test_r010_failed_rename`, `test_r010_undo_never_overwrites_and_picks_a_run`.
Traces: R-010, R-011, S-007
Status: active

## L-033 Move by rename, copying only across drives

Date: 2026-12-30
Stage: build
Type: DECISION
What: `move_file` uses `os.rename` and falls back to `shutil.move` only on `EXDEV`.
Why: `shutil.move` alone answers any failed rename with a copy, which would leave an unlogged duplicate of a locked file.
Basis: ACTUAL
Evidence: `file_cleanup/executor.py` `move_file`; a run on Windows on 2026-12-30 with `lease.md` held open left it in place and exited 1.
Traces: R-009, R-010, S-007
Status: active

## L-034 `undo_moves` takes loaded entries

Date: 2026-12-30
Stage: build
Type: DEVIATION
What: `load_run(log_path, run_id)` reads the log and `undo_moves(entries)` reverses it, replacing `undo_moves(log_path, run_id)`.
Why: The caller needs the number of entries to report failures and set the exit code.
Basis: ACTUAL
Evidence: `file_cleanup/__main__.py` `run_undo`.
Traces: R-010, S-007
Status: active

## L-035 S-007 apply and undo

Date: 2026-12-30
Stage: build
Type: SLICE
What: `--apply` moves files with numbered names on collision and appends each move to `<destination>/_logs/undo.jsonl`; `--undo` reverses the latest or a named run.
Why: Completes the plan: dry run, then reversible moves.
Basis: ACTUAL
Evidence: `python -m pytest tests` -> 57 passed on Python 3.11, 3.12 and 3.13, 2026-12-30; an apply and undo against gemma4:12b restored every moved file.
Traces: S-007, R-008, R-009, R-010, R-011
Status: active

## L-036 Skip hidden and system files

Date: 2026-12-30
Stage: build
Type: PROPOSAL
What: Leave files such as `desktop.ini`, `Thumbs.db` and dot-files out of the scan.
Why: Only hidden folders are skipped, so `--apply` can move these files.
Basis: SPECULATIVE
Evidence: DESIGN.md default ignore rules name folders only; `file_cleanup/scanner.py` `find_files`.
Traces: R-002
Status: open

## L-037 Trim the source and drop the SP-001 probe

Date: 2026-12-30
Stage: trim
Type: CHANGE
What: Removed the unused "not classified yet" fallback and `spikes/sp001_probe.py`, named the `_logs` folder once and split `build_parser` (T-001, U-001, TC-001 to TC-003). The probe that L-006 cites is in git history at 90f4a021.
Why: Approved trim findings; the user asked for grouped commits and said to remove the spike.
Basis: ACTUAL
Evidence: Commit 922a7a9c; 57 tests passed on those source changes; user instructions on 2026-12-30.
Traces: R-005, R-007, R-008, R-010, R-013, R-014, L-006, L-009
Status: active

## L-038 `classify_text` is now `request_decision`

Date: 2026-12-30
Stage: trim
Type: DEVIATION
What: The function PLAN.md S-005 names `classify_text` is renamed `request_decision`.
Why: It posts image requests as well as text (TC-001).
Basis: ACTUAL
Evidence: Commit 922a7a9c; `file_cleanup/classifier.py` `request_decision`.
Traces: R-005, R-007, S-005, L-023
Status: active

## L-039 Trim tests deeper than T1

Date: 2026-12-30
Stage: trim
Type: CHANGE
What: Removed or rewrote tests for TT-001 to TT-003, TT-006, TT-007, TT-009 to TT-011, TT-013 and TT-014. TT-004, TT-005, TT-008 and TT-012 were declined because they guard file safety.
Why: Tier T1 tests Must acceptance criteria through observable behavior; tests that L-015, L-020 and L-028 cite are gone, and each of those entries still rests on a user answer.
Basis: ACTUAL
Evidence: Commit 6b37ce85; `python -m pytest tests` -> 40 passed; user approval on 2026-12-30.
Traces: R-003, R-004, R-005, R-006, R-007, R-012, R-013, R-014
Status: active

## L-040 Restore the snippet cap test

Date: 2026-12-30
Stage: trim
Type: CHANGE
What: Added `test_r004_snippet_is_cut_at_snippet_chars`.
Why: TT-002 had removed the only check that the snippet is bounded, which R-004 requires.
Basis: ACTUAL
Evidence: `tests/test_tier1_extract.py`; `python -m pytest tests` -> 41 passed; user instruction on 2026-12-30.
Traces: R-004, L-039
Status: active

## L-041 Close out SPEC 0.1

Date: 2026-12-30
Stage: close
Type: CLOSE
What: Closed out SPEC version 0.1 with 14 of 19 trim findings applied and 5 declined.
Why: The user asked to close out.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`; `python -m pytest tests` -> 41 passed on Python 3.12, 2026-12-30.
Traces: L-040
Status: active
