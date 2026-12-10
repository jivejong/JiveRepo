# Engineering log: GI_Joe_Agentic_Poker

Opened: 2026-12-08
SPEC version: 0.2
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard 2

## L-001 Game loop runs inside the SSE request

Date: 2026-12-08
Stage: design
Type: DECISION
What: A table advances only inside its open stream request and resumes from Last-Event-ID on reconnect (D-001).
Why: One driver with no task lifecycle and no LLM spend without a viewer, under the SSE constraint.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-001; R-002, R-008; SPEC constraint FastAPI + SSE; user approval 2026-12-08.
Traces: D-001, R-002, R-008
Status: active

## L-002 Stream projection by mode with the human's own DC-05 view

Date: 2026-12-08
Stage: design
Type: DECISION
What: Spectate streams OmniscientAuditEvent; Play streams PublicTableEvent plus Seat 1's DC-05 view and serves audit events only for completed hands (D-002).
Why: One boundary projection enforces R-008 and reuses the agents' isolation path for the human.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-002; R-008 criterion 2; DC-05, DC-06; user approval 2026-12-08.
Traces: D-002, R-004, R-008, R-011
Status: active

## L-003 Prompt holds only rules, persona block, and DC-05 view

Date: 2026-12-08
Stage: design
Type: DECISION
What: LLM input is a fixed rules preamble, a delimited flavor-only persona block, and the serialized DC-05 view, with DC-04 output schemas (D-003).
Why: Leak tests assert on one serialized input, and persona text cannot reframe the rules.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-003; R-004 criterion 1, R-012 criterion 1; user approval 2026-12-08.
Traces: D-003, R-004, R-007, R-012
Status: active

## L-004 One Agent protocol with driver-enforced legality and fallback

Date: 2026-12-08
Stage: design
Type: DECISION
What: LlmAgent and HeuristicAgent share one protocol; the driver validates replies, allows one retry, then applies the safe action, and switches to HeuristicAgent with no key or at 150 calls (D-004).
Why: R-005 and R-012 hold for every agent type because one place enforces them.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-004; R-005 criterion 2, R-010 criterion 1; user approval 2026-12-08.
Traces: D-004, R-005, R-010, R-012
Status: active

## L-005 treys for hand evaluation

Date: 2026-12-08
Stage: design
Type: DECISION
What: Hands are ranked with treys for both 5-card and best-of-7 evaluation (D-005).
Why: It satisfies the constraint's lightweight Python evaluator with no compile step.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-005; SPEC constraint PokerVariant / TableEngine; user approval 2026-12-08.
Traces: D-005, R-001, R-003
Status: active

## L-006 Forge compiles server-side and revalidates on table create

Date: 2026-12-08
Stage: design
Type: DECISION
What: POST /forge compiles and caps DC-02 profiles, POST /tables revalidates custom profiles, the limit is 5 per 10 minutes per client IP, and no key returns 503 (D-006).
Why: localStorage is user-editable, so R-012 can hold only at the server boundary.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-006; R-012 criterion 1; user answers on rate limit and no-key behavior 2026-12-08.
Traces: D-006, R-009, R-010, R-012
Status: active

## L-007 HTTP surface

Date: 2026-12-08
Stage: design
Type: DECISION
What: Routes are POST /tables, GET stream, POST action, POST control, GET hands/{n}, POST /forge, and static files at / (D-007).
Why: The minimum set covering both modes, replay, and forge.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-007; R-002, R-008, R-009, R-011; user approval 2026-12-08.
Traces: D-007, R-002, R-008, R-009, R-011
Status: active

## L-008 One seeded RNG per table

Date: 2026-12-08
Stage: design
Type: DECISION
What: One random.Random per table drives the shuffle, the Polly tell at probability 0.35, and heuristic bluffs; tests pass a seed (D-009).
Why: Makes the 500-hand conservation tests and the R-006 tell-rate test deterministic.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-009; R-006 criterion 2; SPEC constraint pytest MockAgent suite; user approval 2026-12-08.
Traces: D-009, R-003, R-006, R-010
Status: active

## L-009 SPEC 0.2: Cloud Run deploy deferred to later

Date: 2026-12-08
Stage: design
Type: PLAN_CHANGE
What: SPEC bumped 0.1 to 0.2 with the Cloud Run deploy added as a SPECULATIVE later item; D-008 and its deploy slice were withdrawn.
Why: The user chose to defer deployment during Design.
Basis: ACTUAL
Evidence: SPEC.md change_log entry 0.2; user instruction "Drop it to later" 2026-12-08.
Traces: D-008, SPEC 0.2 change_log
Status: active

## L-010 google-genai and python-dotenv approved; project runs on Python 3.14

Date: 2026-12-09
Stage: build
Type: DECISION
What: The user approved google-genai and python-dotenv (PLAN dependency note) and chose Python 3.14 in a project .venv, which satisfies the 3.11+ constraint. pydantic comes in with google-genai.
Why: SP-001 needs a live Gemini call; the default python is 3.10.6, below the constraint.
Basis: ACTUAL
Evidence: User instructions "You may use them" and "use 3.14" on 2026-12-09; .venv\Scripts\python reports google-genai 3.8.0, pydantic 2.14.4.
Traces: SP-001, PLAN dependency note, AGENTS.md constraint Python 3.11+
Status: active

## L-011 SP-001: Gemini structured output and usage work as designed

