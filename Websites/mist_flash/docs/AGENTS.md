# Working rules for Who Killed Flash

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
Apply the build prompt with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- Suspect identities appear only in js/content.js and js/scenes/verdict.js (D-011).
- Every interactive element is a native `<button>` or `<input>`. Only the vault switch, Sound and Motion carry `data-keep` (D-007). The one exception is the Memo Study letter link, an `<a>` that is never on screen while the switch is flipped.

## Commits

- Do not commit or push. The user runs git.
- At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs. The commit message carries no Co-Authored-By or other AI attribution trailer.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.
- Local check: `python -m http.server 8000` in this folder, then http://localhost:8000/ in the latest Chrome and Firefox.

## Project constraints

- Vanilla JavaScript and HTML. (basis: given, technical)
- No SWF files. (basis: given, technical)
- Soundboard sounds are generated; no audio files. (basis: given, technical)
- Vector Gallery runs at 60 fps. (basis: given, technical)
- 60 fps is measured on the user's own machine. (basis: chosen, technical)
- The dead-plugin icon is original art. (basis: given, technical)
- Scene art: ten existing 2560x1600 images, about 27 MB. (basis: given, technical)
- Latest stable desktop Chrome and Firefox. (basis: chosen, technical)
- Smallest window: 1280x800. (basis: chosen, technical)
- Internet required; no offline mode. (basis: chosen, technical)
- No player data, analytics or external services. (basis: chosen, technical)
- No third-party libraries or fonts. (basis: chosen, technical)
- No load-time budget. (basis: chosen, technical)
- Desktop browser; public. (basis: given, environment)
- Static hosting; no server-side code. (basis: chosen, environment)
- Cost ceiling $0; no build step; no deadline. (basis: chosen, environment)
- One coding agent: Claude Code. (basis: chosen, working)
- Plan on a higher model; code on a lower one. (basis: chosen, working)
- The user makes all commits; weekday commits and pushes after 6 PM ET. (basis: chosen, working)
- User review at the end of each stage. (basis: chosen, working)
