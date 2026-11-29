# PLAN: Rap_Battle (SPEC version: 0.2)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Run SP-001 Gemini SDK spike | SP-001, R-003, R-009, R-010, R-011 | Verified `google-genai` call pattern and token usage fields for `gemini-3.1-flash-lite` | `python scripts/spike_gemini.py`: exits 0 and prints valid model ID, single-call vs two-step tools+JSON result, and integer `prompt_token_count`/`candidates_token_count` | S | none |
| S-002 | Walking skeleton: input validation + 3-round Mock TTS battle | R-001, R-002, R-003, R-008 | Local FastAPI app + Vanilla UI runs 6 alternating 8-bar verses in Mock TTS mode | `pytest tests/test_s002.py`: passes (rejects `""`, `"   "`, 101-char subject; locks Mock TTS toggle during battle); start local server, submit `"East vs West pizza"` with Mock TTS on -> 6 alternating 8-bar verses stream on timed pacing with 0 TTS calls | M | S-001 |
| S-003 | Parallel Heat Index + Security mid-verse interrupt + DQ verdict | R-004, R-005, R-006 | Heat Index (1–10) displays per verse; Heat >= 8 halts MC mid-verse with record-scratch SFX and Judges DQ win | `pytest tests/test_s003.py`: passes (validates 1–10 range and error on invalid heat, verifies interrupt at 8–10 and none at 1–7, verifies opponent wins by DQ with 0 remaining rounds); run local battle with forced heat >= 8 -> mid-verse stop, scratch SFX plays, Security + DQ verdict shown | M | S-002 |
| S-004 | Safe-completion Judge verdict + Moderator intro & coin toss | R-012, R-013, R-014 | Moderator introduces subject and tosses coin before Round 1; Judges score 1–100 and declare winner after 3 safe rounds | `pytest tests/test_s004.py`: passes (Moderator intro names subject, coin toss sets round-1 starter and defaults to East Coast if omitted, Judge verdict displays winner + 1–100 scores + rationale and shows error on missing required field); run safe local battle -> Moderator opens, 6 verses complete, verdict renders | S | S-003 |
| S-005 | Dynamic beats, stage lighting, and Session Telemetry panel | R-009, R-010, R-011 | Agent-controlled 10-track beat switching, CSS lighting/strobe updates, boundary rejection errors, and live telemetry | `pytest tests/test_s005.py`: passes (valid beat/lighting updates state; unknown beat/lighting returns error and preserves current state; telemetry accumulates LLM tokens and tool calls with TTS credits = 0 in Mock mode); run local battle -> beat name, lighting/strobe, and telemetry counters update live | M | S-003 |
| S-006 | Live ElevenLabs TTS + error fallback + 40% beat auto-ducking | R-007, R-008, R-011, R-015 | Live voice audio plays when Mock TTS is off, ducks beat to 40%, counts TTS credits, and falls back cleanly on error | `pytest tests/test_s006.py`: passes (ElevenLabs mock/unit tests verify base64 MP3 delivery, non-zero TTS credit accounting, and text-only + visible error on API/safety failure; Mock TTS keeps TTS credits = 0); run local battle with Mock TTS off -> voice plays, beat ducks to 40% during speech and restores after, attribution visible | M | S-005 |
| S-007 | Containerization & Cloud Run deploy readiness | R-001 | App runs inside local Docker container configured for stateless Cloud Run SSE deployment | `docker build -t rap-battle .` and `docker run -p 8080:8080 --env-file .env rap-battle`: `GET http://localhost:8080/` returns 200 and a Mock TTS battle runs to completion | S | S-004, S-006 |

Notes:
- Appetite check: 3 S (1.5) + 4 M (4.0) = **5.5 sessions** (~8.25–11h at 1.5–2h/session), within the 8–12h target (24h max). Local MVP without `S-007` is 5.0 sessions.
- Placeholder audio files back `record_scratch` (`S-003`) and `beat_01`–`beat_10` (`S-005`) until the user drops in edited tracks and updates `beats.json`.

## S-001 Run SP-001 Gemini SDK spike

Builds: Standalone verification script testing `gemini-3.1-flash-lite` via `google-genai` for model availability, simultaneous tool calling + structured JSON output (`response_schema`), and token usage metadata attributes, then updates `SP-001` result in `DESIGN.md` and logs a `SPIKE` entry.
Touches: Agent & Validation Layer (spike script only).
Interfaces: `google-genai` client call contract for `D-002` (`R-003`, `R-009`, `R-010`, `R-011`).
Not in this slice: FastAPI server or UI (`S-002`), ElevenLabs integration (`S-006`).

