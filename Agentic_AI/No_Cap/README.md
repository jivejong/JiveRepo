# No Cap Slang Check

A focused Streamlit classifier demo. Enter a slang term and the app asks the configured LLM for a structured cultural-relevance assessment, then renders the result as a custom themed card. Check here before you try the word on a teenager.

What it shows: using a model as a classifier with a fixed set of answers, and not trusting its output until the code has checked it.

## Design and architecture

### Output contract

The cultural-linguist prompt asks for JSON with a verdict, 0-100 score, summary, origin, example, and optional warning. The verdict taxonomy is deliberately small:

| Verdict | Score | Interpretation |
| --- | --- | --- |
| `bussin` | 70-100 | Current and safe to use |
| `mid` | 35-69 | Fading or context-dependent |
| `unc` | 0-34 | Dead or likely to sound out of touch |

### Handling model output

- A missing or out-of-range score is pulled into the verdict's range, so the score bar agrees with the verdict.
- An unknown verdict falls back to `mid`.
- The term and the model's text are HTML-escaped before display.
- Provider errors and malformed JSON are reported in the UI.

The app calls Gemini `gemini-3.1-flash-lite` or Groq `openai/gpt-oss-120b` through their REST APIs.

## Quick start

From this folder:

```powershell
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
# Add your API key and strong access codes to the copy.
streamlit run nocap.py
```

## Requirements

- A Gemini API key, or a Groq API key when `gemini = false`.

## Configuration

Set these in `.streamlit/secrets.toml`. Never commit that file.

```toml
secured = true # false bypasses the password gate and session usage limit
gemini = true  # false selects GPT-OSS 120B through Groq
```

Both default to `true` when omitted. Use TOML booleans, not quoted strings.

When `secured = true`, the app asks for an access code before it loads the working interface or calls the provider. `owner` has unlimited calls; other codes use `limits.max_llm_calls_per_session` (default: 20). The quota applies to each requested assessment and resets with a new Streamlit session. End session clears access and session data. When `secured = false`, the password gate, usage counter, quota, and End session control are disabled.

This is lightweight portfolio-demo protection, not a full authentication or billing-control system. Use provider-side limits for a deployment that can receive public traffic.

## Usage

1. Type a slang term, or pick one of the example terms.
2. Press **CHECK THE VIBE**.
3. Press **RESET** to try another.

## Layout

```text
nocap.py                Streamlit UI, REST request, parsing, and rendering
security.py             access gate and session quota helpers
.streamlit/             local secrets and the tracked safe template
SPEC.md                 requirements
ENGINEERING_LOG.md      decisions and changes
```

## Skills and technologies demonstrated

- LLM-as-classifier rather than open-ended chat
- Prompt-constrained structured output and defensive JSON handling
- Validating and escaping model output before display
- A small, explicit taxonomy and result contract
- Session-aware controls around paid model inference

## Attribution

Released under the MIT License; see [license](license).
