# PLAN: JOSHUA-83 (SPEC version: 0.4)

All commands run from `Websites/war_games/`. "Serve" means `python -m http.server 8000` and open `http://localhost:8000`.

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| --- | --- | --- | --- | --- | --- | --- |
| SP-001 | Coastline budget spike | R-006 | Standalone coastline SVG | File ≤ 10,240 bytes and user confirms it is recognizable | S | none |
| S-001 | Walking skeleton | R-001, R-010 | Page loads; `LOOK` prints the bedroom | `node --test` passes, including size test; serve, type `LOOK`: bedroom text appears | S | none |
| S-002 | Parser and room graph | R-001, R-003 | Move, take, drop, inventory, gated exit | `node --test` passes parser and world tests | M | S-001 |
| S-003 | Plot chain and logon gate | R-002, R-004 | Full Phase 1 walkthrough reaches WOPR greeting | `node --test` passes plot walkthrough and early-JOSHUA tests | M | S-002 |
| S-004 | Teletype pacing, BAUD, flush, REBOOT | R-010 | Paced text, Esc flush, reboot | `node --test` passes reboot test; serve: `BAUD 300` visibly slower, Esc flushes | S | S-003 |
| S-005 | Procedural audio and MUTE | R-009 | Key clicks, DTMF, handshake, alarm audible | `node --test` passes cue tests; serve: dialing audible, `MUTE` silences immediately | S | S-004 |
| S-006 | WOPR modes through target entry | R-002, R-005, R-006 | Greeting, catalog, side, validated targets | `node --test` passes wopr tests | M | S-003 |
| S-007 | Theater map and moving tracks | R-006 | Arcs animate on SVG map per tick | `node --test` passes geo and tracks tests; serve: arcs advance after targets | M | SP-001, S-006 |
| S-008 | DEFCON escalation, countdown, launch | R-007 | DEFCON 5→1, 10 s countdown, launch | `node --test` passes escalation tests | S | S-007, S-005 |
| S-009 | Tic-Tac-Toe climax | R-008 | `TIC-TAC-TOE`, `0` → WINNER: NONE, DEFCON 5 | `node --test` passes tictactoe and climax tests | M | S-008 |
| S-010 | Diagnostics drawer | R-011 | `DEBUG` shows frame, flags, search metrics | `node --test` passes snapshot test; serve: `DEBUG` toggles drawer | S | S-009 |

Total: 6 S + 5 M ≈ 8 sessions. The SPEC has no appetite constraint.
Notes: Every done check includes the full `node --test` run, so the D-013 size test gates every slice.
Notes: All file and folder names are lowercase; import paths match case exactly (D-001).
Notes: Browser and audio checks are manual; Node cannot exercise Web Audio or rendering.
Notes: SP-001 can run in parallel with S-001 to S-006; only S-007 depends on it.

## SP-001 Coastline budget spike

Builds: `docs/spikes/sp-001-map.svg` with `viewBox="0 0 1000 400"` using the D-008 projection `x = (lon+170)/350*1000`, `y = (80−lat)/60*400` (lon −170..180, lat 20..80). Low-poly outlines of North America, Europe, and the USSR, hand-authored or simplified offline from Natural Earth (public domain). No external references.
Touches: `docs/spikes/` only; nothing shipped.
Interfaces: Path strings in the D-008 projection, copied verbatim into `shell/mapdata` by S-007 (D-008).
Exit: File ≤ 10,240 bytes; user confirms recognizable; result recorded in DESIGN SP-001 and the log.
Not in this slice: city markers and arcs (S-007).

## S-001 Walking skeleton

