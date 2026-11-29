# Design & Planning Log: Rap_Battle

Opened: 2026-11-29
SPEC version: 0.2 (bumped from 0.1 at Package gate)
Lock: tier T1; situation greenfield; style idiomatic_pragmatist

## SPEC Updates (D5)

- **Version bump:** `0.1` -> `0.2`
- **Added chosen technical constraints (`basis="chosen"`):**
  - Web stack: FastAPI + Server-Sent Events (SSE) + Vanilla HTML/CSS/JS (Web Audio API) (`D-001`, resolves "select the web frontend framework in Design").
  - Deployment target: Local `uvicorn` first; Google Cloud Run (Free Tier, containerized) for public deployment (`D-004`).
- **Resolved design-blocking open questions:**
  - 10 beat tracks & stage lighting (`R-009`, `R-010`, `DC-03`): Static `beats.json` manifest (`beat_01`–`beat_10`) + `record_scratch` asset (placeholder audio during build, drop-in user swap); 5 CSS lighting themes (`default`, `east_coast`, `west_coast`, `hype`, `lockdown`) and 3 strobe states (`off`, `slow`, `fast`) (`D-005`).
  - Judge numeric scoring scale (`R-012`, `DC-04`): `1–100` integer per MC (`D-005`).

## Design Decisions

### D-001 Web Stack & Client-Server Transport

- **Decision:** Single-process FastAPI backend serving Vanilla HTML/CSS/JS (Web Audio API) with Server-Sent Events (SSE) for live battle updates.
- **Rejected options:** FastAPI + WebSockets + React/Vite SPA; FastAPI + HTMX + Vanilla JS.
- **Why:** Satisfies no-Streamlit constraint with minimal components, direct Web Audio control for instant vocal stop (`R-005`) and 40% beat auto-ducking (`R-015`), and one-way SSE streaming (`R-004`, `R-009`–`R-011`) within 8–12h appetite.
- **Basis:** ACTUAL
- **Traces:** `R-001`, `R-004`, `R-005`, `R-007`–`R-011`, `R-015` | constraint: no Streamlit, 8–12h appetite
- **Status:** active

### D-002 Multi-Agent Orchestration & Mid-Verse Interrupt

- **Decision:** Direct Python `asyncio` state machine calling `google-genai` SDK (`gemini-3.1-flash-lite`) with parallel Heat Index evaluation alongside vocal/timed delivery and immediate SSE interrupt signaling at Heat Index >= 8.
- **Rejected options:** LangGraph, Google ADK.
- **Why:** Deterministic 3-round turn control (`R-002`), strict output/tool validation (`R-003`, `R-009`, `R-010`, `R-012`), exact SDK token/tool accounting (`R-011`), and clean `asyncio` cancellation for mid-verse Security stops (`R-004`–`R-006`) with zero extra framework dependencies.
- **Basis:** ACTUAL
- **Traces:** `R-002`–`R-006`, `R-009`–`R-014` | constraint: `gemini-3.1-flash-lite` via `google-genai`, strict rhyme/no filler, 8–12h appetite
- **Status:** active

### D-003 Live Voice Synthesis & Audio Delivery

- **Decision:** ElevenLabs REST TTS API (`MP3`) per utterance, base64-encoded in SSE utterance events, played via browser Web Audio API (`GainNode` 40% ducking, instant `stop()` on interrupt).
- **Rejected options:** ElevenLabs WebSocket streaming + MediaSource/AudioWorklet.
- **Why:** Exact credit counting by character length (`R-011`), simple try/catch text-only fallback on API/safety failure (`R-007`), zero-call Mock TTS mode (`R-008`), and deterministic interrupt/ducking (`R-005`, `R-015`).
- **Basis:** ACTUAL
- **Traces:** `R-005`, `R-007`, `R-008`, `R-011`, `R-015` | constraint: ElevenLabs Free Tier (10,000 credits/month, attribution required)
- **Status:** active

### D-004 Local-First Execution & Public Deployment Target