## S-002 Walking skeleton: input validation + 3-round Mock TTS battle

Builds: Start screen with subject input (`1–100` trimmed chars, visible validation error on invalid input per `R-001`) and pre-battle Mock TTS toggle locked once a battle starts (`R-008`); FastAPI session endpoint + SSE stream running up to 3 alternating East Coast / West Coast rounds (`R-002`) of 8-bar subject-relevant verses with strict rhyme/no-filler prompt & post-validation (`R-003`) delivered on timed text pacing (`R-008`).
Touches: Browser Client, HTTP / SSE API, Battle Orchestrator, Agent & Validation Layer.
Interfaces: `POST /api/battle/start` accepting `DC-01` (`{subject, mock_tts}`) -> `{session_id}` (`D-001`, `R-001`, `R-008`); `GET /api/battle/{session_id}/events` SSE events `battle_started`, `verse_bar`, `verse_complete`, `battle_complete`, `error` carrying `DC-02` fields (`D-001`, `D-002`, `R-002`, `R-003`).
Not in this slice: Heat Index / Security (`S-003`), Judges / Moderator (`S-004`), beats / lighting / telemetry (`S-005`), live TTS (`S-006`).

## S-003 Parallel Heat Index + Security mid-verse interrupt + DQ verdict

Builds: Concurrent Heat Index Evaluator (`1–10` integer displayed in UI, validation error on non-integer/out-of-range per `R-004`) running in parallel with verse delivery; at Heat Index `8–10`, immediate mid-verse cancellation of active delivery, Web Audio `record_scratch` SFX playback, Security intervention display (`R-005`), and immediate termination of remaining rounds with Judges awarding disqualification win to the opposing MC (`R-006`).
Touches: Browser Client, Battle Orchestrator, Agent & Validation Layer, Static Audio Assets (`record_scratch` placeholder).
Interfaces: SSE events `heat_update` (`{round, mc, heat_index}` per `DC-02`, `R-004`), `security_interrupt` (`{round, mc, heat_index, message, sfx}` per `D-002`, `R-005`), and `verdict` (`DC-04` with `outcome: "disqualification"` per `R-006`).
Not in this slice: Safe 3-round Judge scoring (`S-004`), Moderator (`S-004`), dynamic beats/lighting (`S-005`), live TTS (`S-006`).

## S-004 Safe-completion Judge verdict + Moderator intro & coin toss

Builds: Moderator pre-round-1 opening introduction naming the submitted subject (`R-013`) and coin toss choosing East Coast or West Coast first (defaulting to East Coast if omitted per `R-014`); Judges full-transcript evaluation after 3 safe rounds producing `winner`, `1–100` numeric scores per MC, and `rationale`, displaying an error message if any required field is missing (`R-012`).
Touches: Browser Client, Battle Orchestrator, Agent & Validation Layer.
Interfaces: SSE events `moderator_intro` (`{text, first_mc}` per `R-013`, `R-014`) and `verdict` (`DC-04` with `outcome: "decision"`, `scores: {east_coast: 1..100, west_coast: 1..100}`, `rationale` per `D-005`, `R-012`).
Not in this slice: Dynamic beats/lighting/telemetry (`S-005`), live TTS (`S-006`), timestamped text animations (`later`).

## S-005 Dynamic beats, stage lighting, and Session Telemetry panel

Builds: Static `beats.json` manifest (10 slots `beat_01`–`beat_10`) with placeholder audio files and Web Audio looping player switched on MC tool call with active track name displayed (`R-009`); 5 CSS stage lighting themes (`default`, `east_coast`, `west_coast`, `hype`, `lockdown`) and 3 strobe states (`off`, `slow`, `fast`) updated on MC or Security request (`R-010`); strict boundary rejection showing an error message while preserving current beat/lighting (`R-009`, `R-010`, `DC-03`); live in-app Session Telemetry panel displaying cumulative LLM tokens, tool calls, and TTS credits (`R-011`, `DC-05`).
Touches: Browser Client, Battle Orchestrator, Agent & Validation Layer, TTS & Telemetry Service, Static Audio Assets (`beats.json` + placeholder tracks).
Interfaces: Static manifest `/assets/audio/beats.json` (`D-005`, `DC-03`); SSE events `stage_beat` (`{beat_id, name, file}` per `R-009`), `stage_lighting` (`{theme, strobe}` per `R-010`), `stage_error` (`{control, message}` per `DC-03`), and `telemetry_update` (`DC-05`: `{llm_tokens, tool_calls, tts_credits}` per `R-011`).
Not in this slice: Live ElevenLabs TTS (`S-006`), 40% beat auto-ducking (`S-006`), manual user beat/lighting overrides (`non_goals`).