Date: 2026-12-09
Stage: build
Type: SPIKE
What: gemini-3.1-flash-lite returned a BettingDecision parsed natively through response_schema, with prompt 60 and candidates 104 tokens in usage_metadata; paid Standard price is $0.25 in and $1.50 out per 1M tokens.
Why: Settles D-003 and D-004 inputs and the DC-08 cost constants for S-007; the price came from a summarized fetch, not verbatim page text.
Basis: ACTUAL
Evidence: .venv\Scripts\python spikes\sp001_gemini.py printed the parsed BettingDecision, prompt_token_count 60, candidates_token_count 104; DESIGN.md SP-001 Result; pricing checked 2026-12-09.
Traces: SP-001, R-005, R-010, R-011, D-003, D-004
Status: active

## L-012 fastapi, uvicorn, treys, pytest, httpx approved for S-001

Date: 2026-12-09
Stage: build
Type: DECISION
What: The user approved installing fastapi, uvicorn, treys, pytest, and httpx into the project .venv for S-001.
Why: The PLAN dependency note requires approval at build under B8; treys on Python 3.14 was the D-005 revisit risk.
Basis: ACTUAL
Evidence: User reply "yes" on 2026-12-09; installed fastapi 0.166.0, uvicorn 0.56.0, treys 0.1.8, pytest 9.2.0, httpx 0.29.0; treys ranked a royal flush 1 on Python 3.14.
Traces: S-001, D-005, PLAN dependency note
Status: active

## L-013 S-001 walking skeleton: Spectate Hold'em streams 5 hands

Date: 2026-12-09
Stage: build
Type: SLICE
What: TableEngine with HoldemVariant plays 5 Hold'em hands with fold/check/call; POST /tables and the SSE stream with Last-Event-ID resume drive it at 1.5s per turn; a bare static page renders it.
Why: First end-to-end path for R-001 #1, R-003 partial, R-002 #2 (auto-play only), and R-008 streaming.
Basis: ACTUAL
Evidence: python -m pytest -> 9 passed; live uvicorn run streamed 151 events and 80 turns in 121s, hands 1-5, ending "Match over" with chips totalling 4000.
Traces: S-001, R-001, R-002, R-003, R-008, D-001, D-002, D-005, D-007, D-009
Status: active

## L-014 Dependency manifest for the project

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Add requirements.txt listing the approved dependencies so the .venv can be rebuilt from the repo.
Why: Nothing in the repo records the installed packages and versions; no slice's Touches list names a manifest.
Basis: SPECULATIVE
Evidence: Packages installed per L-010 and L-012; PLAN S-001 Touches names no manifest file.
Traces: L-010, L-012
Status: accepted (user instruction "L-014 - Yes", 2026-12-09)

## L-015 S-002 full betting menu, raise cap, all-ins, side pots, early end

Date: 2026-12-09
Stage: build
Type: SLICE
What: TableEngine now offers the DC-03 menu (check/bet, fold/call/raise sizes, all-in), caps raises at 3 per round, splits side pots by contribution, and ends the match when one seat holds chips.
Why: Completes the engine half of R-003 #1-#3 and R-005 #1 so every pot is conserved and every deduction is pre-computed.
Basis: ACTUAL
Evidence: python -m pytest -k "r003 or r005" -> 14 passed; full suite -> 16 passed; six engine mutations (raise count, all-in at cap, pot eligibility, early end, action reopening, deduction) each failed a test.
Traces: S-002, R-003, R-005, D-004, D-009
Status: active

## L-016 MockAgent is a chooser function until the Agent protocol exists

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: S-002 tests drive the engine with a seeded chooser lambda (uniform pick from the legal ids) instead of a class named MockAgent.
Why: The Agent protocol that a MockAgent would implement is built in S-003; the chooser meets the PLAN's behavior now.
Basis: ACTUAL
Evidence: tests/test_table.py test_r003_chip_conservation_holdem; PLAN S-002 Interfaces MockAgent line; constraint pytest MockAgent suite.
Traces: S-002, S-003, R-003
Status: active

## L-017 Acceptance coverage for rules conventions

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Add requirement criteria for heads-up blind order, busted-seat button skipping, and min-raise sizing, then test them.
Why: These DESIGN conventions are built in the engine but no R-ID criterion covers them, so B11 forbids tests for them.
Basis: SPECULATIVE
Evidence: DESIGN Assumptions (heads-up, busted seats); PLAN S-002 menu formula; SPEC R-003 criteria #1-#3 name none of them.
Traces: L-015, R-003
Status: accepted (user instruction "L-017 approve", 2026-12-09; supersedes the earlier rejection)

## L-018 S-003 agents, driver fallback, Polly tell

Date: 2026-12-09
Stage: build
Type: SLICE
What: The Agent protocol, HeuristicAgent, and the driver's retry-then-fallback now run every AI turn, and Shipwreck's Polly tell fires on a bluff at hook_config probability, replacing S-001's check-or-call rule.
Why: Completes R-005 #2, R-006 #2, and the zero-LLM decision logic of R-010.
Basis: ACTUAL
Evidence: python -m pytest -k "r005 or r006 or r010" -> 8 passed; full suite -> 23 passed; live uvicorn match streamed 219 events with raises, folds, all-ins, a tell, and chips totalling 4000; five logic mutations each failed a test.
Traces: S-003, R-005, R-006, R-010, D-004, D-009
Status: active

## L-019 DC-05 view builder built in S-003, not S-005

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: S-003 builds AgentContextView (DC-05) and build_view in isolation.py, which PLAN assigns to S-005; S-005 keeps its leak tests and Play projection.
Why: decide_bet(view: DC-05) cannot be built or tested without a view, and DESIGN names isolation as the only exit for hidden data.
Basis: ACTUAL
Evidence: PLAN S-003 Interfaces line 1 and S-005 Interfaces line 1; app/isolation.py; DESIGN Shape (isolation).
Traces: S-003, S-005, D-003, D-004, R-004
Status: active

