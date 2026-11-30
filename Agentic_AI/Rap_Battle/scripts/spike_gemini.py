"""SP-001 spike: verify gemini-3.1-flash-lite model ID, tools + JSON schema, and token metadata."""

import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel


class VerseOutput(BaseModel):
    bars: list[str]


def change_beat(beat_id: str) -> str:
    """Switch the active background beat to beat_id."""
    return f"beat:{beat_id}"


def change_lighting(theme: str, strobe: str) -> str:
    """Update the stage lighting theme and strobe state."""
    return f"lighting:{theme}:{strobe}"


def resolve_model_id(client: genai.Client) -> str:
    candidates = ["gemini-3.1-flash-lite", "gemini-3.1-flash-lite-preview"]
    for model_id in candidates:
        try:
            client.models.generate_content(model=model_id, contents="Say ok.")
            return model_id
        except errors.APIError as exc:
            print(f"Model probe {model_id!r} failed: {exc}")

    available = [
        m.name for m in client.models.list() if "flash" in (m.name or "").lower()
    ]
    print(f"Available flash models: {available}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in environment or .env.", file=sys.stderr)
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    model_id = resolve_model_id(client)
    print(f"Valid model ID: {model_id}")

    prompt = (
        "You are an East Coast MC. First call change_beat with beat_id='beat_02' "
        "and change_lighting with theme='east_coast', strobe='slow'. "
        "Then return an 8-bar verse about pizza."
    )

    try:
        response = client.models.generate_content(
            model=model_id,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[change_beat, change_lighting],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True
                ),
                response_mime_type="application/json",
                response_schema=VerseOutput,
            ),
        )
        single_call_ok = True
        print("Single-call tools + response_schema: SUPPORTED")
        print(f"Function calls: {response.function_calls}")
        print(f"Text: {response.text}")
    except errors.APIError as exc:
        single_call_ok = False
        print(f"Single-call tools + response_schema: UNSUPPORTED ({exc})")
        response = client.models.generate_content(
            model=model_id,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[change_beat, change_lighting],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True
                ),
            ),
        )
        print(f"Two-step (tools call) function_calls: {response.function_calls}")

    usage = response.usage_metadata
    prompt_tokens = int(usage.prompt_token_count or 0)
    candidates_tokens = int(usage.candidates_token_count or 0)
    print(
        f"Token metadata: prompt_token_count={prompt_tokens}, "
        f"candidates_token_count={candidates_tokens}"
    )
    if not single_call_ok:
        schema_resp = client.models.generate_content(
            model=model_id,
            contents="Return an 8-bar rap verse about pizza.",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=VerseOutput,
            ),
        )
        print(f"Two-step (schema call) text: {schema_resp.text}")


if __name__ == "__main__":
    main()
