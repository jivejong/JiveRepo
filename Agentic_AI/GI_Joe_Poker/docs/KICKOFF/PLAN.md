# PLAN: GI_Joe_Agentic_Poker (SPEC version: 0.5)

| Slice  | Goal                                                                                        | Traces                     | Demonstrable result                                                | Done check                                                                                                                                                                                  | Size | Depends       |
| ------ | ------------------------------------------------------------------------------------------- | -------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ------------- |
| SP-001 | Gemini structured-output and usage spike                                                    | R-005, R-010, R-011        | Script prints a validated BettingDecision and token counts         | `python spikes/sp001_gemini.py` with GEMINI_API_KEY set: prints a parsed BettingDecision and non-zero prompt and completion token counts; DESIGN SP-001 Result filled                       | S    | none          |
| S-001  | Walking skeleton: Spectate Hold'em with fold/check/call only, streamed to a bare table page | R-001, R-002, R-003, R-008 | Browser plays 5 Hold'em hands end to end                           | `python -m pytest -k "r001 or r003"` passes; `uvicorn app.main:app`, open http://127.0.0.1:8000/, click Start: 5 hands stream, "Match over" shows, stacks total 4000                        | M    | none          |
| S-002  | Full betting menu, raise cap, all-in, side pots, early end                                  | R-003, R-005               | Seeded 500-hand Hold'em stress test with all-ins                   | `python -m pytest -k "r003 or r005"` passes: 500-hand conservation, raise-cap table, early end, pre-computed deduction                                                                      | M    | S-001         |
| S-003  | Agent protocol, HeuristicAgent, driver retry and fallback, Polly tell                       | R-005, R-006, R-010        | Spectate table plays varied heuristic poker; Polly squawks appear  | `python -m pytest -k "r005 or r006 or r010"` passes; browser match shows raises and folds, and a tell event appears across 3 seeded runs                                                    | M    | S-002         |
| S-004  | 5-Card Draw variant and lobby variant selector                                              | R-001, R-003, R-004        | Lobby selects Draw; the draw phase logs "drew N"                   | `python -m pytest -k "r001 or r003 or r004"` passes, including 500-hand Draw conservation; a browser Draw match completes                                                                   | M    | S-003         |
| S-005  | Context slicer, Play Mode with human Seat 1, lobby seat selection                           | R-002, R-004, R-006, R-008 | Human plays Seat 1; opponents stay face-down                       | `python -m pytest -k "r002 or r004 or r006 or r008"` passes; browser: Seat 1 controls appear only on Seat 1's turn and opponent cards stay face-down                                        | M    | S-004         |
| S-006  | Spectator controls, X-Ray toggle, hand replay, Post-Match Summary                           | R-002, R-008, R-011        | Pause, Step, and X-Ray work; the summary lists replays             | `python -m pytest -k "r002 or r008 or r011"` passes; browser: Pause halts, Step advances one turn, X-Ray shows cards and thoughts, summary shows 4 stacks, winner, telemetry 0, and replays | M    | S-005         |
| S-007  | llm_client, LlmAgent, 150-call cap, Demo/Fallback badge, telemetry                          | R-005, R-010, R-011        | Live LLM table with token and cost counter; no key shows the badge | `python -m pytest -k "r005 or r010 or r011"` passes with network mocked; with a key, a browser match shows rising token and cost totals; without a key, the badge shows and tokens stay 0   | M    | S-006, SP-001 |
| S-008  | Post-hand reflection and opponent reads                                                     | R-007                      | Reads carry into later hands                                       | `python -m pytest -k r007` passes; X-Ray replay of Hand 2 shows Scarlett's read on Shipwreck                                                                                                | S    | S-007         |
| S-009  | Easter-egg unlock and Custom Table Forge                                                    | R-009, R-012               | Phrase unlocks the Forge; a forged character plays                 | `python -m pytest -k "r009 or r012"` passes; browser: "Knowing is half the battle" unlocks the Forge, it survives a reload, Generate shows the profile, and a match seats it                | M    | S-007         |
| S-010  | "Friday Night at The Pit" presentation                                                      | R-013                      | Retro broadcast layout with no overlaps                            | Browser at 1440x900, X-Ray on: 4 seats, pot, community cards, talk bubbles, and X-Ray panels render with no overlapping text                                                                | S    | S-009         |

