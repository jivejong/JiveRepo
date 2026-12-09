import os
from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

MODEL = "gemini-3.1-flash-lite"
API_KEY_VARIABLE = "GEMINI_API_KEY"
REQUEST_TIMEOUT_MS = 30_000  # a hung call fails, then the driver retries once and falls back
# Paid tier, Standard, USD per 1M tokens; output includes thinking (SP-001, page read 2026-12-09).
INPUT_USD_PER_MILLION_TOKENS = 0.25
OUTPUT_USD_PER_MILLION_TOKENS = 1.50

T = TypeVar("T", bound=BaseModel)


def api_key_configured() -> bool:
    return bool(os.environ.get(API_KEY_VARIABLE))


def generate(system: str, content: str, schema: type[T]) -> tuple[T, int, int]:
    """One structured call: the parsed reply, prompt tokens, and completion tokens (SP-001)."""
    client = genai.Client(
        api_key=os.environ[API_KEY_VARIABLE], http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS)
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=content,
        config=types.GenerateContentConfig(
            system_instruction=system, response_mime_type="application/json", response_schema=schema
        ),
    )
    usage = response.usage_metadata
    return response.parsed, usage.prompt_token_count, usage.candidates_token_count