- **Decision:** Build and verify locally via `uvicorn` first; target Google Cloud Run (Free Tier, `Dockerfile`) for public deployment at a later time.
- **Rejected options:** Render Free Web Service, Railway, Fly.io.
- **Why:** Matches user's local-first priority while keeping a stateless, env-var-configured, SSE-capable path to a public URL.
- **Basis:** ACTUAL
- **Traces:** `R-001` | constraint: no database and no authentication, free-tier public web host
- **Status:** active

### D-005 Stage Control Catalog & Judge Scoring Contract

- **Decision:** Static `beats.json` manifest (`beat_01`–`beat_10`: `id`, `name`, `style`, `file`) + `record_scratch` asset (placeholder audio during build, drop-in swap later); 5 CSS lighting themes (`default`, `east_coast`, `west_coast`, `hype`, `lockdown`) and 3 strobe states (`off`, `slow`, `fast`); Judge scores on `1–100` integer scale per MC.
- **Rejected options:** Hardcoded beat filenames now; Judge `1–10` or `1–30` scale.
- **Why:** Unblocks end-to-end build and strict boundary validation (`R-009`, `R-010`, `DC-03`) without waiting for edited audio, and finalizes `DC-04` (`R-012`).
- **Basis:** ACTUAL
- **Traces:** `R-005`, `R-009`, `R-010`, `R-012` | constraint: `DC-03`, `DC-04`
- **Status:** active

## Spikes

### SP-001 Verify `gemini-3.1-flash-lite` tool calling, structured output, and token usage metadata

- **Blocks:** `D-002` / `R-003`, `R-009`, `R-010`, `R-011`
- **Timebox:** 0.5 session
- **Exit:** Runnable Python script confirming valid model ID, single-call vs two-step tools + structured JSON support, and exact token usage attribute names.
- **Result:** pending

## Assumptions

- **Stage lighting presets (P4):** 5 CSS themes + 3 strobe states selected by agent (user delegated).
- **Placeholder audio files:** Placeholder audio backs `beat_01`–`beat_10` and `record_scratch` until user swaps in edited files.
- **ElevenLabs voice IDs:** 5 speaking roles mapped via env vars with premade free-tier defaults.
- **ElevenLabs attribution:** Displayed in app footer per Free Tier constraint.

## Planning Decisions

- **Slice order & structure:** 7 vertical slices (`S-001`–`S-007`), no size `L` slices.
  - `S-001` (S): Spike `SP-001` first to verify `gemini-3.1-flash-lite` tools + structured output + token fields before writing orchestrator code.
  - `S-002` (M): Walking skeleton in Mock TTS mode (`R-001`–`R-003`, `R-008`) to prove end-to-end FastAPI + SSE + Vanilla JS + Gemini 3-round flow with zero ElevenLabs credit burn.
  - `S-003` (M): Parallel Heat Index + Security mid-verse interrupt + record-scratch SFX + DQ verdict (`R-004`–`R-006`).
  - `S-004` (S): Safe-completion Judge verdict (`1–100`) + Moderator intro & coin toss (`R-012`–`R-014`).
  - `S-005` (M): Dynamic beats (`beats.json` 10-track catalog), stage lighting themes/strobe, boundary rejections, and live Session Telemetry panel (`R-009`–`R-011`).
  - `S-006` (M): Live ElevenLabs REST TTS, error/safety fallback, TTS credit tracking, attribution footer, and 40% beat-to-vocal auto-ducking (`R-007`, `R-008`, `R-011`, `R-015`).
  - `S-007` (S): Containerization (`Dockerfile`) and Cloud Run deploy checklist (deferred until local build is verified per `D-004`).
- **Appetite check:** Total = 5.5 sessions (3 S + 4 M; ~8.25–11h at 1.5–2h/session), within the 8–12h target (24h max). No requirements deferred.
- **Audio placeholder strategy:** `S-003` and `S-005` use generated placeholder WAV/MP3 files for `record_scratch` and `beat_01`–`beat_10` so all slices are locally runnable before the user's edited audio is swapped in.