Total: SP-001 (0.5) + 7 M (7) + 3 S (1.5) = 9 sessions. SPEC sets no appetite.

Notes:

- All commands run from Agentic_AI/GI_Joe_Poker.
- Dependencies by slice, each approved at build under B8: S-001 fastapi, uvicorn, pydantic, treys, pytest, httpx; SP-001 and S-007 google-genai and python-dotenv (for `uvicorn --env-file .env`).
- Rules conventions (raise cap, heads-up, odd chip, Play pacing) are recorded in DESIGN Assumptions.

## SP-001 Gemini structured output and usage

Builds: The SP-001 answer: one call to gemini-3.1-flash-lite through google-genai with response_mime_type JSON and the DC-04 BettingDecision Pydantic model as the response schema.
Touches: spikes/ only (throwaway).
Interfaces:

- DC-04 BettingDecision as the response schema.
- usage_metadata prompt and completion token counts (DC-08).
  Exit: Write in DESIGN SP-001 Result the working model ID, whether parsing is native or via model_validate_json, the usage field names, and input/output price per 1M tokens from Google's pricing page with the date checked. If the model ID fails, stop: changing it is a constraint change.
  Not in this slice: llm_client.py, retries, and telemetry (S-007).

## S-001 Walking skeleton

Builds: R-001 #1, Hold'em path: 2 hole cards each, Pre-Flop, Flop (3), Turn (1), River (1), Showdown. R-002 #2, Auto-Play part: AI turns advance every 1.5s. R-003 partial: shuffle, deal, button rotation, 1000 chips, 10/20 blinds, treys showdown, split pots, 5-hand end, total always 4000. Legal actions are only fold, check, and call, so no all-in can occur and one pot suffices; each AI seat plays check if legal, else call, an inline rule S-003 replaces.
Touches: engine (TableEngine, HoldemVariant), roster (gi_joe.json), api (POST /tables, GET /tables/{id}/stream, table store), static page (Start button and table render).
Interfaces:

- gi_joe.json holds all 5 DC-02 profiles: Snake Eyes, Shipwreck (hooks ["polly_bluff_tell"], hook_config {"probability": 0.35}), Scarlett, Roadblock, Duke, with the archetypes and speech constraints of R-006.
- POST /tables accepts DC-01; this slice requires variant "texas_holdem", mode "spectate", and 4 profiles, and returns {table_id} (D-007).
- Stream messages are `id: {event_id}` and `data: {OmniscientAuditEvent JSON}` (DC-06, D-002); the stream resumes after the Last-Event-ID header (D-001), and a new stream on a table ends the older one (D-007).
- table_snapshot is {hand_number, phase, pot_total, community_cards, seats: DC-05 players[]} (DC-06).
- Cards are 2-character strings, rank then suit: "Ah", "Td", "2c" (DC-05).
- The deal phase emits one "deal" event per seat with that seat as actor, so actor_hole_cards carries its cards (DC-06).
- One random.Random per table; tests pass a seed (D-009).
- Engine boundary: TableEngine(config, rng) exposing current_seat(), legal_actions(seat) returning DC-03 options, apply_action(seat, action_id), and the events it emits (constraint: PokerVariant / TableEngine, D-004).
- The table store expires tables after 30 minutes of inactivity, swept on create and access (D-001, DESIGN Assumptions).
- Tests: test_r001_holdem_phases, test_r003_chip_conservation (500 seeded hands), test_r003_match_ends_after_5_hands, test_r003_showdown_ranking_vectors (pair beats high card, wheel straight, kicker, exact split) (R-001, R-003, D-005).
  Not in this slice: raises, all-ins, side pots (S-002); Agent protocol (S-003); Draw (S-004); Play Mode (S-005); controls and X-Ray (S-006); LLM (S-007).