## L-020 Decisions carry thoughts and table talk into events in S-003

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: apply_action takes the agent's BettingDecision, attaches private_thought and bluffing to the action event, and emits a public table_talk event; no PLAN line states this.
Why: HeuristicAgent's private_thought and table_talk have nowhere else to go, and S-006's X-Ray reads streamed audit fields.
Basis: ACTUAL
Evidence: PLAN S-003 HeuristicAgent line (private_thought, table_talk) and S-006 line "streamed audit fields"; app/engine.py apply_action and _speak.
Traces: S-003, S-006, R-005, R-008, DC-06
Status: active

## L-021 Name the failure cause in the fallback thought

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: When the driver falls back, put the last agent error or the rejected action_id in the fallback decision's private_thought.
Why: Today every fallback reads "no valid reply after one retry", so a dead LLM key or schema error is invisible; T1 errors should name the cause.
Basis: SPECULATIVE
Evidence: app/main.py decide_with_retry discards the exception; AGENTS.md tier T1 rule "Errors name the input and the cause".
Traces: L-018, R-005, D-004
Status: accepted (user instruction "L-021 yes", 2026-12-09)

## L-022 S-004 5-Card Draw variant and lobby selector

Date: 2026-12-09
Stage: build
Type: SLICE
What: DrawVariant (5 hole cards, pre_draw, draw, post_draw) runs through the same TableEngine as Hold'em, with apply_draw replacing 0-3 cards and publishing only "{name} drew {n}"; POST /tables accepts five_card_draw and the lobby has variant radio buttons.
Why: Completes R-001 #2, R-004 #2, and R-003 #1 for Draw, and lets the heuristic draw logic from S-003 run.
Basis: ACTUAL
Evidence: python -m pytest -k "r001 or r003 or r004" -> 17 passed; full suite -> 27 passed; live uvicorn Draw match streamed 156 events through pre_draw, draw, post_draw, showdown with chips totalling 4000; four of five logic mutations failed a test.
Traces: S-004, R-001, R-003, R-004, D-005, DC-06
Status: active

## L-023 Draw rule conventions without acceptance criteria

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Add requirement criteria for all-in seats still drawing, an empty legal-action list during the draw phase, and the pre-draw and post-draw action order, then test them.
Why: S-004 builds these as PLAN states, but no R-ID criterion covers them, so B11 forbids tests; a mutation that stopped all-in seats drawing passed the suite.
Basis: SPECULATIVE
Evidence: PLAN S-004 Interfaces line 1; SPEC R-001 #2 and R-003 criteria; mutation of the draw-phase pending list left 27 tests passing.
Traces: L-022, R-001, R-003
Status: rejected (user delegated "You decide", 2026-12-09; Claude decided: DESIGN Assumptions and PLAN S-004 already record the Draw conventions and no requirement needs more at T1)

## L-024 S-005 Play Mode with Seat 1 controls and isolated stream

Date: 2026-12-09
Stage: build
Type: SLICE
What: Seat 1 plays three AI seats through POST /tables mode play and POST /tables/{id}/action, and the stream sends public events plus Seat 1's own DC-05 view and waits for Seat 1's action. The lobby has a mode selector, five-character seat pickers, and Seat 1 betting and draw controls.
Why: Completes R-002 #1, R-004 #1, R-006 #1, and R-008 #2 for the live hand.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -> 33 passed; live uvicorn Play matches (Hold'em and Draw, 1.5s pacing) each reached match_end with 18 Seat 1 turns, no private field in any message, and chips totalling 4000. Headless Chrome showed exactly the five characters in each seat picker; of five mutations, four failed a test and one (driver never waits) hung the suite.
Traces: S-005, R-002, R-004, R-006, R-008, D-001, D-002, D-007
Status: active

## L-025 Play stream message adds your_turn, drops history, and marks the turn on the last event of a batch

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: The Play stream message carries a your_turn flag and a seat_view without public_history, and only the last event of a batch can set your_turn. seat_view shows the table as it is when the event is sent, which can be a later hand than the event.
Why: A Draw turn has no legal actions to signal it, the client already holds the log, and a live client that acted on an earlier event of a batch got a 409.
Basis: ACTUAL
Evidence: PLAN S-005 Interfaces line 2 names {public_event, seat_view}; app/isolation.py stream_payload; the live double-submit 409 occurred before the last-in-batch rule and not in the two live matches after it.
Traces: S-005, D-002, DC-05, DC-06
Status: active

## L-026 Seat names: duplicates and length are unspecified

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Decide whether a human_name equal to an AI character's name, the same character in two seats, and a very long human_name are rejected, renamed, or allowed.
Why: Names label the log and S-008 will key opponent reads by name, but no R-ID states a rule, so B1 forbids building one.
Basis: SPECULATIVE
Evidence: SPEC DC-01 and R-009 set no limit on human_name or duplicate seats; app/main.py create_table rejects only a blank human_name.
Traces: L-024, R-006, R-009
Status: accepted, rename chosen (user instruction "L-026 rename", 2026-12-09)

## L-027 S-006 Spectator controls, X-Ray, hand replay, Post-Match Summary

