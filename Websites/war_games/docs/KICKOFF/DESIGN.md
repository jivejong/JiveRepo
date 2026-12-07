# DESIGN: JOSHUA-83 (SPEC version: 0.4)

## Shape

- Page: `index.html` + `style.css`: terminal pane, input line, DEFCON lamp, SVG theater pane (Phase 2), diagnostics drawer.
- `core/` (pure ES modules, no DOM; imported by browser and `node --test`): `parser`, `world` (Phase 1 data + rules), `wopr` (Phase 2 mode machine, targets, escalation), `tictactoe`, `engine`, `geo`.
- `shell/` (browser only): `main` (input, timers), `teletype`, `theater`, `mapdata`, `audio`, `drawer`.
- Flow: input line → `engine.step(state, {type:'input'})`; 1 s interval → `step(state, {type:'tick'})`. Returns `{state, out[]}`; out items are text, sound cues, or reboot. Shell renders `out` and redraws theater, DEFCON lamp, and drawer from `state`.
- State = DC-01 world + DC-03 theater + last DC-02 frame + metrics + settings. DC-04 is a projection of it.
- `tests/` imports `core/` only, plus a payload-size test.

## Decisions

### D-001 Module delivery

Decision: Native ES modules served from any static HTTP host. All file and folder names are lowercase; import paths match case exactly.
Options: B single inline HTML (opens from file://, but Node tests must extract script from HTML; fragile) | C classic scripts on a global namespace loaded in tests via `node:vm` (opens from file://, but adds globals, script-order coupling, and test harness boilerplate).
Why: Only option where tests import exactly the shipped code with no harness. Lowercase rule prevents imports that work on Windows and break on case-sensitive hosts.
Basis: ACTUAL
Traces: constraint: zero-dependency vanilla JS, no build step; constraint: `node --test` only
Revisit when: The app must open by double-clicking `index.html`.
Status: active

### D-002 Engine

Decision: One state object and one pure function `step(state, event) → {state, out[]}`; events are input and tick; time enters only as tick events; reboot returns a fresh initial state.
Options: B event-bus/classes (more components; wall-clock leaks into tests).
Why: Ticks become test inputs, so R-007 escalation, countdown, and R-010 reset are testable without real time; out items are data, so sound and text are assertable.
Basis: ACTUAL
Traces: R-001, R-003, R-007, R-010; DC-01, DC-02, DC-03
Revisit when: A requirement needs non-tick asynchrony.
Status: active

### D-003 Parser

Decision: Table-driven lexicon (verbs with synonyms, nouns with aliases, prepositions); uppercase, tokenize, drop THE/A/AN; match VERB [NOUN] [PREP NOUN] into a DC-02 frame. Phase 2 uses a per-mode input table. System commands (BAUD, MUTE, REBOOT, DEBUG) are checked before either; rejection sets resolution_status and leaves state unchanged.
Options: B regex per command (duplicates vocabulary; no structured frame for R-011) | C full grammar parser (excess for verb-noun).
Why: Smallest structure that yields the DC-02 frame and the in-world rejections R-001 requires.
Basis: ACTUAL
Traces: R-001, R-004, R-005, R-006, R-011; DC-02
Revisit when: A command needs more than one preposition.
Status: active

### D-004 Phase 1 world and plot chain

Decision: 5 rooms. BEDROOM (start; W→DESK, S→HALLWAY; MAGAZINE with Protovision ad and Sunnyvale area code). DESK (IMSAI 8080, acoustic COUPLER, portable MANUAL). HALLWAY (portable PHONE handset; exit S→STREET requires `sunnyvale_found`, else "You have no reason to leave yet."). STREET (→LIBRARY). LIBRARY (MICROFICHE, OBITUARY). Chain: `TURN ON IMSAI` → imsai_booted; `PUT PHONE IN COUPLER` → modem_ready; `DIAL 408` war-dialer → sunnyvale_found; `CONNECT` → modem_online and `LOGON:`; `READ MICROFICHE` → falken_researched; `READ OBITUARY` (requires falken_researched) → joshua_unlocked; `JOSHUA` at LOGON (requires modem_online and joshua_unlocked) → Phase 2. modem_online clears on leaving DESK. Wrong logon prints `IDENTIFICATION NOT RECOGNIZED BY SYSTEM`; an early JOSHUA adds a missing-prerequisite hint. modem_ready and modem_online are connection flags alongside the four DC-01 milestones.
Options: B 4 rooms, phone in bedroom (no home for the R-003 gated exit) | C 6 rooms with school (no R-ID needs it).
Why: Smallest graph that follows the film beats and holds a gated exit. Approved by the user 2026-12-07.
Basis: ACTUAL
Traces: R-002, R-003, R-004; DC-01; assumption: 4–6 room graph
Revisit when: A playtester stalls at a step not implied by the film.
Status: active

### D-005 Phase 2 mode machine and climax trigger

Decision: WOPR modes GREETING → CATALOG → SIDE → TARGETS_PRIMARY → TARGETS_SECONDARY → ESCALATION → COUNTDOWN → LAUNCHED, or CLIMAX → RESOLVED. Secondary games get an in-character reply that steers to Global Thermonuclear War. Climax per film: at DEFCON 2 or 1, `TIC-TAC-TOE` → `NUMBER OF PLAYERS:` → `0`. Earlier, `TIC-TAC-TOE` gets an in-character deferral. At DEFCON 2 a Falken hint line prints. RESOLVED and LAUNCHED accept only system commands.
Options: B free verb-noun in Phase 2 (the film's prompts are fixed questions; adds grammar for nothing).
Why: The film's Phase 2 is prompt-driven; a mode table is the smallest model of it.
Basis: ACTUAL
Traces: R-002, R-005, R-007, R-008; DC-03; SPEC v0.3 assumption on climax trigger
Revisit when: Later catalog games are scheduled.
Status: active

### D-006 Escalation timing

Decision: 1 s tick. Wave flight 60 s from target acceptance. DEFCON by track progress: 0 → 5, 0.25 → 4, 0.5 → 3, 0.75 → 2, 1.0 → 1; then a 10 s countdown; launch at t=70 s. Climax window is 25 s. Each step emits a NORAD teletype alert and an alarm cue.
Options: B 40 s flight (15 s window, tight while teletype prints) | C 90 s flight (mid-game drag).
Why: Gives a film-aware player time to type the trigger while keeping tension. Approved by the user 2026-12-07.
Basis: ACTUAL
Traces: R-007, R-008; DC-03 countdown_seconds
Revisit when: Playtest shows the window is missed by players who know the trigger.
Status: active

### D-007 Targets and strike model

Decision: Fixed city table, 8 per side, with map coordinates; the player targets the opposing side. A comma-separated list with any unknown name is rejected whole and re-prompted. Retaliation uses a fixed index mapping. Primary targets get missile arcs; secondary get bomber arcs.
Options: B seeded RNG (deterministic but adds a component no R-ID needs).
Why: Deterministic outcomes with the least machinery.
Basis: ACTUAL
Traces: R-006; DC-03
Revisit when: A new target requirement appears.
Status: active

### D-008 Theater map

Decision: SVG, `viewBox="0 0 1000 400"`, equirectangular crop lon −170..180, lat 20..80 (`x = (lon+170)/350*1000`, `y = (80−lat)/60*400`). Low-poly coastline paths (SP-001). Tracks are quadratic Bézier curves whose point at progress p is a pure function in `core/`. Phosphor green, with incoming missiles in amber.
Options: B Canvas (needs a redraw loop and more code).
Why: Declarative static outline; only arcs change; arc math testable in Node.
Basis: ACTUAL
Traces: R-006; constraint: native SVG or 2D Canvas vector primitives
Revisit when: SP-001 shows the outline cannot fit its budget.
Status: active

### D-009 Teletype pacing and system commands

Decision: Characters per second = baud / 10. Allowed baud 300, 1200, 2400, 9600; default 1200. `BAUD <n>` changes it during play. Esc flushes the current buffer. `REBOOT` resets the engine and clears the shell timers, queue, and map; player settings (baud, mute) carry across reboot.
Options: B on-screen controls (more markup and CSS).
Why: Commands meet R-010 with no extra UI components. Values approved by the user 2026-12-07.
Basis: ACTUAL
Traces: R-010
Revisit when: Mobile play makes typed commands impractical.
Status: active

### D-010 Audio

Decision: The engine emits named sound cues (`key`, `tty`, `dtmf:<digits>`, `handshake`, `alarm`, `launch`) as out items; `shell/audio` synthesizes each with OscillatorNode, a short noise buffer, BiquadFilterNode, and GainNode. Dialing uses standard DTMF pairs; handshake uses Bell 103 tones (2225/1270 Hz). One master gain node; `MUTE` sets it to 0 or 1 immediately. AudioContext is created on the first keydown or click.
Options: B core calls audio directly (core would depend on the DOM and be untestable in Node).
Why: Keeps `core/` testable and puts all Web Audio in one shell component.
Basis: ACTUAL
Traces: R-009; constraint: native Web Audio API; assumption: lazy audio init
Revisit when: None expected.
Status: active

### D-011 Tic-Tac-Toe search

Decision: Full unmemoized minimax over the whole game tree from the empty board, run synchronously on trigger. Records boards_evaluated (nodes visited), draws_found (of the 9 openings, those whose value is a draw), and the root value (draw). The terminal then shows the nine drawn games and `WINNER: NONE` for each of 12 fixed GTW scenarios (scenarios_aborted), the closing lines, and DEFCON returns to 5.
Options: B memoized search (count collapses to unique positions) | C precomputed draw (violates "exhaustive" in R-008).
Why: Honest exhaustive count that completes in well under 100 ms.
Basis: ACTUAL
Traces: R-008, R-011; DC-03 climax_status; DC-04
Revisit when: The search exceeds 100 ms on the slowest test device.
Status: active

### D-012 Diagnostics drawer

Decision: `snapshot(state)` in `core/` returns DC-04; the shell prints it as pretty JSON in a `<pre>` drawer toggled by `DEBUG`, refreshed after every step.
Options: B structured table UI (more markup and code).
Why: Smallest way to show tokens, slots, flags, and search counts.
Basis: ACTUAL
Traces: R-011; DC-04
Revisit when: None expected.
Status: active

### D-013 Payload budget check

Decision: A `node --test` test sums bytes of all shipped `.html`, `.css`, `.js` files (excluding `tests/` and `docs/`) and fails above 133,120 bytes. Planning allocation: map data 10 KB, core 50 KB, shell 35 KB, HTML/CSS 10 KB (105 KB, 25 KB headroom).
Options: B manual check at TRIM (catches overruns late).
Why: Makes the 130 KB ceiling a gate on every slice.
Basis: ACTUAL
Traces: constraint: 130 KB payload ceiling
Revisit when: None expected.
Status: active

## Spikes

### SP-001 Coastline size budget

Blocks: R-006 / D-008, D-013
Timebox: half a session
Exit: A standalone SVG using the D-008 projection, at most 10,240 bytes, that the user confirms is recognizable. Hand-authored or simplified offline from public-domain data; no external assets.
Result: Fits. `docs/spikes/sp-001-map.svg` is 7,029 bytes (Natural Earth 1:110m, simplified offline; `coast` path plus dashed `ussr-border` path); user confirmed it 2026-12-07.

## Assumptions

- The app is served over HTTP (D-001); locally via any static server, e.g. `python -m http.server`.
- Deployed to GitHub Pages from a branch root holding only the shipped files; no workflow (user decision 2026-12-07).
- "10 seconds" in R-007 is the post-DEFCON-1 launch countdown (DC-03 countdown_seconds), per SPEC v0.3.
- Film dialogue is limited to short canonical lines needed for the R-002 plot beats.

## Open questions

- None.

## Rejected (do not revisit without new evidence)

- Canvas rendering: D-008.
- Precomputed Tic-Tac-Toe draw: D-011; violates R-008.
- Seeded RNG for strikes: D-007; no R-ID needs it.
- On-screen buttons for system commands: D-009.
- Classic scripts with `node:vm` test loading: D-001.
- Single-file inline HTML: D-001.
