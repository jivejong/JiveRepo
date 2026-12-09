# DESIGN: GI_Joe_Agentic_Poker (SPEC version: 0.5)

## Shape

- Browser: one static vanilla page with Lobby, Forge, Table, and Summary views; localStorage holds the unlock flag and custom profiles; EventSource consumes the table stream.
- api: FastAPI routes (D-007), an in-memory table store with a 30-minute TTL swept on access, and the SSE driver (D-001).
- engine: TableEngine plus PokerVariant (Hold'em, Draw), betting, blinds, side pots, and the treys evaluator (D-005). Pure; no I/O.
- isolation: the context slicer (state + seat -> DC-05) and the stream projection by mode (D-002); the only exits for hidden data.
- agents: the Agent protocol, LlmAgent, and HeuristicAgent (D-004); MockAgent lives in tests only.
- llm_client.py: the sole google-genai importer; counts DC-08 telemetry.
- roster: gi_joe.json plus forge compilation (D-006).
- Flow: POST /tables -> client opens the stream -> driver advances the engine -> events projected per mode -> SSE -> client; human decisions arrive on POST /action.

## Decisions

### D-001 Game loop runs inside the SSE request

Decision: A table advances only inside its open stream request: it awaits the human's action or the pause/step gate there, and resumes from Last-Event-ID on reconnect.
Options: A background asyncio task per table plus pub/sub (more components; keeps spending LLM calls after the tab closes) | client-driven POST /step per turn (duplicates pacing in JS and makes SSE pointless)
Why: One driver with no task lifecycle, and no LLM spend without a viewer, while honoring the SSE constraint.
Basis: ACTUAL
Traces: R-002, R-008 | constraint: FastAPI + SSE | assumption: single uvicorn process
Revisit when: A table must progress with no client connected.
Status: active

### D-002 Stream projection by mode; the human gets their own DC-05 view

Decision: The engine records every event as an OmniscientAuditEvent in the table's audit log. Spectate streams full audit events and X-Ray is client-side show/hide; Play streams only PublicTableEvent plus Seat 1's own DC-05 view during a hand, and serves a hand's audit events only after that hand completes, via GET /hands/{n}.
Options: Send everything and hide it in the client (fails R-008 #2) | separate public and private streams (two channels to keep in sync)
Why: One projection function at the boundary enforces R-008, and the human uses the same isolated view as the agents, so there is one isolation path.
Basis: ACTUAL
Traces: R-004, R-008, R-011, DC-05, DC-06
Revisit when: Never without a requirements change.
Status: active

### D-003 Prompt = rules preamble + persona block + DC-05 view, nothing else

Decision: Each LLM call sends a fixed rules preamble, then the persona text in a delimited block marked as flavor only, then the serialized DC-05 view, with output constrained to the DC-04 schema. Reflection calls receive only that hand's public log plus showdown reveals and the agent's current reads.
Options: Build prompts directly from engine state (leak risk on every call) | persona first (lets adversarial custom text reframe the rules)
Why: Leak tests assert on one serialized input, and the engine enforces legality regardless of persona text.
Basis: ACTUAL
Traces: R-004, R-007, R-012, DC-04, DC-05
Revisit when: A leak test fails.
Status: active

### D-004 One Agent protocol; legality and fallback live in the driver

Decision: Agent exposes decide_bet, decide_draw, and reflect, implemented by LlmAgent and HeuristicAgent. The driver validates every reply against the engine's legal list or the discard rule; an invalid reply, schema error, or API error is a failed attempt, one retry is allowed, then check-else-fold or stand pat. A table switches to HeuristicAgent when no API key is set or llm_calls reaches 150, and HeuristicAgent scales by each profile's base_strategy sliders.
Options: A fallback flag inside LlmAgent (mixes two behaviors) | validation inside each agent (duplicated; a test agent could bypass it)
Why: R-005's fallback and R-012's sandboxing hold for every agent type because one place enforces them.
Basis: ACTUAL
Traces: R-005, R-010, R-012, DC-03, DC-04, DC-08
Revisit when: A third agent type is needed.
Status: active

### D-005 treys for hand evaluation

Decision: Use treys (pure Python); the variant passes 5 cards for Draw and 2 + 5 for Hold'em, and the pot logic compares ranks for ties and splits.
Options: phevaluator (C extension, speed not needed) | hand-rolled (no dependency, but wheel and kicker edge cases are unvetted)
Why: Satisfies the constraint's lightweight Python evaluator with no compile step.
Basis: ACTUAL
Traces: R-001, R-003 | constraint: PokerVariant / TableEngine
Revisit when: treys fails to install on Python 3.11+ or fails the S-001 known-hand test.
Status: active

### D-006 Forge compiles server-side, revalidates on table create, unlocks client-side

Decision: POST /forge calls the LLM with the DC-02 schema, then forces roster "custom" and hooks [], and enforces the 120-word persona cap and 0..1 sliders; POST /tables revalidates every submitted custom profile the same way. Forge requests are limited to 5 per 10 minutes per client IP in memory, return 503 "Forge requires LLM" with no API key (the UI disables Generate), and the easter-egg phrase is checked client-side and stored in localStorage.
Options: Trust browser-stored profiles (tampering bypasses R-012) | server-side unlock state (needs a session store; non_goals exclude it)
Why: localStorage is user-editable, so the server boundary is the only place R-012 can hold.
Basis: ACTUAL
Traces: R-009, R-010, R-012, DC-02, DC-07 | user 2026-12-08 (rate limit, no-key behavior)
Revisit when: The forge needs gating beyond the easter egg.
Status: active

### D-007 HTTP surface

Decision: POST /tables (DC-01) -> table_id; GET /tables/{id}/stream (SSE); POST /tables/{id}/action {action_id | discard_indices}, Seat 1's turn only; POST /tables/{id}/control {pause | resume | step}; GET /tables/{id}/hands/{n}, completed hands only; POST /forge (DC-07); static files at /. A new stream on a table replaces the old one.
Options: WebSocket (violates the SSE constraint) | one generic command endpoint (weaker per-route validation)
Why: The minimum set that covers both modes, replay, and forge.
Basis: ACTUAL
Traces: R-002, R-008, R-009, R-011
Revisit when: A route is added.
Status: active

### D-009 One seeded RNG per table

Decision: Each table owns one random.Random that drives the shuffle, the Polly tell (an inline check for the "polly_bluff_tell" hook at hook_config probability 0.35), and heuristic bluffs; tests pass a seed.
Options: The global random module (stress tests not reproducible) | a generic hook registry (one hook does not need one)
Why: Makes the 500-hand conservation tests and the R-006 tell-rate test deterministic.
Basis: ACTUAL
Traces: R-003, R-006, R-010 | constraint: pytest MockAgent suite
Revisit when: A second hook exists.
Status: active

## Spikes

### SP-001 Does gemini-3.1-flash-lite return a valid DC-04 object via google-genai structured output, with token usage?

Blocks: R-005, R-010, R-011 / D-003, D-004
Timebox: half a session
Exit: One script call returns a BettingDecision that validates with Pydantic and prints usage_metadata prompt and completion counts; record the working model ID, the parse path, the usage field names, and the input/output price per 1M tokens with the date checked. If the model ID is unavailable, stop: changing it is a constraint change for the requirements stage.
Result: Working model ID `gemini-3.1-flash-lite` (2026-12-09, google-genai 3.8.0, Python 3.14). Passing the Pydantic BettingDecision as `response_schema` with `response_mime_type="application/json"` parses natively: `response.parsed` is a BettingDecision, and `BettingDecision.model_validate_json(response.text)` also validates. Usage is `response.usage_metadata.prompt_token_count` (60 in the spike) and `.candidates_token_count` (104); `thoughts_token_count` was None and `total_token_count` was 164. Paid tier, Standard: $0.25 per 1M input tokens (text) and $1.50 per 1M output tokens (thinking included), per https://aistudio.google.com/docs/pricing (redirected from ai.google.dev/gemini-api/docs/pricing), checked 2026-12-09; the first fetch returned a model summary, and the Standard tab was re-read verbatim on 2026-12-09 for S-007: $0.25 input (text), $1.50 output including thinking, no context-length tiers.

## Assumptions

- Session is one table: the 150-call cap, telemetry, and TTL are per table (user, 2026-12-08).
- The app runs as a single uvicorn process with one worker; the in-memory table store depends on it (deploy deferred to SPEC later, user 2026-12-08).
- A table advances only while its stream is connected (D-001); closing the tab pauses Auto-Play.
- Expired tables are swept on table create or access; no background sweeper.
- An API error or schema failure counts as an invalid attempt under R-005.
- Forge limit is 5 requests per 10 minutes per client IP, the first X-Forwarded-For entry else the peer address (user, 2026-12-08).
- Forge with no API key returns 503 and the UI disables Generate (user, 2026-12-08).
- Raise cap: the opening bet, and the big blind pre-flop, are not raises; any later action that increases the current bet, including a raising all-in, counts (user, 2026-12-08).
- Play Mode AI turns use the same 1.5s delay as Auto-Play, with no Pause/Step controls (user, 2026-12-08).
- Heads-up: the button posts the small blind and acts first pre-flop; busted seats are skipped for button and blinds (standard convention).
- Split-pot odd chip goes to the first winner left of the button (standard convention).

## Open questions

- none

## Rejected (do not revisit without new evidence)

- Streamlit hosting: cannot serve FastAPI, SSE, or custom static files under the SPEC constraints (user, 2026-12-08).
- D-008 Cloud Run deploy: deferred to SPEC later by the user, 2026-12-08; the ID is not reused.
- Background task per table: see D-001.
- WebSockets, Redis, multiple instances: SSE constraint and non_goals.
- phevaluator and a hand-rolled evaluator: see D-005.