Date: 2026-12-09
Stage: build
Type: SLICE
What: Spectate tables now take Pause, Resume, and Step on POST /control, serve completed hands' audit events on GET /hands/{n}, and carry DC-08 telemetry in every snapshot. The page has the control buttons, an X-Ray toggle over the streamed audit fields, and a Post-Match Summary with stacks, winner, telemetry, and a replay picker.
Why: Completes R-002 #2, R-008 #1, the replay half of R-008 #2, and R-011 #1 with telemetry zeros until S-007.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -> 38 passed (four runs). Headless Chrome against live uvicorn at 1.5s pacing: Pause held the log, Step added events and stayed paused, Resume reached "Match over", X-Ray showed cards, private thought, and public talk, and the Spectate and Play summaries listed 5 replays with thoughts and cards. Four mutations (pause ignored, step never consumed, live hand replayable, winner is seat 0) each failed a test.
Traces: S-006, R-002, R-008, R-011, D-001, D-002, D-007
Status: active

## L-028 S-006 touches engine and models for telemetry and the winner line

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: S-006 changed engine.py and models.py, which its Touches line omits: the snapshot holds a Telemetry (DC-08) with fallback_mode true until S-007, and the match_end message now names the winner or winners before the final stacks.
Why: PLAN says the snapshot gains telemetry, and computing the winner on the server lets test_r011_summary_payload check it in pytest instead of in browser code.
Basis: ACTUAL
Evidence: PLAN S-006 Interfaces lines 3 and 4 and Touches line; app/engine.py snapshot and _end_match; test_r011_summary_payload and test_r011_tied_winners_are_listed_jointly.
Traces: S-006, R-011, DC-08
Status: active

## L-029 Unspecified Pause, Step, and replay edge behavior

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Confirm or change four choices the spec does not state: Step on a running table returns 409, any control on a Play table returns 409, a second Step before the first turn runs releases only one turn, and a hand number outside 1..completed returns 409 rather than 404.
Why: R-002 and D-007 name only the happy paths, so these are my picks; none adds a feature.
Basis: SPECULATIVE
Evidence: SPEC R-002 criterion 2; PLAN S-006 Interfaces lines 1 and 2; DESIGN Assumptions (Play has no Pause/Step); app/main.py control_table and hand_audit.
Traces: L-027, R-002, D-007
Status: accepted (user instruction "L-029 confirm", 2026-12-09)

## L-030 Dependency manifest added

Date: 2026-12-09
Stage: build
Type: CHANGE
What: Added requirements.txt pinning fastapi, uvicorn, treys, google-genai, python-dotenv, pytest, and httpx at the versions installed in the project .venv.
Why: The user accepted L-014 so the .venv can be rebuilt from the repo.
Basis: ACTUAL
Evidence: requirements.txt; .venv\Scripts\python -m pip list shows the same seven versions; user instruction "L-014 - Yes" on 2026-12-09.
Traces: L-014, L-010, L-012
Status: active

## L-031 Fallback decisions name the failure cause

Date: 2026-12-09
Stage: build
Type: CHANGE
What: decide_with_retry builds the fallback from the last failure, so private_thought reads "illegal action_id 'bet_999999'", "invalid discard_indices [...]", or "RuntimeError: API down" instead of one fixed sentence.
Why: The user accepted L-021; a dead key or schema error was invisible under T1's "errors name the cause" rule.
Basis: ACTUAL
Evidence: test_r005_invalid_twice_falls_back asserts the cause in the fallback thought (pytest -> 38 passed); user instruction "L-021 yes" on 2026-12-09.
Traces: L-021, R-005, D-004
Status: active

## L-032 Duplicate seat names get a numeric suffix

Date: 2026-12-09
Stage: build
Type: CHANGE
What: create_table renames a later seat whose name repeats an earlier one to "Name 2", "Name 3" (case-insensitive), and treats "Dealer" as taken; Seat 1 keeps its name and a human_name length limit stays unset.
Why: The user chose rename for L-026, and unique names keep the log and S-008's reads unambiguous.
Basis: ACTUAL
Evidence: Ad-hoc run: human Duke with two AI Dukes seats Duke, Duke 2, Duke 3; four AI seats of three Dukes plus Snake Eyes seat Duke, Duke 2, Duke 3, Snake Eyes; human " dealer " becomes "dealer 2". No R-ID covers this, so B11 allows no test; user instruction "L-026 rename" on 2026-12-09.
Traces: L-026, app/main.py rename_duplicates
Status: active

## L-033 S-007 LLM agents, 150-call cap, Demo/Fallback badge, telemetry

Date: 2026-12-09
Stage: build
Type: SLICE
What: llm_client.generate and LlmAgent play AI seats through Gemini when GEMINI_API_KEY is set, count calls, tokens, and cost into the table's DC-08 telemetry, and hand every seat to HeuristicAgent at the 150-call cap or with no key. The page shows a Demo/Fallback badge and a live token and cost line.
Why: Completes R-005 #1 on the LLM path, R-010 #1, and R-011 telemetry, with prices read from Google's page for the SP-001 constants.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -> 43 passed; live uvicorn with the key: Hold'em 46 calls and $0.0517, Draw 50 calls and $0.0571, 0 fallbacks, chips 4000, and with no key 77 heuristic decisions and telemetry 0. Headless Chrome showed the badge with no key and rising tokens and cost with one, and five mutations (cap ignored, completion tokens uncounted, wrong price, key check ignored, fallback agents never installed) each failed a test.
Traces: S-007, R-005, R-010, R-011, D-003, D-004, SP-001
Status: active

