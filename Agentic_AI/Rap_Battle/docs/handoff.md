# PROJECT HANDOFF: EAST COAST VS. WEST COAST CYPHER

## Role

You are a Staff-Level AI/Full-Stack Engineer. You are tasked with building a multi-agent portfolio application using Next.js (Frontend), FastAPI (Backend), LangGraph (Agent Orchestration), and ElevenLabs (Voice Synthesis).

## Context

We are building a turn-based rap battle application. Users select a subject, and AI agents representing East Coast and West Coast hip-hop legends generate verses using `gemini-3.1-flash-lite`, dynamically control the stage beat and lighting via tool calling, and deliver their bars via live ElevenLabs voice synthesis. The core of this application is a non-deterministic state machine with a real-time content moderation "Heat Index" that runs in parallel with live audio and can cut an MC's mic mid-verse if they cross the line.

## Constraints & Rules

1. **Strict Scope:** Do not add features outside the provided architecture and task list. No database setup, no auth. Real-time audio is strictly scoped to ElevenLabs HTTP streaming for agent vocals, static pre-generated MP3 beats/SFX, and client-side Web Audio API mixing.
2. **LLM Model:** Exclusively use `gemini-3.1-flash-lite` via the new `google-genai` SDK.
3. **No Hallucinated Rapping:** Agent prompts must strictly enforce rhyme schemes and reject standard AI assistant language (e.g., never use "delve", "testament").
4. **Token & Credit Observability:** You must implement OpenTelemetry to track prompt/completion tokens for every LLM call, arguments/latency for every tool call, and character counts/TTFA for every ElevenLabs TTS call.
5. **Un-Gated Audio, Free Tier Protection & Fallback:** Do not block MC TTS on `heat_check`. Use `eleven_flash_v2_5` to maximize the ElevenLabs Free Tier (10,000 credits/month, 4 concurrent requests), include a `MOCK_TTS=true` dev flag for testing, include ElevenLabs attribution in the UI, and wrap all TTS calls in `try/except` so an upstream safety filter rejection never crashes the LangGraph loop.
6. **Strict Tool Schemas:** `select_beat` and `set_stage_lighting` must enforce strict `Literal` enums matching the static beat filenames and Framer Motion lighting themes.

## Reference Materials

1. Read `architecture.md` for the LangGraph state machine flow, tool definitions, audio interrupt pipeline, and tech stack.
2. Read `tasks.md` for the exact step-by-step implementation plan.

## First Instruction

To begin, please acknowledge you have read the architecture and task list. Then, execute **Task 1.1** and **Task 1.2** by setting up the Python environment, installing dependencies, and writing the OpenTelemetry boilerplate in a file named `backend/core/telemetry.py`.
