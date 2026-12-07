# Working rules for Retro Notepad

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
Apply the build prompt (`Prompts/clean-code/04-build.md`) with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md or docs/KICKOFF/SPEC.draft.md. They are archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- S-005 is held. Do not start it until the user says so.

## Testing

- Node's built-in runner covers what can be tested without a browser: text logic, file lists and the line limit.
- Criteria that need a browser are verified by the step checks in PLAN.md, by hand. Do not install a test package to automate them.
- Never report a phone check as passed unless the user reports it.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- Slices span several sessions. Tick a step box in PLAN.md when its check passes, and resume at the first unticked step.
- A slice is done when the log holds an active SLICE entry for it. S-001 is done only when the log holds active SPIKE entries for all of SP-001, SP-002 and SP-003.

## Project constraints

- (given, technical) HTML, CSS and JavaScript only. No frameworks, runtime dependencies or build step.
- (given, technical) Installable PWA, served over HTTPS or localhost.
- (given, technical) Works on desktop and mobile browsers.
- (given, technical) All assets are local. Every font has a recorded license that permits this use.
- (given, technical) The editing surface is a native textarea element.
- (given, technical) Single page. Switching skins never reloads or navigates, and the textarea is never replaced.
- (given, technical) Small, readable files using native ES modules. Proposed layout, open to change in design: index.html, manifest.webmanifest, sw.js, css/ (base, skins), js/ (editor, files, skins, boot, sound), fonts/, icons/.
- (chosen, technical) No source file over 300 lines.
- (given, technical) Adding a skin requires no change to editor code.
- (given, technical) Key clicks are synthesized with Web Audio.
- (given, technical) Artwork is original. No vendor logos or icons are copied.
- (chosen, technical) MIT license in the project folder. Each font keeps its own license, which must allow redistribution in a public repository.
- (chosen, technical) Reference photos and screenshots are linked, not committed.
- (chosen, technical) No analytics or tracking. Documents never leave the device.
- (chosen, technical) Files up to 1 MB must open, edit and save. No speed target.
- (chosen, technical) No installed test packages. Automated tests, if any, use Node's built-in test runner.
- (chosen, environment) Test targets: Chrome and Firefox on Windows, Safari on iPhone, Chrome on Android. No Mac.
- (chosen, environment) Hosted on GitHub Pages over HTTPS, at no cost.
- (chosen, environment) Local development serves the folder with python -m http.server.
- (chosen, environment) No time limit for the project.
- (given, working) Each machine's screen and boot text are checked against emulator or photo references before they are built.
- (given, working) Build order: spikes; editor and file handling; skin system proven with C64 and IBM 5150, including boot and sound; the other nine skins; PWA install, offline support and publishing, held until the user starts them.
- (chosen, working) The coding agent is Claude Code, using a cheaper model than the planning model.
- (chosen, working) The user runs all git write commands. The agent proposes commit messages with no co-author trailer.
- (chosen, working) The user reviews at the end of each slice.
- (chosen, technical) The recovery copy and preferences are kept in localStorage under keys prefixed for this app.
- (chosen, technical) Files are read and written with the File System Access pickers where present, otherwise a file input and a download.
- (chosen, technical) Offline use is a hand-written service worker; a new version takes over on the next launch.
- (chosen, environment) Publishing is a manual push of the project folder to its own repository by the user. No GitHub Actions workflow is added or edited.
