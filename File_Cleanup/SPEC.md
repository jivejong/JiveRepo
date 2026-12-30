<requirements_spec source="user_chat" version="0.1" project="local-file-cleanup-agent">
<goal>
<idea>A cross-platform Python CLI application that scans a source folder, detects duplicates and junk, extracts content from both born-digital and scanned documents/images, classifies each file using a local LLM served via Ollama, and sorts or quarantines files into a destination folder using an approved folder taxonomy.</idea>
<problem>Cluttered local folders (such as Downloads or scanned document piles) mix useful documents with vague filenames, exact duplicates, and stale junk. The user wants a safe, private, local-only tool to sort documents by content and clean up clutter while learning local LLM inference and tool/structured-output workflows on a 16GB GPU.</problem>
<success>Runs locally and offline on Windows, macOS, or Linux against an RTX 5060 Ti (16GB VRAM) using Ollama. A dry-run produces an inspectable plan with no filesystem mutations; running with --apply moves files into the approved destination folder taxonomy (or _Quarantine / _Duplicates) and writes a reversible undo log.</success>
<actors>
<actor>User: runs the CLI with source and destination arguments, reviews dry-run plans, executes --apply and --undo, and maintains the approved folder list.</actor>
<actor>Local filesystem: source directory (read during dry-run) and destination directory (target for sorted/quarantined files and logs).</actor>
<actor>Local LLM runtime (Ollama): serves the text/vision model locally for structured classification.</actor>
</actors>
</goal>

