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
