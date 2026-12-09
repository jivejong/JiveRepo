# Engineering Log — CringeMaxxing

This log documents the key architectural decisions, prompt-engineering trade-offs, and hybrid audio design choices made while building **CringeMaxxing**.

---

## 1. Orchestration: Bounded State Machine vs. Autonomous Loop

**Decision:** Implemented a deterministic, 4-stage pipeline (Initial Takes → 1–2 Debate Rounds → Optional Multi-Speaker Audio → Structured Synthesis) rather than an open-ended autonomous agent loop.

**Rationale:**

- **Predictable Latency & Cost:** An open-ended loop with a "stop when consensus is reached" condition can spiral into 8+ turns, inflating API costs and hurting UX. Bounding the debate to 1–2 rounds caps every run at 5–7 text calls plus 1 optional TTS call.
- **Comedic Pacing:** The joke lands best when the agents clash briefly and are forced into an unnatural compromise. Longer debates tend to become repetitive as models exhaust their persona vocabulary.

---

## 2. Prompt Engineering: Deliberate Persona Friction & Clean TTS Output

**Problem:** Early multi-agent prototypes with two generic "Gen-Z" personas tend to converge immediately—Agent B agrees with Agent A, killing the debate. Additionally, models sometimes inject speaker prefixes (`Kyle:`) or stage directions (`*rolls eyes*`) that get read aloud verbatim by TTS.

**Solution:**

- Split the personas into two antagonistic internet subcultures:
  - **Kyle (Brainrot Maximalist):** Biased toward chaotic TikTok/Twitch meme slang (_cooked, aura, skibidi, fanum tax_).
  - **Chloe (Aesthetic Snob):** Biased toward Stan-Twitter/pop-culture irony (_it's giving, ate, delulu, coded_) and explicitly instructed to roast Kyle's "iPad-kid energy."
- Added explicit system instructions forbidding stage directions and speaker labels so generated text passes cleanly into the TTS layer.

---

## 3. Model Selection (Text & Audio Split)

| Pipeline Role                      | Model ID                | Rationale                                                                                                                                                  |
| :--------------------------------- | :---------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Debate & Structured Synthesis**  | `gemini-3.1-flash-lite` | Low TTFT across sequential multi-turn calls; keeps per-run token costs low for a public portfolio demo.                                                    |
| **Writers' Room Audio (Optional)** | `gemini-3.8-flash-tts`  | Expressive acting and comedic timing for multi-speaker banter. Can be swapped to `gemini-3.8-flash-lite-tts` for lower latency and lower audio token cost. |

---

## 4. UX, Streaming & Structured Outputs

- **Streaming Turns (`st.write_stream`):** Rather than blocking the UI behind a spinner for the full text pipeline, each agent turn streams token-by-token into its own `st.chat_message` container. Users read Kyle's take while Chloe's is queued, cutting perceived wait time.
- **Structured Outputs (`response_schema`):** The final synthesis step passes a Pydantic `DadScript` schema directly to `GenerateContentConfig`. This avoids fragile regex parsing and enforces typed `final_phrase`, `cringe_score`, `delivery_notes`, and `glossary` fields.

---

## 5. Hybrid Audio Architecture: Gemini 3.8 Multi-Speaker TTS + Web Speech API

**Decision:** Used a hybrid audio strategy—**Gemini 3.8 Flash TTS** for the Kyle vs. Chloe writers' room argument, paired with the browser's native **Web Speech API** (`window.speechSynthesis`) for the final "Hear Dad Say It" button.

**Why Hybrid:**

- **Comedic Contrast:** Studio-quality, expressive Gemini voices for the Gen-Z consultants contrasted against a stiff, slightly robotic OS voice for the dad reinforces the premise of the app.
- **Cost Control:** The final "Hear Dad Say It" button can be replayed repeatedly at zero API cost without triggering Streamlit reruns.

**Gemini 3.8 Multi-Speaker TTS Implementation Details:**

- **Single-Call Batching:** Instead of making 4–6 sequential TTS calls (one per chat bubble), each text turn is recorded into a structured `dialogue_turns` list (`speaker`, `style`, `text`). After the debate finishes, the full list is sent in **one** `generate_content` call with `response_modalities=["AUDIO"]` and `MultiSpeakerVoiceConfig` mapping `Kyle → Fenrir` and `Chloe → Kore`.
- **Structured Style Metadata:** Because Gemini 3.8 TTS reads text verbatim, speaker identity and acting cues (e.g., `"chaotic, excitable, fast-talking"` vs. `"exasperated, mocking, deadpan"`) are passed via `types.SpeechMetadata` on each `types.Part` rather than inline text prompts.
- **Native WAV Output:** Using `google-genai>=2.33.0`, non-streaming Gemini 3.8 TTS returns a ready-to-play WAV payload in `inline_data.data`, removing the need for manual PCM-to-WAV header wrapping.
- **Opt-In & Fault Tolerance:** Audio generation adds a few seconds of latency and consumes audio output tokens (25 tokens/sec of speech). It is gated behind a sidebar toggle (`Enable Writers' Room Audio`) and wrapped in a `try/except` block so a TTS timeout or quota error degrades to a warning instead of blocking Stage 3 (Final Dad Script).

**Client-Side Web Speech API Trade-offs:**

- **Pros:** Zero incremental API cost, instant replay, no server rerun on Play/Stop.
- **Cons:** Voice quality and availability vary by OS and browser. Handled via a fallback priority list (`Daniel`, `Alex`, `Fred`, `David`, `Mark`, `Google US English`), Chrome's async `onvoiceschanged` listener, and tuned `rate` (`0.90`) / `pitch` (`0.85`).
- **Security:** The LLM output is serialized with `json.dumps()` before injection into the `<script>` tag to prevent broken JS syntax or script injection from quotes/special characters.

---

## 6. Observability

The **"Under the Hood"** telemetry expander captures wall-clock latency (`time.perf_counter()`), model ID, and `usage_metadata` (prompt and candidate tokens) for every step—including the multi-speaker TTS call. Because `generate_content_stream` attaches final usage metadata on trailing chunks, the streaming helper tracks the latest non-null `usage_metadata` before appending to the telemetry table.

---

## 7. Known Limitations & Planned Iterations

- **Public Hosting Abuse Protection:** Before sharing a hosted link widely with a pre-configured `GEMINI_API_KEY`, add per-session rate limiting via `st.session_state` (e.g., max 5 runs per session) and consider defaulting `enable_debate_audio` to `False` on public deployments to conserve audio token quota.
- **Parallelizing Stage 1:** Kyle's and Chloe's initial takes are independent. Running them concurrently via `asyncio` (or a thread pool) would shave ~0.5–1.5s off total pipeline latency, though it requires buffering the second stream until the first finishes rendering in Streamlit.
- **Dad Archetypes:** Adding a sidebar selector (e.g., _Grilling Dad_, _Tech Bro Dad_, _Youth Pastor Dad_) to inject flavor into both the debate and the final delivery notes.