<tier visibility="local">T1; local single-user personal tool and learning project. <deviation>No cloud telemetry or external APIs: all classification and OCR happen on local hardware.</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>CLI source and destination arguments</title>
<statement>The system MUST accept a source folder path and a destination folder path as command-line arguments.</statement>
<verification>
<criterion>Given valid source and destination paths, when the CLI is invoked, then it scans the source path and targets the destination path for all planned or applied actions.</criterion>
<criterion>Given a missing or non-existent source path, when the CLI is invoked, then it exits with a non-zero status code and a clear error message without modifying any files.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-02" status="active">
<title>Recursive scan and ignore rules</title>
<statement>The system MUST scan the source directory recursively and skip configured hidden, system, or developer directories (e.g., .git, node_modules, __pycache__).</statement>
<verification>
<criterion>Given a source folder containing nested subfolders and a .git directory, when the scan runs, then nested user files are included in the manifest and files inside .git are excluded.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-03" status="active">
<title>Deterministic exact duplicate detection</title>
<statement>The system MUST detect exact duplicate files using SHA-256 content hashes before calling the LLM, computing hashes only for files that share the same byte size.</statement>
<verification>
<criterion>Given two identical files with different names in the source folder, when the scan runs, then one copy is retained as the primary candidate and the extra copy is flagged for _Duplicates without an LLM call.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-04" status="active">
<title>Tier 1 born-digital content extraction</title>
<statement>The system MUST extract a bounded text snippet from born-digital files (at minimum .txt, .md, .csv, .pdf, and .docx) to include with file metadata during classification.</statement>
<verification>
<criterion>Given a text-based PDF named scan_001.pdf containing tax-related text, when extraction runs, then the extracted snippet is passed to the classifier alongside filename, extension, size, and modified date.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-05" status="active">
<title>Tier 2 scanned PDF and image handling</title>
<statement>The system MUST inspect image-only PDFs and common image files (.png, .jpg, .jpeg, .webp) via local OCR and/or a local vision-capable model when Tier 1 text extraction yields insufficient text.</statement>
<verification>
<criterion>Given a scanned image-only PDF or photo of a receipt, when Tier 1 yields fewer than the configured minimum character threshold, then Tier 2 extracts text via OCR or passes the rendered first page to the local vision model.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-06" status="active">
<title>Guided folder taxonomy</title>
<statement>The system MUST supply the LLM with a configurable list of acceptable destination folder names and constrain the model's move decision to that approved list.</statement>
<verification>
<criterion>Given an approved folder list configured in the project, when the LLM returns a classification, then target_folder matches an entry from the approved list (or _Review / _Quarantine).</criterion>
<criterion>Given a model response containing an unapproved folder name, when validation runs, then the system rejects the unapproved path and routes the item to _Review.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-07" status="active">
<title>Structured classification output</title>
<statement>The system MUST request and validate a structured JSON decision from the local LLM containing action, target_folder, confidence, and reason.</statement>
<verification>
<criterion>Given a file sent to the classifier, when the model responds, then the output validates against the FileDecision schema (action in keep/move/quarantine, confidence 0.0–1.0, non-empty reason).</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="F-08" status="active">
<title>Dry-run by default</title>
<statement>The system MUST operate in dry-run mode by default, making zero filesystem changes unless an explicit --apply flag is provided.</statement>
<verification>
<criterion>Given a CLI run without --apply, when execution completes, then all files in source remain untouched, destination files are not moved, and a reviewable plan file (CSV or JSONL) is written.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="F-09" status="active">
<title>Non-destructive quarantine instead of delete</title>
<statement>The system MUST NOT permanently delete files; any file marked for cleanup or removal MUST be moved to a _Quarantine subfolder inside the destination directory when --apply is set.</statement>
<verification>
<criterion>Given a file classified as quarantine, when --apply runs, then the file is moved to &lt;destination&gt;/_Quarantine/ and is not unlinked or sent to the trash.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="F-10" status="active">
<title>Reversible undo log</title>
<statement>When --apply moves any file, the system MUST append the source path, destination path, timestamp, and reason to an append-only undo log, and provide an --undo command to reverse those moves.</statement>
<verification>
<criterion>Given a completed --apply run that moved N files, when --undo is executed against that log, then the N files are moved back to their original source paths without overwriting existing files.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="F-11" status="active">
<title>Collision-safe file moves</title>
<statement>The system MUST NOT silently overwrite an existing file at the destination path when moving files.</statement>
<verification>
<criterion>Given a destination folder that already contains invoice.pdf, when another file named invoice.pdf is moved there, then the incoming file is suffixed uniquely (e.g., invoice_1.pdf) and the existing file is preserved.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="should" source="F-12" status="active">
<title>Low-confidence routing</title>
<statement>When a classification reports confidence below a configurable threshold (default 0.7), the system SHOULD route the file to _Review (or leave it in place) rather than filing it into a specific category folder.</statement>
<verification>
<criterion>Given a classification with confidence 0.55 and threshold 0.7, when the plan is built, then the file's target_folder is set to _Review.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="should" source="F-13" status="active">
<title>Idempotent manifest caching</title>
<statement>The system SHOULD persist scan results and LLM classifications in a local SQLite or JSONL manifest so re-running with tweaked rules or reviewing dry-run output does not force re-hashing unchanged files.</statement>
<verification>
<criterion>Given an unchanged file already recorded in the manifest with matching size and mtime, when scan runs again, then its cached hash and metadata are reused.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="should" source="F-14" status="active">
<title>Configurable model and runtime endpoint</title>
<statement>The system SHOULD allow the Ollama base URL, text model name, and vision model name to be configured via CLI flags or environment variables with sensible local defaults.</statement>
<verification>
<criterion>Given a user sets a different model name via CLI flag or env var, when classification runs, then requests are sent to that model instead of the hardcoded default.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">FileRecord (scan manifest): src_path (str), size_bytes (int), extension (str), modified_at (ISO-8601 str), sha256 (str | null, computed on size collisions), extraction_tier (none | tier1_text | tier2_ocr | tier2_vision), snippet (str, truncated to configured char limit).</contract>
<contract id="DC-02">FileDecision (LLM structured output): action (keep | move | quarantine), target_folder (str, must be in approved taxonomy or system folders), confidence (float 0.0–1.0), reason (str, single concise line).</contract>
<contract id="DC-03">Approved Folder Taxonomy (default config list): Documents/Finance_Taxes, Documents/Receipts_Invoices, Documents/Medical, Documents/Legal_Contracts, Documents/Manuals_Guides, Documents/Work_Career, Documents/Personal, Media/Photos, Media/Screenshots, Media/Videos_Audio, Software/Installers_Archives, Code_Projects, _Duplicates, _Quarantine, _Review.</contract>
<contract id="DC-04">UndoLogEntry (JSONL): run_id (str), timestamp (ISO-8601 str), src_path (str), dst_path (str), action (str), reason (str).</contract>
</data_contracts>