Builds: `LOOK` in BEDROOM prints its title and description (R-001); the payload test passes (D-013).
Touches: page (`index.html`, `style.css`), `core/engine`, `core/parser` (LOOK only), `core/world` (BEDROOM only), `shell/main` (instant text output); `tests/engine.test.js`, `tests/size.test.js`.
Interfaces: `initialState()` → `{phase: 1, world: {current_room, inventory, flags: {imsai_booted, sunnyvale_found, falken_researched, joshua_unlocked, modem_ready, modem_online}, rooms}, wopr: {DC-03 fields + mode}, last_frame: null, metrics: {boards_evaluated: 0, draws_found: 0, scenarios_aborted: 0}, settings: {baud: 1200, muted: false, debug: false}}`, all flags false (D-002, DC-01, DC-03).
Interfaces: `step(state, event)` → `{state, out}`; events `{type:'input', text}` and `{type:'tick'}`; out items `{t:'text', s}`, `{t:'sound', cue}`, `{t:'reboot'}` (D-002).
Interfaces: The shell calls `step` on Enter and redraws everything from `state` after every step (D-002).
Interfaces: `tests/size.test.js` sums `.html`, `.css`, `.js` outside `tests/` and `docs/` and asserts ≤ 133,120 bytes (D-013).
Not in this slice: other verbs and rooms (S-002); pacing (S-004); sound (S-005).

## S-002 Parser and room graph

Builds: R-001: valid commands resolve; unknown verb, unknown noun, or unreachable target gives an in-world rejection with state unchanged. R-003: TAKE moves an item into inventory; the gated exit blocks and describes the obstacle.
Touches: `core/parser`, `core/world`; `tests/parser.test.js`, `tests/world.test.js`.
Interfaces: `parse(text, lexicon)` → DC-02 frame `{raw_input, normalized_tokens, verb_id, direct_object_id, preposition_id, indirect_object_id, resolution_status}`; status is VALID, UNKNOWN_VERB, UNKNOWN_NOUN, UNREACHABLE, or PREREQUISITE_MISSING. Uppercase, split on spaces, drop THE/A/AN; pattern VERB [NOUN] [PREP NOUN] (D-003).
Interfaces: Verbs LOOK (L), EXAMINE (X, READ), GO (N, S, E, W, NORTH, SOUTH, EAST, WEST), TAKE (GET), DROP, INVENTORY (I), PUT, TURN ON, DIAL, CONNECT, HANG UP. Prepositions IN, ON (D-003).
Interfaces: Rooms and items per D-004. BEDROOM: W→DESK, S→HALLWAY; MAGAZINE. DESK: E→BEDROOM; IMSAI and COUPLER fixed, MANUAL portable. HALLWAY: N→BEDROOM, S→STREET (requires sunnyvale_found; blocked text "You have no reason to leave yet."); PHONE portable. STREET: N→HALLWAY, E→LIBRARY. LIBRARY: W→STREET; MICROFICHE and OBITUARY fixed.
Interfaces: Tests: `TAKE PHONE` in HALLWAY then `I` lists PHONE; `S` from HALLWAY at start is blocked and current_room unchanged; `XYZZY` gives UNKNOWN_VERB with state deep-equal before and after; `TAKE IMSAI` refused as fixed; `TAKE MANUAL` from BEDROOM gives UNREACHABLE (R-001, R-003).
Not in this slice: flag effects of TURN ON, DIAL, and others (S-003); Phase 2 tables (S-006).

## S-003 Plot chain and logon gate

Builds: R-002: each chain step sets its flag; skipping is blocked with a missing-prerequisite line. R-004: logon gate with exact text `IDENTIFICATION NOT RECOGNIZED BY SYSTEM`.
Touches: `core/world`, `core/engine` (LOGON input mode); `tests/plot.test.js`.
Interfaces: Chain per D-004. `TURN ON IMSAI` (at DESK) → imsai_booted. `PUT PHONE IN COUPLER` (holding PHONE, imsai_booted) → modem_ready. `DIAL 408` (modem_ready) → prints exchange scan with one carrier found, emits `dtmf:408`, sets sunnyvale_found. `CONNECT` (sunnyvale_found, at DESK) → emits `handshake`, sets modem_online, prints `LOGON:`. `READ MICROFICHE` (LIBRARY) → falken_researched. `READ OBITUARY` (falken_researched) → joshua_unlocked. Leaving DESK clears modem_online. Each prerequisite failure gives PREREQUISITE_MISSING and a one-line in-world hint.
Interfaces: While modem_online, input goes to the LOGON handler: `HELP GAMES` lists the catalog including FALKEN'S MAZE (clue); `HANG UP` clears modem_online; `JOSHUA` with joshua_unlocked → `phase: 2`, `wopr.mode: 'GREETING'`, prints `GREETINGS PROFESSOR FALKEN.`; anything else → `IDENTIFICATION NOT RECOGNIZED BY SYSTEM`, phase stays 1; `JOSHUA` without joshua_unlocked → same message plus "You'd need to know more about the system's designer." (R-002, R-004).
Interfaces: `JOSHUA` while not connected → `IDENTIFICATION NOT RECOGNIZED BY SYSTEM` plus "No carrier. Dial Sunnyvale first." (R-002, R-004).
Interfaces: Tests: scripted walkthrough reaches `phase === 2`; early `JOSHUA` leaves phase 1; each flag is set only by its own command.
Not in this slice: catalog behavior after logon (S-006); audio playback (S-005).