## S-006 Live ElevenLabs TTS + error fallback + 40% beat auto-ducking

Builds: ElevenLabs REST TTS (`MP3` -> base64) for all speaking roles when `mock_tts=false` with configurable role voice IDs, Web Audio playback alongside text, visible error + text-only fallback on API or safety-filter failure (`R-007`), zero TTS calls when `mock_tts=true` (`R-008`), character-based TTS credit tracking in telemetry (`R-011`), footer ElevenLabs attribution (`D-003`), and Web Audio `GainNode` auto-ducking of background beat to 40% during vocal playback with restoration afterward (`R-015`).
Touches: Browser Client, Battle Orchestrator, TTS & Telemetry Service.
Interfaces: Utterance SSE events extended with optional `audio_b64` and `mime_type: "audio/mpeg"` (`D-003`, `R-007`); `tts_error` SSE event (`{speaker, message}` per `R-007`); `telemetry_update` carrying `tts_credits` (`DC-05`, `R-011`); Web Audio `GainNode` ducking contract (`0.4 * baseline` per `D-003`, `R-015`).
Not in this slice: ElevenLabs WebSocket streaming (`Rejected`), Docker/Cloud Run packaging (`S-007`), timestamped text animations (`later`).

## S-007 Containerization & Cloud Run deploy readiness

Builds: Production `Dockerfile` running `uvicorn` bound to `$PORT`, SSE-safe response headers (`Cache-Control: no-cache`, `X-Accel-Buffering: no`), `.dockerignore`, and a short Cloud Run deploy command checklist using server-side env vars (`GEMINI_API_KEY`, `ELEVENLABS_API_KEY`) with no DB or auth.
Touches: HTTP / SSE API, deployment container config.
Interfaces: Container HTTP entrypoint `0.0.0.0:$PORT` serving `GET /`, `POST /api/battle/start`, and `GET /api/battle/{session_id}/events` (`D-001`, `D-004`, `R-001`).
Not in this slice: Automated CI/CD or live cloud deployment execution (deferred per `D-004`), user auth/DB (`non_goals`).

## Gate report (2026-11-29)

1. pass: All 15 active R-IDs (`R-001`–`R-015`) appear in at least one slice (`S-001`–`S-007`).
2. pass: Every slice traces to active R-IDs (with `S-001` also tracing to `SP-001`).
3. pass: All 5 design decisions (`D-001`–`D-005`) have `Basis: ACTUAL` and explicit requirement/constraint traces.
4. pass: All design-blocking open questions are resolved (`D-005`, P4 assumption) or converted to `SP-001`.
5. pass: All 10 `SPEC.md` v0.2 constraints appear verbatim in `AGENTS.md`.
6. pass: No slice is size `L` (3 `S`, 4 `M`; 5.5 sessions total within 8–12h target).
7. na: Situation is `greenfield`.
8. pass: `docs/ENGINEERING_LOG.md` emitted with `log_standard@2` header and `L-001`–`L-005` (`D-001`–`D-005`).
9. pass: Every slice has a detail block and every `Interfaces` line cites a `D-ID`, `R-ID`, or `DC-ID`.

Summary: Designed and planned `Rap_Battle` (`SPEC.md` v0.2, T1 greenfield, `idiomatic_pragmatist`) as a single-process FastAPI + SSE + Vanilla HTML/CSS/JS (Web Audio API) app with a direct Python `asyncio` + `google-genai` orchestrator, ElevenLabs REST TTS with 40% beat auto-ducking, static `beats.json` / CSS lighting / `1–100` Judge contracts, and local-first execution with Google Cloud Run deferred to `S-007`. One spike (`SP-001` in `S-001`) verifies Gemini tool-calling, structured output, and token metadata before building 6 vertical implementation slices (`S-002`–`S-007`, 5.5 sessions total). No active requirements were deferred; `F-13` (timestamped text sync) remains in `SPEC.md` `later`.
