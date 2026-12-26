# WWE to Hallmark Pitch Generator

A single-page Streamlit demo that turns WWE Superstars' in-character biographies from WWE.com into Hallmark Channel movie pitches and 16:9 movie posters. Finally, a wrestler learns the true meaning of a small-town bakery.

What it shows: a hand-written tool-calling loop, chained into image generation, with tokens, latency, and estimated cost measured at every hop.

## Design and architecture

### Flow

```text
enter wrestler(s) + tropes -> Gemini agent loop (up to 6 hops)
                                 |-> search_wwe_roster -> cached /superstar/talent lookup
                                 |-> fetch_wwe_profile -> WWE.com bio + og:image scrape
                                 `-> final pitch -> parse title & tagline
                                                       `-> poster generation (16:9, 1K)
                                                             `-> poster, portrait, bio, story, telemetry
```

The agent decides which roster searches and profile fetches to run, so one prompt box handles a single wrestler or a mashup. The title, tagline, and cast names then ground the poster prompt so the artwork matches the story. If a profile fails to load or has no text, the prompt tells the model to report the gap rather than invent details.

### Components

| Component | Responsibility |
| --- | --- |
| Roster index | Fetches WWE.com's talent index, caches it for an hour, and matches names by substring and fuzzy search. |
| Profile scraper | Accepts only `wwe.com` addresses and pulls the portrait and biography with BeautifulSoup. |
| Agent loop | Runs the function-calling hops on `gemini-3.1-flash-lite` with `thinking_level="MEDIUM"`, preserving thought signatures. |
| Poster generator | Renders a 16:9 1K poster with `gemini-nano-banana-2.1`, skipping interim "thought" images. |
| Telemetry | Adds up tokens, posters, latency, and estimated cost across hops and the session. |

Automatic function calling is off (`AutomaticFunctionCallingConfig(disable=True)`) so the loop can read `usage_metadata` on every hop instead of only the last one.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
New-Item -ItemType Directory -Force .streamlit
# Create .streamlit\secrets.toml containing GEMINI_API_KEY = "your-key"
streamlit run app.py
```

## Requirements

- A Gemini API key.
- Network access to WWE.com.

## Configuration

`GEMINI_API_KEY` is read from Streamlit secrets first, then the environment. There is no tracked example file; never commit your secrets file. On Streamlit Community Cloud, add the key under **App Settings -> Secrets**.

There is no access gate or quota, so anyone who can reach the app can spend the key.

To use the other image model, change `IMAGE_MODEL_NAME` in `app.py` to `gemini-3.1-flash-lite-image`.

## Usage

1. In the sidebar, choose the season, small-town crisis, and tone.
2. Enter a WWE Superstar, or two for a mashup.
3. Press **Generate Hallmark Pitch**.

Each run records model, image, and WWE.com latency separately, with a per-hop table under the pitch.

### Cost estimates

| Item | Rate used |
| --- | --- |
| Uncached input | $0.25 per 1M tokens |
| Cached input | $0.025 per 1M tokens |
| Output and thinking | $1.50 per 1M tokens |
| Poster | $0.067 per 1K image |

The poster rate is fixed at the `gemini-nano-banana-2.1` price. If you switch to the lite image model, listed at about $0.034, the estimate reads high.

## Layout

```text
app.py              UI, WWE.com tools, tool loop, poster pipeline, and telemetry
requirements.txt    Streamlit, google-genai, requests, and beautifulsoup4
SPEC.md             requirements
ENGINEERING_LOG.md  decisions, limitations, and roadmap
```

Pillow, used for the poster, arrives with Streamlit rather than being listed.

## Skills and technologies demonstrated

- Explicit multi-hop tool calling with thought-signature preservation
- Chaining text output into grounded image generation
- Per-hop token accounting, thinking tokens and images included
- Latency attribution across model calls, image generation, and external HTTP
- Cached directory lookup with fuzzy matching and domain-checked scraping

## Notes

- A rerun clears the pitch and poster; results are not saved.
- A change to WWE.com's pages or anti-bot protection can leave biographies empty or fail the fetch.
- If the model uses all 6 hops on tools, the pitch comes out empty without a warning.
- Unexpected formatting in the pitch makes the poster fall back to a default title and tagline.

## Attribution

Released under the MIT License; see [license](license).