## S-002 Full betting and side pots

Builds: R-003 #1 (side pots and splits), R-003 #2 (raise cap), R-003 #3 (early end), and R-005 #1's engine half (pre-computed amounts).
Touches: engine.
Interfaces:

- Legal-action menu (DC-03), where amount is the chips moved from the stack by that action and P = `pot_total` + `to_call`. With `to_call` = 0: check, `bet_min_{20}`, `bet_half_{floor(P/2)}`, `bet_pot_{P}`. With `to_call` > 0: fold, `call_{to_call}`, `raise_min_{to_call + max(last_increment, 20)}`, `raise_half_{to_call + floor(P/2)}`, `raise_pot_{to_call + P}`. `all_in_{stack}` whenever stack > 0. An option whose amount is >= stack is replaced by all_in; for duplicate amounts keep the first id.
- Raise cap (R-003, DESIGN Assumptions): the opening bet and the pre-flop big blind are not raises; any later action that increases the current bet, including a raising all-in, is one. After 3 raises only fold, call, and an all-in that does not raise remain.
- Side pots are built from each seat's total contribution to the hand; each pot goes to the best eligible hand; splits divide evenly with the odd chip to the first winner left of the button (R-003).
- Heads-up and busted seats follow DESIGN Assumptions (R-003).
- The match ends after hand 5, or when only one seat holds chips, with a "match_end" event (R-003, DC-06).
- MockAgent (tests only) picks uniformly from the legal ids using the seed (constraint: pytest MockAgent suite).
- Tests: test_r003_chip_conservation_holdem (500 hands, all-ins reached), test_r003_raise_cap (table-driven), test_r003_early_end, test_r005_engine_deducts_precomputed_amount (R-003, R-005).
  Not in this slice: agent choice logic (S-003).

## S-003 Agents, fallback, Polly

Builds: R-005 #2, R-006 #2, and R-010's decision logic.
Touches: agents, api driver, engine (tell check).
Interfaces:

- Agent protocol: decide_bet(view: DC-05) -> BettingDecision; decide_draw(view) -> DrawDecision; reflect(public_hand_log, showdown_reveals, reads) -> OpponentReadUpdate (D-004, DC-04).
- The driver accepts a reply only if action_id is in legal_actions, or discard_indices are 0 to 3 unique indices in 0..4; a failure, exception, or schema error gets one retry, then check if legal else fold, or stand pat in the draw (R-005, D-004).
- HeuristicAgent, zero calls (R-010, D-004): strength = 1 - treys_rank/7462 once 5 or more cards are known. Pre-flop, a pair scores 0.5 + rank_value/28, otherwise (high + low)/28 plus 0.05 if suited plus 0.05 if connected (rank_value 2..14). bluff = rng.random() < bluff_frequency; effective = strength + 0.3 when bluffing. If to_call > 0 and effective < tightness x 0.5, fold. Else if effective > 1 - aggression x 0.5, take raise_pot or bet_pot when effective > 0.85, else raise_min or bet_min, falling back to call or check if none is legal. Else call or check. private_thought = "Heuristic: strength {x:.2f}"; table_talk = sample_table_talk. Draw: stand pat on a straight or better, else discard up to 3 of the lowest unpaired cards. reflect returns reads unchanged until S-008.
- Polly: after an accepted bet with bluffing true and "polly_bluff_tell" in hooks, if rng.random() < hook_config.probability, append a "tell" event with actor Shipwreck (R-006, D-009, DC-06).
- This slice replaces S-001's inline check-or-call rule with HeuristicAgent (D-004).
- Tests: test_r005_invalid_twice_falls_back (table-driven: bad id, 4 discards, exception), test_r006_polly_tell_rate (seeded, 1000 trials, rate within 0.30 to 0.40), test_r010_heuristic_full_match_legal (R-005, R-006, R-010).
  Not in this slice: LlmAgent (S-007); real reflection (S-008).

