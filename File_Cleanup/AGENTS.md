# Working rules for local-file-cleanup-agent

## Lock

tier: T1
situation: greenfield
style: functional_purist
Run /clean-code-build with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- Existing situation: preserve every ID in invariants_to_preserve. Delete only what to_delete lists.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in /clean-code-build.

## Sessions

- Start every session with /clean-code-build. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- C1 (basis: given; technical): Python 3.11+ cross-platform implementation (Windows, macOS, Linux); use pathlib for all paths.
- C2 (basis: given; hardware): Target hardware is an NVIDIA RTX 5060 Ti with 16GB VRAM running locally.
- C3 (basis: given; technical): Local model serving via Ollama (OpenAI-compatible endpoint at http://localhost:11434/v1 by default).
- C4 (basis: chosen; safety): Dry-run is the default mode; mutations require --apply and are logged for --undo.
- C5 (basis: chosen; technical): Keep Tier 1 text extraction lightweight (e.g., PyMuPDF/pypdf for PDFs, python-docx for DOCX) and Tier 2 OCR/vision modular so the user can toggle OCR vs. direct vision model.
- C6 (basis: chosen; technical): Structured JSON output validation via Pydantic before any move is queued.