## L-034 Prompt view leaves out per-event table snapshots

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: LlmAgent serializes the DC-05 view without table_snapshot on each public_history event, since players, pot, and community cards already carry the current state.
Why: D-003 says the serialized DC-05 view; each snapshot repeated the whole table in every history event and would multiply the token cost.
Basis: ACTUAL
Evidence: app/agents.py LlmAgent._ask exclude argument; test_r005_llm_action_maps_to_engine_amount asserts no hidden card or thought in the captured prompt; the live matches averaged about 3,900 prompt tokens per call with the snapshots left out.
Traces: S-007, D-003, DC-05, R-004
Status: active

## L-035 AI turns run in a worker thread under a table lock; the cap is checked per turn

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: take_ai_turn runs each AI turn with asyncio.to_thread under a per-table lock, and the 150-call cap is checked once at the start of a turn, so a retry on the turn that starts at 149 calls can end at 151. PLAN names neither the thread nor the lock.
Why: A Gemini call blocks for seconds, which would freeze Pause, Step, and every other stream, and the lock stops a replaced stream from playing the same turn twice.
Basis: ACTUAL
Evidence: app/main.py take_ai_turn and LLM_CALL_CAP; test_r010_cap_switches_to_fallback with the cap set to 10 ends at exactly 10 calls; PLAN S-007 Interfaces line 5 states the cap without a per-call check.
Traces: S-007, D-001, D-004, R-010
Status: active

## L-036 Cap the prompt history to the current hand

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Send the LLM only the current hand's public events instead of the whole match log.
Why: Prompts reach thousands of tokens by hand 5 because public_history only grows, so one match costs about $0.05 and a 150-call table about $0.17.
Basis: SPECULATIVE
Evidence: Live Hold'em run: 46 calls used 178,599 prompt tokens, about 3,900 per call; app/isolation.py build_view includes every event.
Traces: L-033, R-004, D-003
Status: accepted (user instruction "L-036 send only the hand's public events", 2026-12-09)

## L-037 Timeout on the Gemini call

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Pass a request timeout to the Gemini client so a hung call fails, retries once, and falls back instead of freezing the table.
Why: T1 sets no timeout, and a call that never returns leaves its seat's turn pending with the stream open and no error shown.
Basis: SPECULATIVE
Evidence: app/llm_client.py generate sets none; AGENTS.md tier T1 rule "Errors name the input and the cause"; the T2 rule "Set a timeout on every I/O call" does not apply at T1.
Traces: L-033, R-005, R-010
Status: accepted (user instruction "L-037 approve", 2026-12-09)

## L-038 SPEC 0.3 adds R-003 criteria #4 to #6

Date: 2026-12-09
Stage: build
Type: PLAN_CHANGE
What: SPEC went from 0.2 to 0.3 with three R-003 criteria for heads-up blinds, busted seats, and minimum raise size, and the DESIGN and PLAN headers now name 0.3.
Why: The user approved proposal L-017, which asked for these criteria so the built conventions could be tested.
Basis: ACTUAL
Evidence: SPEC.md change_log entry 0.3 and R-003 criteria #4 to #6; user instruction "L-017 approve" on 2026-12-09.
Traces: L-017, R-003, SPEC 0.3 change_log
Status: active

## L-039 Tests for R-003 criteria #4 to #6

Date: 2026-12-09
Stage: build
Type: CHANGE
What: Added test_r003_heads_up_and_busted_seats and test_r003_min_raise_follows_last_increase; the engine needed no change.
Why: The conventions were already built, and the new criteria make tests for them allowed.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -k r003 passes; mutations of heads-up blind order, busted-seat skipping, and the minimum raise each failed a test.
Traces: L-017, L-038, R-003
Status: active

## L-040 Gemini calls time out after 30 seconds

Date: 2026-12-09
Stage: build
Type: CHANGE
What: llm_client.generate passes a 30,000 ms request timeout, so a hung call raises, gets the driver's one retry, and then falls back with the cause in private_thought.
Why: The user approved proposal L-037; the 30-second value is my choice, since none was specified.
Basis: ACTUAL
Evidence: app/llm_client.py REQUEST_TIMEOUT_MS; a 1 ms timeout against the real API raised ConnectTimeout; user instruction "L-037 approve" on 2026-12-09.
Traces: L-037, R-005, R-010
Status: active

## L-041 S-008 Post-hand reflection and opponent reads

Date: 2026-12-09
Stage: build
Type: SLICE
What: After each hand settles, every AI seat with chips updates its private reads from that hand's public log and showdown reveals, using HeuristicAgent counts or an LlmAgent reflection call, and the next hand's DC-05 view carries them. Each action's audit event shows the reads its actor used, and the replay prints them.
Why: Completes R-007 #1 so reads carry forward privately into later hands.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -> 48 passed; headless Chrome replay of Hand 2 showed "Scarlett reads Shipwreck: last hand 1 raises, 1 calls, 0 folds. Showed High Card."; a live Gemini match carried reads into hand 2 (17 actions) and hand 3 (12 actions) with 0 reflection failures; five mutations each failed a test.
Traces: S-008, R-007, D-003, DC-04, DC-05
Status: active

## L-042 S-008 touches engine, isolation, and models and reflects after hands 1 to N-1

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: Reads live on the engine per reader name, with build_view and the audit event reading them, and agents are now built from the renamed profiles after the engine; PLAN's Touches line lists only agents and the driver. The last hand is not reflected on, because the stream has ended and no later hand uses the reads.
Why: The reads must reach DC-05 and the audit trail, HeuristicAgent needs its renamed seat name, and a reflection after the final hand would only cost calls.
Basis: ACTUAL
Evidence: app/engine.py reads and apply_action; app/isolation.py build_view; app/main.py create_table and reflect_on_finished_hands; PLAN S-008 Touches line; SPEC R-007 says "end of each hand".
Traces: S-008, R-007, D-004, DC-05, DC-06
Status: active

