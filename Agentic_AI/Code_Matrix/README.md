# Code_Matrix

A browser arcade game for practising code review. Snippets of 3 to 5 lines fall toward a Production Baseline, and you sort each one into REJECT/BUG or LGTM/PROD before it lands. **Polyglot Master Mode** climbs five language tiers, taking 9 correct cards (3 Slow, 3 Medium, 3 Fast) to clear each one. **Single Language Mode** stays in one language and speeds up every 5 correct cards until it reaches Overdrive. There are 34 languages across the tiers. Approving a defective snippet, rejecting a valid one or letting a card reach the baseline is a strike, and three strikes end the run. Each run ends with accuracy, reviews per minute, token spend, a table explaining every strike and a 1200×675 badge you can share.

## Prerequisites

- Python 3.11 or later
- A modern browser
- Optional: a Gemini API key, for freshly generated snippets. Without one the game uses the offline bank of 10 snippets per language in `fallback_snippets.json`.

## Setup

From the repository root:

```
cd Agentic_AI/Code_Matrix
pip install -r requirements.txt
```

To use live generation, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it. That file is gitignored.

## Usage

```
streamlit run app.py
```

1. Choose a mode and a language, then press **Start Run**.
2. Sort each falling card:

| Action | Keyboard | Mouse or touch |
| --- | --- | --- |
| REJECT/BUG | Left arrow or A | Drag left, or swipe left more than 40 px |
| LGTM/PROD | Right arrow or D | Drag right, or swipe right more than 40 px |
| Drop faster | Hold Down arrow or S | none |

If the keys do nothing, click the playfield once to give it focus.

3. In Polyglot Master Mode, pick a language for each new tier. Strikes carry over from tier to tier.
4. On the results screen, press **Share Badge**. A touch device that supports file sharing opens its share sheet; otherwise the PNG downloads and the post text is copied to the clipboard.

A banner above the playfield shows whether snippets are live or from the offline bank, with the token count and an estimated cost. The estimate uses fixed per-token rates set in `llm_client.py`.

## Configuration

All settings are optional. Set them in `.streamlit/secrets.toml` or as environment variables of the same name; the secrets file wins.

| Name | Default | Effect |
| --- | --- | --- |
| `GEMINI_API_KEY` | unset | Enables live generation with `gemini-3.1-flash-lite`. |
| `ACCESS_CODE` | unset | Shows an access gate. Entering the code unlocks live generation; **Play Offline Demo** skips it and uses the offline bank. |
| `MAX_BATCHES_PER_SESSION` | `10` | Live batches of 10 snippets allowed per browser session; after that the offline bank is used. `0` disables live generation. A value that is not a whole number stops the app with an error. |

If a generated batch fails validation it is requested once more, then replaced from the offline bank. Such failed requests use tokens but do not count toward the batch limit.
