# Trim baseline

Date: 2026-12-08
Commit: 0660a9ca757a24b7b5cfbfccd9cd1435f37a01a3

The repository has no test suite (accepted by the user on 2026-12-08). The check below is a temporary headless Chrome behaviour script run outside the repository; it is not committed.

| Measure | Value |
|---|---|
| Behaviour checks | 70 passed, 1 failed (R-019 criterion 2 by keyboard, a known bug), 0 skipped |
| Runtime | about 15 s |
| Coverage | no tool |
| Source lines (JS, CSS, HTML) | 3955 |
| Test lines | 0 |
| Test-to-implementation ratio | 0% |
| Source files | 23 (21 JS, 1 CSS, 1 HTML) |
| Dependencies | 0 |
| Deepest call chain | 6: popup ✕ handler, `handleWin`, `awardKeyframe`, `emitChange`, HUD `sync`, `syncHint` |

Firefox is not installed on the machine used, so every check ran in Chrome only.