## S-004 Teletype pacing, BAUD, flush, REBOOT

Builds: R-010: paced output, flush, player-changeable baud, full reset.
Touches: `core/engine` (system commands), `shell/teletype`, `shell/main`; `tests/reboot.test.js`.
Interfaces: System commands checked before the parser in every mode (D-003, D-009). `BAUD n` with n in {300, 1200, 2400, 9600} sets `settings.baud`; any other n is rejected with the allowed list. `REBOOT` returns `initialState()` with current `settings` preserved and emits `{t:'reboot'}`.
Interfaces: `shell/teletype` keeps one queue and prints `baud / 10` characters per second; Esc flushes the whole queue immediately; `{t:'reboot'}` clears the queue, stops the tick interval, and clears the screen (D-009).
Interfaces: Test: after a walkthrough, `REBOOT` yields state deep-equal to `initialState()` except `settings` (R-010).
Not in this slice: MUTE (S-005); DEBUG (S-010).

## S-005 Procedural audio and MUTE

Builds: R-009: real-time synthesized cues; MUTE toggles immediately without interrupting play.
Touches: `shell/audio`, `shell/main`, `core/engine` (MUTE, cue emission); `tests/cues.test.js`.
Interfaces: Cues per D-010. `key`: short filtered noise, shell plays on each keypress. `tty`: per printed character, played by teletype. `dtmf:<digits>`: standard DTMF pairs, 100 ms per digit, 50 ms gap. `handshake`: 2225 Hz 1 s, 1270 Hz 1 s, filtered noise 0.5 s. `alarm`: alternating 880/660 Hz square, 3 cycles. `launch`: descending sawtooth sweep.
Interfaces: One master GainNode; AudioContext created on first keydown or click; `MUTE` flips `settings.muted` and the shell sets master gain to 0 or 1 immediately (D-010).
Interfaces: Tests: `DIAL 408` emits `{t:'sound', cue:'dtmf:408'}`; `CONNECT` emits `handshake`; `MUTE` twice returns muted to false.
Not in this slice: emitting `alarm` and `launch` (S-008).

## S-006 WOPR modes through target entry