## L-043 Reflection replies use a list shape on the wire

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: The LLM call returns ReflectionReply {reads: [{opponent, read}]}, which LlmAgent converts to the DC-04 OpponentReadUpdate {updated_reads: map} the rest of the code uses.
Why: The live run showed the Gemini Developer API rejects a schema with an open map ("additionalProperties is only supported in Gemini Enterprise Agent Platform mode"), so every reflection failed until the shape changed.
Basis: ACTUAL
Evidence: Server log of the first live run (4 reflection warnings per hand); app/models.py ReflectionReply; test_r007_llm_reads_keep_two_sentences_about_other_seats; the second live run had no reflection failures.
Traces: S-008, DC-04, R-007
Status: active

## L-044 S-009 Easter-egg unlock and Custom Table Forge

Date: 2026-12-09
Stage: build
Type: SLICE
What: The phrase "knowing is half the battle" in the access or player name field unlocks a Forge tab that survives a reload, where Generate calls POST /forge and the user edits and saves a profile that then plays from the lobby seat pickers. POST /forge and POST /tables enforce roster custom, no hooks, and a 120-word persona, and /forge allows 5 requests per 10 minutes per client address.
Why: Completes R-009 #1 and #2 and R-012 #1, with the D-006 server boundary holding the limits.
Basis: ACTUAL
Evidence: .venv\Scripts\python -m pytest -k "r009 or r012" -> 3 passed; full suite -> 51 passed; six mutations (word cap, hooks kept, tables skip revalidation, limit off by one, last forwarded address, name ignored) each failed a test. Live uvicorn and headless Chrome: both fields unlocked, the unlock and a saved character survived a reload, a forged character played a Spectate match through Gemini, and with no key /forge gave 503 and Generate was disabled.
Traces: S-009, R-009, R-012, D-006, DC-02, DC-07
Status: active

## L-045 Forge asks the LLM for a DC-02 subset; models.py is touched

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: The forge call uses ForgedPersona (persona_prompt, speech_constraints, base_strategy, sample_table_talk) as its response schema and the server fills character_id, name, roster, hooks, and hook_config; PLAN says the DC-02 schema. S-009 also adds ForgeRequest and ForgedPersona to models.py, which its Touches line omits.
Why: DC-02's hook_config is an open map, which the Gemini Developer API rejects (L-043), and the contracts belong in models.py with the others.
Basis: ACTUAL
Evidence: PLAN S-009 Interfaces line 2 and Touches line; app/models.py ForgedPersona; a live /forge call on 2026-12-09 returned a validated profile with the 0..1 sliders.
Traces: S-009, D-006, DC-02, DC-07, L-043
Status: active

## L-046 Server caps on the other custom-profile text fields and the roster label

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Cap the length of a submitted custom profile's name, speech_constraints, sample_table_talk, archetype_label, and the forge archetype_override, and have POST /tables replace a profile labelled gi_joe with the server's own gi_joe.json entry by character_id.
Why: Only the persona word count and the forge name and description lengths are specified, so a tampered browser profile can still put unbounded text in every prompt, or skip the persona cap by labelling itself gi_joe; legality is unaffected because the driver enforces it.
Basis: SPECULATIVE
Evidence: SPEC R-012 statement ("cap generated persona prompts to concise limits") and DC-02 and DC-07 set no other limits; app/roster.py limit_custom_profile caps only persona_prompt; app/main.py create_table applies it only when roster is custom.
Traces: L-044, R-012, D-006
Status: accepted (user instruction "L-046 Fix the server cap", 2026-12-09)

## L-047 Remove a saved custom character

Date: 2026-12-09
Stage: build
Type: PROPOSAL
What: Add a way to delete a saved custom character from the Forge tab and from localStorage.
Why: A saved character stays in the seat pickers and in "gijoe.custom" until the browser's storage is cleared, and no R-ID or slice calls for removal.
Basis: SPECULATIVE
Evidence: static/app.js saveCharacter only appends to "gijoe.custom"; PLAN S-009 Builds names R-009 #1, R-009 #2, and R-012 #1 and no delete.
Traces: L-044, R-009
Status: accepted (user instruction "L-047 Add a way to delete a custom character", 2026-12-09)

## L-048 S-010 Friday Night at The Pit presentation

Date: 2026-12-09
Stage: build
Type: SLICE
What: The page is restyled as a 1980s command-room broadcast in static/pit.css: a pot and community-card board over four seat panels, each with stack, bet, hole cards, a cyan public-talk bubble, and a magenta dashed X-Ray panel for cards and private thought that the X-Ray toggle shows. The lobby, Forge, summary, controls, and log share the same dark phosphor theme.
Why: Completes R-013 #1 with public talk, private thought, cards, and pot and stack readouts visually separate.
Basis: ACTUAL
Evidence: Headless Chrome at 1440x900 with X-Ray on against a live Gemini Spectate match: 4 seats, POT 120, 3 community cards, 4 bubbles, 4 X-Ray panels, 62 text runs, 0 overlapping pairs, no sideways scroll; screenshot read by eye. A keyless Play match showed 6 face-down cards, Seat 1's 2 cards, no X-Ray panels, and a keyless Spectate match reached the summary with 5 replays and no script errors; pytest -> 51 passed.
Traces: S-010, R-013, R-008
Status: active

## L-049 S-010 changes the table rendering in app.js

