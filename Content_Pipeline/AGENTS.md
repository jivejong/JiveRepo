# Working rules for publishing_orchestrator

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

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Creator-only actions

- Never run ratify or approve, and never answer their prompts (R-008, R-018, D-006). Ask the creator to run them, including in done checks.
- Never ask for, read or print a publishing credential. The creator enters it (R-024).

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in /clean-code-build.

## Sessions

- Start every session with /clean-code-build. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [environment, given] Appetite: 1-2 weekends.
- [environment, given] AI enrichment costs stay under $1 per month.
- [working, given] Start with weekly planning sessions; longer horizons use the same plan format.
- [technical, chosen] Each step can be rerun on its own without repeating completed work, so a workflow engine can wrap it later.
- [technical, chosen] Python and ffmpeg.
- [technical, chosen] SQLite holds the records.
- [technical, chosen] Two Docker containers from one image on Docker Desktop: a worker without publishing credentials, and a publisher that holds them.
- [technical, chosen] Claude Haiku 5.5 is the AI provider for curation and drafting.
- [technical, observed] Docker Desktop starts when the creator signs in to Windows, not at boot (checked 2026-12-30).
- [technical, observed] Bluesky accepts videos up to 10 minutes and 300 MB from an account with a verified email (checked 2026-12-30).
- [environment, given] Runs on Windows on the creator's main rig.
- [technical, given] Music sources are video or audio recordings only.
- [working, given] Code lives in its own JiveRepo folder. Recordings, plans, outbox files, the catalog and the ledger stay out of Git because JiveRepo is a public portfolio.
- [working, given] One coding agent works on the project, planning on a higher model and coding on a lower one.
- [working, given] The agent proposes commit messages; the creator makes every commit.
- [working, given] Weekday commits and pushes happen after 18:00 ET.
- [technical, observed] Reddit stopped accepting public API access requests on 2026-10-31 and ends remaining public access in March 2027 (checked 2026-12-29).
- [technical, observed] TikTok restricts direct posts from unaudited apps to private viewing (checked 2026-12-29).
- [technical, given] Substack, Medium (new tokens) and Hacker News have no usable official write API.
- [technical, given] The Facebook Reels publishing API caps Reels at 90 seconds.