Builds: R-005: catalog, in-character steering, side selection. R-006 criterion 2: unknown target rejected and re-prompted. R-002: film dialogue beats.
Touches: `core/wopr`, `core/engine`; `tests/wopr.test.js`.
Interfaces: Modes per D-005. GREETING: any input prints `SHALL WE PLAY A GAME?` → CATALOG. CATALOG: `LIST GAMES` prints FALKEN'S MAZE, BLACK JACK, GIN RUMMY, HEARTS, BRIDGE, CHECKERS, CHESS, POKER, FIGHTER COMBAT, GUERRILLA ENGAGEMENT, DESERT WARFARE, AIR-TO-GROUND ACTIONS, THEATERWIDE TACTICAL WARFARE, THEATERWIDE BIOTOXIC AND CHEMICAL WARFARE, GLOBAL THERMONUCLEAR WAR. A secondary title prints `WOULDN'T YOU PREFER A GOOD GAME OF GLOBAL THERMONUCLEAR WAR?` and stays in CATALOG. `GLOBAL THERMONUCLEAR WAR` (optional leading PLAY) prints `WHICH SIDE DO YOU WANT? 1. UNITED STATES 2. SOVIET UNION` → SIDE.
Interfaces: SIDE: `1` or `UNITED STATES` → player_side US; `2` or `SOVIET UNION` → USSR; then TARGETS_PRIMARY with prompt `PLEASE LIST PRIMARY TARGETS BY CITY:`, then TARGETS_SECONDARY with `PLEASE LIST SECONDARY TARGETS BY CITY:`, then ESCALATION with active_targets set (D-005, DC-03).
Interfaces: Cities per D-007. US list: LAS VEGAS, SEATTLE, NEW YORK, WASHINGTON, CHICAGO, LOS ANGELES, HOUSTON, OMAHA. USSR list: MOSCOW, LENINGRAD, KIEV, MINSK, MURMANSK, NOVOSIBIRSK, VLADIVOSTOK, PETROPAVLOVSK. Each has real lat/lon to one decimal. The player targets the opposing list; retaliation maps index i to index i. A line with any unknown name is rejected and the mode is unchanged.
Interfaces: Tests: secondary game keeps CATALOG; GTW → SIDE; `LAS VEGAS, SEATTLE` as USSR accepted; `PARIS` rejected with mode unchanged.
Not in this slice: track creation (S-007); ticks (S-007, S-008).

## S-007 Theater map and moving tracks

Builds: R-006 criterion 1: accepted targets update theater telemetry and render animated arcs.
Touches: `core/geo`, `core/wopr`, `shell/theater`, `shell/mapdata`, page and CSS (Phase 2 grid); `tests/geo.test.js`, `tests/tracks.test.js`.
Interfaces: `project(lat, lon)` → `{x, y}` using the SP-001 formula; `arcPoint(a, b, p)` → point on a quadratic Bézier whose control point is the midpoint raised by 30% of the a–b distance (negative y) (D-008).
Interfaces: On entering ESCALATION, vector_tracks gets one `{origin, destination, progress: 0, arc_type: 'missile'}` per primary target, one `'bomber'` per secondary target, and one reverse `'missile'` per primary target for retaliation (DC-03, D-007). Each tick adds 1/60 to progress, capped at 1 (D-006).
Interfaces: The shell starts a 1 s tick interval when phase becomes 2, adds class `phase2` to body to show the theater, draws coastlines from `shell/mapdata` (SP-001 paths), draws each track as a path from origin to its current point, and shows the DEFCON lamp from defcon_level (D-008).
Interfaces: Tests: `arcPoint` at p 0 and 1 returns the endpoints; 2 primary + 1 secondary targets give 5 tracks; 30 ticks give progress 0.5.
Not in this slice: DEFCON changes (S-008).

## S-008 DEFCON escalation, countdown, launch

Builds: R-007: DEFCON steps at thresholds with NORAD alerts; without intervention the 10 s countdown expires and the launch sequence concludes the run.
Touches: `core/wopr`, `shell/theater` (`launched` style); `tests/escalation.test.js`.
Interfaces: defcon_level from track progress: 0 → 5, ≥0.25 → 4, ≥0.5 → 3, ≥0.75 → 2, 1 → 1 (D-006). Each step emits text `NORAD ALERT: DEFCON n` and cue `alarm`. At DEFCON 2 also print `FALKEN: DID YOU EVER PLAY TIC-TAC-TOE?` (D-005).
Interfaces: At DEFCON 1 set countdown_seconds to 10 and mode COUNTDOWN; each tick decrements and prints `LAUNCH IN n`; at 0 set mode LAUNCHED, emit cue `launch` and launch-sequence text; afterwards only system commands are accepted (DC-03, D-005).
Interfaces: Tests: 15, 30, 45, 60 ticks give DEFCON 4, 3, 2, 1; 70 ticks give LAUNCHED; a non-system input after LAUNCHED is rejected.
Not in this slice: climax (S-009).

## S-009 Tic-Tac-Toe climax

Builds: R-008: exhaustive search resolves to a draw; futility applied to all scenarios; WINNER: NONE; DEFCON stands down to 5.
Touches: `core/tictactoe`, `core/wopr`; `tests/tictactoe.test.js`, `tests/climax.test.js`.
Interfaces: `searchAll()` → `{value: 0, boards_evaluated, draws_found}` from full unmemoized minimax over the empty board; draws_found counts the 9 opening moves whose value is a draw (expected 9) (D-011).
Interfaces: In ESCALATION or COUNTDOWN with defcon_level ≤ 2, `TIC-TAC-TOE` sets climax_status `'TIC_TAC_TOE_SEARCH'` and prints `NUMBER OF PLAYERS:`; `0` runs `searchAll()` and stores the counts in metrics. With defcon_level ≥ 3, `TIC-TAC-TOE` prints `LATER. LET'S FINISH THE GAME.` (D-005, DC-03).
Interfaces: Output after search: nine ASCII final boards (one per opening, each drawn); then `WINNER: NONE` after each of 12 scenario names: U.S. FIRST STRIKE, USSR FIRST STRIKE, NATO / WARSAW PACT, FAR EAST STRATEGY, MIDDLE EAST WAR, SEA BLOCKADE, ARCTIC ESCALATION, PACIFIC THEATER, EUROPEAN THEATER, CUBAN PROVOCATION, CHINESE ATTACK, SOVIET UNION DECAPITATION (scenarios_aborted = 12); then `A STRANGE GAME. THE ONLY WINNING MOVE IS NOT TO PLAY.` and `HOW ABOUT A NICE GAME OF CHESS?` (D-011, DC-04).
Interfaces: Final state: defcon_level 5, climax_status `'RESOLVED_NONE'`, countdown cleared, tracks emptied, mode RESOLVED (DC-03).
Interfaces: Tests: `searchAll().value === 0` and `draws_found === 9`; at DEFCON 2, `TIC-TAC-TOE` then `0` gives DEFCON 5 and RESOLVED_NONE; at DEFCON 4, `TIC-TAC-TOE` does not trigger the climax.
Not in this slice: drawer (S-010).