Date: 2026-12-09
Stage: build
Type: DEVIATION
What: S-010 edits app.js so renderTable builds seat panels, the board, and card faces as DOM elements, and the old pre elements for the table and X-Ray are gone; PLAN's Touches line says static CSS and markup only. A seat's public bubble now shows its latest table talk in both modes, and X-Ray is a per-seat panel toggled by a CSS class.
Why: Separate seats, bubbles, and X-Ray panels cannot be styled out of one pre of text.
Basis: ACTUAL
Evidence: PLAN S-010 Touches and Interfaces lines; static/app.js renderTable, seatPanel, cardRow, and trackXray; the X-Ray data fields and the Play stream projection are unchanged (D-002).
Traces: S-010, R-013, R-008, D-002
Status: active

## L-050 Unlock banner shows the plain pass phrase

Date: 2026-12-09
Stage: build
Type: CHANGE
What: The unlock banner in static/index.html now reads "knowing is half the battle: the Custom Table Forge is unlocked", without the capital and the exclamation mark. The matcher in app.js is unchanged and still accepts case and punctuation variants.
Why: The user changed PLAN S-009 so the pass phrase is the plain lowercase phrase; SPEC R-009 still says case-insensitive and ignoring punctuation, so the matcher stays.
Basis: ACTUAL
Evidence: User instruction "pass phrase is knowing is half the battle without the exclamation and capitalization" on 2026-12-09; PLAN S-009 done check; static/index.html line 14.
Traces: S-009, R-009, L-044
Status: active

## L-051 The prompt history holds only the current hand

Date: 2026-12-09
Stage: build
Type: CHANGE
What: build_view now puts only the current hand's public events in public_history, so earlier hands reach an agent only through its opponent reads.
Why: The user accepted L-036; the history grew every hand and prompts reached thousands of tokens by hand 5. The saving has not been re-measured against a live match.
Basis: ACTUAL
Evidence: test_r007_reads_carry_forward_private asserts Hand 2's view holds only hand 2 events (pytest -> 52 passed); a mutation that sent the whole match failed it; user instruction "L-036 send only the hand's public events" on 2026-12-09.
Traces: L-036, R-004, R-007, D-003
Status: active

## L-052 Server limits on submitted profiles

Date: 2026-12-09
Stage: build
Type: CHANGE
What: POST /tables seats the server's own gi_joe.json entry for any profile labelled gi_joe (422 for an unknown character_id) and limits a custom profile: name 1 to 40 characters (422 otherwise), persona_prompt 120 words and 1000 characters, speech_constraints and sample_table_talk 250 characters, archetype_label 40. The forge archetype_override is limited to 40 characters.
Why: The user accepted L-046 so a tampered browser profile cannot put unbounded text in a prompt or dodge the persona cap; every limit except the 120 words and the 40-character name is my pick, since none was specified.
Basis: ACTUAL
Evidence: test_r012_server_limits_submitted_profiles (pytest -> 52 passed); nine mutations (history, built-in trusted, unknown id, persona characters, name, speech, sample, archetype, override) each failed a test; user instruction "L-046 Fix the server cap" on 2026-12-09.
Traces: L-046, R-012, D-006, DC-02, DC-07
Status: active

## L-053 Delete a saved custom character

Date: 2026-12-09
Stage: build
Type: CHANGE
What: The Forge tab lists saved characters, each with a Delete button that removes it from the lobby seat pickers and from localStorage "gijoe.custom".
Why: The user accepted L-047; a saved character otherwise stayed until browser storage was cleared.
Basis: ACTUAL
Evidence: Headless Chrome with two seeded characters: Delete took the pickers from 7 to 6 options and storage from 2 to 1, the change survived a reload, and the remaining character played a Spectate match; no pytest test, since no R-ID criterion covers it. User instruction "L-047 Add a way to delete a custom character" on 2026-12-09.
Traces: L-047, R-009
Status: active

## L-054 SPEC 0.4: R-009 example input is the plain pass phrase

Date: 2026-12-09
Stage: build
Type: PLAN_CHANGE
What: SPEC went from 0.3 to 0.4 with R-009 criterion #1 now entering "knowing is half the battle" instead of "Knowing is half the battle!", and the DESIGN and PLAN headers now name 0.4.
Why: The user changed the pass phrase to the plain lowercase phrase; the statement's case-insensitive, punctuation-ignoring rule is unchanged, so no code changed.
Basis: ACTUAL
Evidence: SPEC.md change_log entry 0.4 and R-009 criterion #1; user instruction "Change the SPEC to match the correct pass phrase" on 2026-12-09; L-050.
Traces: R-009, L-050, SPEC 0.4 change_log
Status: active

## L-055 SPEC 0.5: the unlock phrase is entered only as the player name

Date: 2026-12-09
Stage: build
Type: PLAN_CHANGE
What: SPEC went from 0.4 to 0.5 with R-009 and its criterion #1 naming only the player name input, not a lobby access field, and PLAN S-009's unlock line, DESIGN, and PLAN headers follow.
Why: The user asked to drop the access code field so the pass phrase is entered as the player's name.
Basis: ACTUAL
Evidence: SPEC.md change_log entry 0.5, R-009 statement and criterion #1; user instruction "Instead an access code phrase field, can we make it where the user enters their name?" on 2026-12-09.
Traces: R-009, S-009, SPEC 0.5 change_log
Status: active

## L-056 Access code field removed; the player name field unlocks the Forge

Date: 2026-12-09
Stage: build
Type: CHANGE
What: The lobby access code input is gone, and entering "knowing is half the battle" in the player name field is the only way to unlock the Custom Table Forge; the matcher is unchanged.
Why: The user asked for this, and SPEC 0.5 (L-055) records it.
Basis: ACTUAL
Evidence: static/index.html and static/app.js checkUnlock; headless Chrome: the name field unlocked, a near-miss and the default name did not, and the unlock survived a reload; user instruction on 2026-12-09.
Traces: L-055, L-044, R-009
Status: active


