# WWE to Hallmark Pitch Generator

A single-page Streamlit demo that turns live WWE Superstar kayfabe biographies into Hallmark Channel movie pitches and 16:9 movie posters. A user enters one or more wrestler names, selects Hallmark trope settings in the sidebar, and triggers a Gemini tool-calling loop that looks up the wrestler on WWE.com, scrapes their bio and portrait, writes a three-act rom-com pitch, and generates a matching poster alongside per-hop telemetry.

## Flow

```text
enter wrestler(s) + tropes -> Gemini agent loop (up to 6 hops)
                                 |-> search_wwe_roster -> cached /superstar/talent lookup
                                 |-> fetch_wwe_profile -> WWE.com bio + og:image scrape
                                 `-> final pitch -> parse title & tagline
                                                       `-> poster generation (16:9, 1K)
                                                             `-> poster, portrait, bio, story, telemetry
```

The agent decides which roster queries and profile fetches to execute before writing the pitch, allowing single-wrestler stories or multi-wrestler mashups from the same prompt box. Once the script completes, the app extracts the generated title, tagline, and fetched cast names to ground the poster prompt so the artwork matches the story. If a profile fails to load or lacks body text, the prompt instructs the model to report the gap rather than invent biographical details.

## Components

| Component                                                                | Responsibility                                                                                                                                                                 |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Roster Index (`load_wwe_roster`, `search_wwe_roster`)                    | Fetches and caches WWE.com's `/superstar/talent` JSON index for 1 hour and resolves queries via substring and `difflib` fuzzy matching.                                        |
| Profile Scraper (`fetch_wwe_profile`)                                    | Validates the `wwe.com` host, extracts the portrait from `og:image`, and pulls kayfabe bio paragraphs with `BeautifulSoup` and meta fallbacks.                                 |
| Agent Loop (`run_agent_with_telemetry`)                                  | Runs an explicit multi-hop function-calling loop against `gemini-3.1-flash-lite` while preserving model content and thought signatures.                                        |
| Poster Generator (`parse_metadata_from_script`, `generate_movie_poster`) | Extracts the movie title and tagline from the pitch and calls `gemini-nano-banana-2.1` via `generate_content` with `response_modalities=["IMAGE"]` to render a 16:9 1K poster. |
| Telemetry and Cost Estimator                                             | Aggregates input, cached, output, and thinking tokens across every hop, tracks image generation counts, splits LLM, image, and tool latency, and estimates USD cost.           |
| Streamlit UI                                                             | Renders Hallmark trope controls, live `st.status` tool logs, a two-column poster/photo and story layout, per-hop metrics, and up-to-date sidebar session totals.               |

Text generation and tool calling run on `gemini-3.1-flash-lite` with `thinking_level="MEDIUM"` for reliable multi-step tool use. Poster generation uses native Gemini image output on `gemini-nano-banana-2.1` (swappable to `gemini-3.1-flash-lite-image`), skipping interim `thought` image parts so only the final rendered poster is returned. Streamlit session state carries fetched profile media to the UI side-channel and tracks cumulative runs, tokens, posters, and cost, rendered at the end of the script so sidebar metrics update on the same run.

## Setup

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Create `.streamlit\secrets.toml` locally (and keep it in `.gitignore`) with:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

The application reads `GEMINI_API_KEY` from `st.secrets` first and falls back to the `GEMINI_API_KEY` environment variable. For Streamlit Community Cloud, add the key under App Settings -> Secrets.

## Telemetry and cost

Automatic function calling is intentionally disabled (`AutomaticFunctionCallingConfig(disable=True)`) so the loop can inspect `usage_metadata` on every hop instead of only the final turn. Each run records LLM latency, image pipeline latency, and WWE.com HTTP/scraping latency separately and displays a per-hop breakdown table under the generated pitch.

Cost estimates use `gemini-3.1-flash-lite` list rates (`$0.25` / 1M uncached input tokens, `$0.025` / 1M cached input tokens, and `$1.50` / 1M output + thinking tokens) plus image generation (`$0.067` per 1K poster on `gemini-nano-banana-2.1`, or `$0.034` on `gemini-3.1-flash-lite-image`). Because Gemini reports `thoughts_token_count` separately from `candidates_token_count`, both are added when calculating billable output.

## Project layout

```text
app.py                  UI, WWE.com tools, manual Gemini tool loop, poster pipeline, and telemetry
requirements.txt        Streamlit, google-genai, requests, beautifulsoup4, and pillow
.streamlit/secrets.toml local API key (gitignored)
```

## Concepts demonstrated

- Explicit multi-hop tool calling with thought-signature preservation
- Multimodal chaining from structured LLM output to grounded image generation
- Per-hop token accounting across input, cached, output, thinking tokens, and image outputs
- Latency attribution across LLM inference, image generation, and external HTTP tools
- Cached directory lookup with fuzzy matching and domain-validated scraping
- Side-channel media handoff and hot-reload-safe session state in Streamlit