## S-004 5-Card Draw

Builds: R-001 #2, R-004 #2, and R-003 #1 for Draw.
Touches: engine (DrawVariant), static lobby (variant radio buttons).
Interfaces:

- Draw phases are deal 5, pre_draw, draw, post_draw, showdown; pre-draw action starts left of the big blind, post-draw left of the button (R-001, constraint: PokerVariant / TableEngine).
- The draw replaces the chosen indices from the deck; the public event is "draw_count" with message "{name} drew {n}", and discarded and replacement cards appear only in the actor's audit event (R-004, DC-06).
- DC-01 variant "five_card_draw" is accepted by POST /tables (DC-01, D-007).
- Tests: test_r001_draw_phases, test_r003_chip_conservation_draw (500 hands), test_r004_draw_log_hides_cards (R-001, R-003, R-004).
  Not in this slice: Play Mode draw controls (S-005).

## S-005 Isolation and Play Mode

Builds: R-004 #1, R-002 #1, R-008 #2 for the live hand, and R-006 #1.
Touches: isolation (slicer, projection), api (POST /tables/{id}/action), static (lobby seat pickers, mode selector, Seat 1 betting and draw controls).
Interfaces:

- build_view(state, seat) -> DC-05 is the only agent input (D-003, R-004).
- Play stream data is {public_event: PublicTableEvent, seat_view: DC-05 for seat 0}; seat_view.legal_actions is empty except on Seat 1's turn (D-002, DC-05, DC-06).
- DC-01 mode "play" with human_name and 3 AI profiles is accepted by POST /tables (DC-01).
- POST /action takes {action_id} or {discard_indices}; 409 if not Seat 1's turn, 422 if not legal (D-007, R-002).
- AI turns in Play Mode wait 1.5s, with no Pause/Step controls (R-002, DESIGN Assumptions).
- Seat pickers list exactly the 5 gi_joe.json characters (R-006).
- Tests: test_r004_view_excludes_other_seats (serialize every view across 50 seeded hands; no other seat's hole cards, private_thought, or bluffing), test_r002_play_waits_for_seat1, test_r008_play_stream_has_no_private_fields, test_r006_roster_is_five (R-002, R-004, R-006, R-008).
  Not in this slice: replay (S-006); custom characters (S-009).

## S-006 Controls, X-Ray, replay, summary

Builds: R-002 #2, R-008 #1, R-008 #2's replay half, and R-011 #1 with telemetry zeros until S-007.
Touches: api (POST /control, GET /hands/{n}), static (Pause/Resume/Step buttons, X-Ray toggle, summary view).
Interfaces:

- POST /tables/{id}/control {command: "pause" | "resume" | "step"}; step releases exactly one turn (D-007, R-002).
- GET /tables/{id}/hands/{n} returns that hand's OmniscientAuditEvent[], or 409 if the hand is not complete (D-007, D-002, DC-06).
- table_snapshot gains telemetry (DC-08).
- Summary shows final stacks, winner (most chips; ties listed jointly), telemetry, and a replay picker (R-011).
- X-Ray in Spectate is client-side show/hide of streamed audit fields (D-002, R-008).
- Tests: test_r002_pause_and_step, test_r008_replay_only_completed_hands, test_r011_summary_payload (R-002, R-008, R-011).
  Not in this slice: real token counts (S-007).

## S-007 LLM agents

Builds: R-005 #1 (LLM path), R-010 #1, and R-011 telemetry.
Touches: llm_client.py, agents (LlmAgent), api, static (badge and counter).
Interfaces:

- llm_client.generate(system, content, schema) -> (parsed model, prompt_tokens, completion_tokens); only this module imports google-genai (constraint: gemini via llm_client.py, DC-04, DC-08).
- Prompt order follows D-003: rules preamble, persona block, DC-05 JSON.
- Cost = tokens x the SP-001 prices, kept as module constants (DC-08, SP-001).
- A table uses HeuristicAgent when GEMINI_API_KEY is unset or llm_calls >= 150; then fallback_mode is true and the badge shows (R-010, D-004, DC-08).
- Tests, network mocked: test_r005_llm_action_maps_to_engine_amount, test_r010_no_key_zero_tokens, test_r010_cap_switches_to_fallback, test_r011_telemetry_accumulates (R-005, R-010, R-011).
  Not in this slice: reflection prompts (S-008); forge (S-009).

## S-008 Opponent modeling

Builds: R-007 #1.
Touches: agents (reflect), api driver (post-hand step).
Interfaces:

- After the pot settles, each AI seat with chips calls reflect with that hand's public events and any showdown reveals; the server keeps the first 2 sentences per opponent and stores them per agent as DC-05 your_opponent_reads (R-007, D-003, DC-04, DC-05).
- HeuristicAgent reflect writes "{opp}: last hand {k} raises, {c} calls, {f} folds." plus " Showed {hand class}." when revealed (R-007, R-010).
- Tests: test_r007_reads_carry_forward_private (seeded: Scarlett's Hand 2 view holds a read for Shipwreck; no other seat's view contains it) (R-007).
  Not in this slice: a reads UI beyond X-Ray replay.

## S-009 Forge

Builds: R-009 #1, R-009 #2, and R-012 #1.
Touches: roster (forge), api (POST /forge, revalidation in POST /tables), static (unlock check, Forge tab, localStorage).
Interfaces:

- Unlock: lowercase, strip punctuation and surrounding whitespace, collapse inner spaces, compare to "knowing is half the battle", checked on the player name field; localStorage keys "gijoe.unlocked" and "gijoe.custom" (R-009, D-006).
- POST /forge takes DC-07 and returns DC-02 with roster "custom", hooks [], persona_prompt <= 120 words, sliders in 0..1; generated profiles are editable before saving (R-009, D-006, DC-02, DC-07).
- 429 after 5 requests per 10 minutes per client IP (first X-Forwarded-For entry, else the peer address); 503 "Forge requires LLM" without a key, which disables Generate (R-012, R-010, D-006).
- POST /tables revalidates custom profiles with the same rules (R-012, D-006).
- Tests: test_r009_forge_returns_custom_profile (LLM mocked), test_r012_adversarial_persona_stays_legal (mocked reply "bet_999999" twice, then the safe action; stacks total 4000), test_r012_forge_rate_limit (R-009, R-012).
  Not in this slice: JSON import/export (SPEC later).

## S-010 Presentation

Builds: R-013 #1.
Touches: static CSS and markup only.
Interfaces: none new; restyles the S-006 views (R-013).
Not in this slice: sound effects (SPEC later).

## Gate report (2026-12-08)

1. pass: All of R-001 to R-013 appear in at least one slice.
2. pass: SP-001 and S-001 to S-010 all trace to R-IDs.
3. pass: D-001 to D-007 and D-009 have Basis ACTUAL and traces; D-008 moved to Rejected.
4. pass: Forge rate limit and no-key behavior resolved by the user; the Gemini unknown is SP-001.
5. pass: All 6 SPEC constraints are in AGENTS.md verbatim.
6. pass: 7 slices M, 4 S, none L.
7. na: greenfield.
8. pass: docs/ENGINEERING_LOG.md opened with L-001 to L-009.
9. fixed: Interfaces bullets that named no ID now name a D-ID, R-ID, DC-ID, or constraint; S-010's line names R-013.
   Summary: Eight active decisions: loop inside the SSE request, mode projection with the human's own DC-05 view, isolated prompt assembly, driver-enforced legality and fallback, treys, server-validated forge, a fixed HTTP surface, and one seeded RNG per table. One spike, SP-001, gates the LLM slices. Eleven slices total 9 sessions, from a Spectate Hold'em walking skeleton to presentation. Deferred: the Cloud Run deploy (SPEC 0.2 later), plus the existing later items.