## L-057 Trim T-001: remove leftover throwaway spike script

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Removed leftover throwaway spike script spikes/sp001_gemini.py (T-001).
Why: Broke B7 and B1; SP-001 findings were already recorded in DESIGN.md and L-011, and production Gemini calls live in app/llm_client.py.
Basis: ACTUAL
Evidence: commit 5891a15; 41 lines removed; python -m pytest -> 52 passed in 3.35s.
Traces: T-001, L-011, SP-001
Status: active


## L-058 Trim T-002: remove stray un-dotted gitignore file

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Removed stray root-level file gitignore containing "*.env" (T-002).
Why: Broke B7 and B1; git ignores files without a leading dot and .gitignore already lists .env.
Basis: ACTUAL
Evidence: commit dfadcde; 1 line removed; python -m pytest -> 52 passed in 3.16s.
Traces: T-002, 5d90944
Status: active


## L-059 Trim T-003: remove unused position relative on bubble

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Removed unused position: relative; declaration from .bubble in static/pit.css (T-003).
Why: Broke B7; no descendant or pseudo-element uses absolute positioning or z-index.
Basis: ACTUAL
Evidence: commit b253b3f; 1 line removed; python -m pytest -> 52 passed in 3.17s.
Traces: T-003, L-048, R-013
Status: active


## L-060 Trim TT-001: drop test_r012_server_limits_submitted_profiles

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Dropped test_r012_server_limits_submitted_profiles and its unused CharacterProfile import from tests/test_table.py (TT-001).
Why: Broke T1 test-depth rule and B10 by testing Should item R-012, non-criterion failure modes, internal seat config, and Pydantic max_length.
Basis: ACTUAL
Evidence: commit adca50e; 26 lines removed; python -m pytest -> 51 passed in 3.32s.
Traces: TT-001, L-052, R-012
Status: active


## L-061 Trim TT-002: drop test_r012_adversarial_persona_stays_legal

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Dropped test_r012_adversarial_persona_stays_legal and its dead 999999 branch in fake_gemini from tests/test_table.py (TT-002).
Why: Broke T1 test-depth rule and B11 by testing Should item R-012 and duplicating illegal-action fallback coverage.
Basis: ACTUAL
Evidence: commit 290735f; 23 lines removed; python -m pytest -> 50 passed in 3.36s.
Traces: TT-002, L-044, R-012
Status: active


## L-062 Trim TT-003: drop test_r012_forge_rate_limit

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Dropped test_r012_forge_rate_limit from tests/test_table.py (TT-003).
Why: Broke T1 test-depth rule and B10 by testing Should item R-012 failure modes, internal forge_requests dict, and Pydantic max_length.
Basis: ACTUAL
Evidence: commit 7800333; 13 lines removed; python -m pytest -> 49 passed in 3.38s.
Traces: TT-003, L-044, R-012
Status: active


## L-063 Trim TC-001: deduplicate JSON POST fetch calls in app.js

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Extracted postJson(url, body) in static/app.js replacing four duplicate JSON POST fetch blocks (TC-001).
Why: Broke CL5 by repeating identical POST fetch logic across four functions.
Basis: ACTUAL
Evidence: commit a3fe25a; 8 net lines removed; node --check static/app.js clean and python -m pytest -> 49 passed in 3.09s.
Traces: TC-001, R-002, R-009
Status: active


## L-064 Trim TC-002: replace nested ternary in replayLine

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Replaced the nested ternary in static/app.js replayLine with a plain if block (TC-002).
Why: Broke CL6 by nesting a ternary inside a template literal inside a ternary.
Basis: ACTUAL
Evidence: commit 68ba22f; +4 net lines; node --check static/app.js clean and python -m pytest -> 49 passed in 2.94s.
Traces: TC-002, R-008, R-011
Status: active


## L-065 Trim TC-003: split double-await one-liner in loadRoster

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Split await (await fetch("gi_joe.json")).json() in static/app.js loadRoster into two statements (TC-003).
Why: Broke CL6 by chaining two asynchronous steps in a single expression.
Basis: ACTUAL
Evidence: commit 24300f7; +1 net line; node --check static/app.js clean and python -m pytest -> 49 passed in 3.00s.
Traces: TC-003, R-006
Status: active


## L-066 Trim TC-004: rewrite GI_JOE_ROSTER loader plainly

Date: 2026-12-09
Stage: trim
Type: CHANGE
What: Replaced the four-step nested one-liner loading GI_JOE_ROSTER in app/roster.py with a plain for loop (TC-004).
Why: Broke CL6 by nesting read_text, json.loads, map, and a dict comprehension in one expression.
Basis: ACTUAL
Evidence: commit 831de47; 0 net lines changed; python -m pytest -> 49 passed in 3.17s.
Traces: TC-004, R-006, R-012
Status: active


## L-067 Close-out: GI_Joe_Agentic_Poker (SPEC 0.5)

Date: 2026-12-09
Stage: close
Type: CLOSE
What: Closed out SPEC 0.5 at tier T1 with all 10 of 10 findings from docs/trim/TRIM-REPORT.md applied.
Why: All approved trims are committed and green, and README.md and docs/CLOSE-OUT.md are complete.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; README.md; python -m pytest -> 49 passed in 2.88s at HEAD 38f148b.
Traces: L-066, SPEC 0.5
Status: active