## S-010 Diagnostics drawer

Builds: R-011: drawer shows tokens, matched IDs, and flags in Phase 1, and search metrics in Phase 2.
Touches: `core/engine` (`snapshot`, `DEBUG`), `shell/drawer`, page and CSS; `tests/snapshot.test.js`.
Interfaces: `snapshot(state)` → `{frame: last_frame, flags: world.flags, phase, defcon_level, climax_status, metrics}` (DC-04, D-012). `DEBUG` flips `settings.debug`; when on, the shell shows pretty JSON in a `<pre>` drawer refreshed after every step (D-012).
Interfaces: Tests: after `TAKE PHONE`, `snapshot().frame.verb_id === 'TAKE'`; after the climax, `snapshot().metrics.draws_found === 9`.
Not in this slice: drawer styling beyond show and hide.

## Gate report (2026-12-07)

1. pass: R-001 to R-011 each appear in at least one slice.
2. pass: Every slice traces to at least one R-ID.
3. pass: D-001 to D-013 have Basis ACTUAL and at least one trace.
4. pass: No open questions; the coastline unknown is SP-001.
5. pass: AGENTS.md lists all 8 SPEC constraints verbatim.
6. pass: 6 S and 5 M; no L.
7. na: Greenfield; no to_delete or invariants.
8. pass: docs/ENGINEERING_LOG.md opened with header, L-001 (SPEC v0.2 → v0.3), and L-002 to L-014 (D-001 to D-013).
9. pass: All 11 slices have detail blocks; every Interfaces line names a D-ID, R-ID, or DC-ID.
Summary: Package for JOSHUA-83 at SPEC v0.3, T1, greenfield, style minimalist_surgeon. Thirteen decisions: ES modules on static HTTP with lowercase paths; pure `step()` engine with data outputs; table-driven parser; 5-room film plot chain; WOPR mode machine with the film's zero-player climax; 60 s flight with 15 s DEFCON steps and a 10 s countdown; fixed city tables; SVG map; baud 300/1200/2400/9600 default 1200; cue-driven Web Audio; exhaustive minimax; JSON diagnostics drawer; 130 KB size test. One spike (SP-001, coastline budget). Eleven slices, about 8 sessions. Nothing deferred. The user runs git; the agent proposes commit messages. Claude Code builds the slices; a separate model reviews them.