<non_goals>
<item>Permanent file deletion (rm/unlink): quarantine only for safety.</item>
<item>Cloud LLM APIs or remote OCR services: all processing runs locally.</item>
<item>Live background folder watching / daemon mode in v1: manual CLI invocation only.</item>
<item>Email/PST/IMAP cleanup: separate project.</item>
<item>GUI or web dashboard in v1: CLI + reviewable CSV/JSONL plan only.</item>
<item>Automated file renaming in v1 (deferred until folder sorting is validated).</item>
</non_goals>

<later>
<item priority="could">Optional suggested_filename field for renaming messy scan names (e.g., scan_001.pdf -&gt; 2026-04-12_Electric_Bill.pdf).</item>
<item priority="could">Two-pass model escalation: run a fast 3B–4B model first and escalate low-confidence items to a 12B–14B model.</item>
<item priority="later">Scheduled runs or watchdog mode for automatic Downloads triage.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: Python 3.11+ cross-platform implementation (Windows, macOS, Linux); use pathlib for all paths.</constraint>
<constraint basis="given" area="hardware">C2: Target hardware is an NVIDIA RTX 5060 Ti with 16GB VRAM running locally.</constraint>
<constraint basis="given" area="technical">C3: Local model serving via Ollama (OpenAI-compatible endpoint at http://localhost:11434/v1 by default).</constraint>
<constraint basis="chosen" area="safety">C4: Dry-run is the default mode; mutations require --apply and are logged for --undo.</constraint>
<constraint basis="chosen" area="technical">C5: Keep Tier 1 text extraction lightweight (e.g., PyMuPDF/pypdf for PDFs, python-docx for DOCX) and Tier 2 OCR/vision modular so the user can toggle OCR vs. direct vision model.</constraint>
<constraint basis="chosen" area="technical">C6: Structured JSON output validation via Pydantic before any move is queued.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Tiers 1 (born-digital text) and 2 (scanned PDFs / images) are both in scope for v1.</assumption>
<assumption status="confirmed">The LLM chooses the destination folder, guided and constrained by the configurable approved folder list in DC-03.</assumption>
<assumption status="confirmed">Exact duplicate detection runs deterministically before invoking the LLM.</assumption>
<assumption status="open">Finalize whether Tier 2 defaults to local OCR (e.g., RapidOCR/Docling/Tesseract) + text LLM, direct vision LLM via Ollama, or both.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="design">Should Tier 2 OCR run directly into the text model, or pass rendered first-page images straight to a multimodal Ollama model?</question>
<question blocks="design">What minimum character threshold from Tier 1 should trigger Tier 2 fallback (e.g., 50 non-whitespace characters)?</question>
<question blocks="design">Should the approved folder taxonomy live in a separate taxonomy.yaml/json file so users can edit it without touching Python code?</question>
<question blocks="nothing">Are there any additional custom folders you want added to DC-03 before coding begins?</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-29" r_ids="R-001 to R-014">Initial spec drafted from user requirements: cross-platform Python CLI, Tiers 1 and 2 content sorting, guided LLM folder taxonomy, dry-run default, quarantine, and undo log.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-29">
<check n="1" result="pass">Core goals (CLI args, duplicate cleanup, Tier 1 &amp; Tier 2 content sorting, guided taxonomy, dry-run, quarantine, undo) map to R-001 through R-014.</check>
<check n="2" result="pass">Every requirement includes a priority, source, and observable verification criteria.</check>
<check n="3" result="pass">Safety invariants (dry-run default, no permanent delete, collision-safe moves, undo log) are explicit Must requirements.</check>
<check n="4" result="pass">Data contracts DC-01 through DC-04 define the manifest, LLM decision schema, default folder taxonomy, and undo log.</check>
<summary>Decided: cross-platform Python CLI using local Ollama on an RTX 5060 Ti (16GB VRAM). Supports Tier 1 text extraction and Tier 2 scanned PDF/image inspection, guided by a configurable approved folder list. Defaults to dry-run with CSV/JSONL plan output, moves junk to _Quarantine and duplicates to _Duplicates when --apply is passed, and supports --undo.</summary>
</gate_report>
</requirements_spec>