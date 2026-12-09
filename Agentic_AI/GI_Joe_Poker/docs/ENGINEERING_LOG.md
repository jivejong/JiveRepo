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
Status: open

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
Status: open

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
Status: open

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
Status: open
