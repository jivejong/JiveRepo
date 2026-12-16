# Engineering log: console-of-cringe-launcher

Opened: 2026-12-15
SPEC version: 1.0
Lock: tier T1; situation greenfield; style console-of-cringe-v1
Standard: engineering-log-standard 1.1

## L-001 Adopt static relative-path cabinet registry for file:// and HTTP compatibility

Date: 2026-12-15
Stage: design
Type: DECISION
What: Embedded the 12-cabinet metadata registry directly inside console_of_cringe/index.html and mapped all routes to relative ./{game_name}/index.html links.
Why: Avoids fetch() CORS restrictions when opening index.html directly from the local filesystem while matching the required directory layout.
Basis: ACTUAL
Evidence: R-001, R-002, DC-01, C1; index.html CABINETS array and selectCabinet() route builder.
Traces: R-001, R-002, DC-01, C1
Status: active

## L-002 Deliver 12-in-1 Console of Cringe Arcade Cabinet Launcher and standalone docs

Date: 2026-12-15
Stage: build
Type: SLICE
What: Implemented the coin-op cabinet selector (index.html) with keyboard/mouse navigation, live CRT attract-mode canvas previews, fullscreen launch, inline Cabinet Theater modal, and standalone README/SPEC/LOG docs.
Why: Unifies all 12 Console of Cringe cabinets into a single playable arcade front-end ready for IDE refinement.
Basis: ACTUAL
Evidence: index.html renderRomList(), drawAttractPreview(), openCabinetTheater(), and keyboard handler; companion README.md and launcher-SPEC.md; satisfies R-003, R-004.
Traces: R-003, R-004, C2, C3
Status: active