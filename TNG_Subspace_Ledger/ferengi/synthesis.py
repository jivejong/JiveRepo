"""Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream Problem."""

import asyncio
import http.client
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import get_args

from models import ContractState, Problem, SynthesizedEscalation, TokenUsage

MODEL = "gemini-3.1-flash-lite"
DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com"
MAX_OUTPUT_TOKENS = 512
TIMEOUT_SECONDS = 30

ESCALATION_PROPERTIES = {
    "latinum_net": {"type": "number"},
    "contract_state": {"type": "string", "enum": list(get_args(ContractState))},
    "cargo_manifest": {
        "type": "object",
        "properties": {"commodity": {"type": "string", "maxLength": 40}, "quantity": {"type": "integer"}},
        "required": ["commodity", "quantity"],
    },
    "summary": {"type": "string", "maxLength": 160},
}
CREATE_PROPERTIES = {"sector": {"type": "string", "maxLength": 40}, **ESCALATION_PROPERTIES}
CREATE_PROMPT = "Invent one Ferengi trade log entry.\nBe brief; latinum_net has at most 2 decimals."
ESCALATE_PROMPT = (
    "Escalate this Ferengi trade log: raise the stakes with a new latinum_net (at most 2 decimals), "
    "contract_state and summary. Be brief.\n"
)


@dataclass
class Synthesis:
    log: SynthesizedEscalation
    usage: TokenUsage
    call_ms: float
    validation_ms: float


def elapsed_ms(since: float) -> float:
    return round((time.perf_counter() - since) * 1000, 3)


def escalation_prompt(record: dict) -> str:
    return ESCALATE_PROMPT + json.dumps({field: record[field] for field in CREATE_PROPERTIES})


def post_to_gemini(prompt: str, properties: dict) -> bytes:
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": MAX_OUTPUT_TOKENS,
            "thinkingConfig": {"thinkingLevel": "minimal"},
            "responseMimeType": "application/json",
            "responseJsonSchema": {"type": "object", "properties": properties, "required": list(properties)},
        },
    }
    base_url = os.environ.get("GEMINI_API_BASE_URL") or DEFAULT_BASE_URL
    request = urllib.request.Request(
        f"{base_url}/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        status = 503 if error.code in (429, 503) else 502
        raise Problem(status, f"Gemini {MODEL} returned HTTP {error.code}") from error
    except OSError as error:
        raise Problem(503, f"Gemini {MODEL} is unreachable: {error}") from error
    except http.client.HTTPException as error:
        raise Problem(502, f"Gemini {MODEL} sent a broken HTTP reply: {error!r}") from error


def parse_reply(reply: bytes, shape: type[SynthesizedEscalation]) -> tuple[SynthesizedEscalation, TokenUsage]:
    try:
        envelope = json.loads(reply)
        candidate = envelope["candidates"][0]
        if candidate["finishReason"] != "STOP":
            raise Problem(502, f"Gemini {MODEL} did not finish: {candidate['finishReason']}")
        log = shape.model_validate_json(candidate["content"]["parts"][0]["text"])
        usage = TokenUsage.model_validate(envelope["usageMetadata"])
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise Problem(502, f"Gemini {MODEL} returned an invalid payload: {error}") from error
    return log, usage


async def synthesize(prompt: str, properties: dict, shape: type[SynthesizedEscalation]) -> Synthesis:
    called_at = time.perf_counter()
    reply = await asyncio.to_thread(post_to_gemini, prompt, properties)
    call_ms = elapsed_ms(called_at)
    received_at = time.perf_counter()
    log, usage = parse_reply(reply, shape)
    return Synthesis(log, usage, call_ms, elapsed_ms(received_at))
