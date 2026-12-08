from dataclasses import dataclass
import hmac
from typing import Annotated

from google import genai
from google.genai import types
from pydantic import BaseModel, BeforeValidator, Field, WithJsonSchema, model_validator

from catalog import load_fallback_batch

DEFAULT_MODEL = "gemini-3.1-flash-lite"
DEFAULT_MAX_BATCHES_PER_SESSION = 10
INPUT_COST_PER_MILLION_USD = 0.075
OUTPUT_COST_PER_MILLION_USD = 0.30
ALLOWED_DEFECT_CATEGORIES = frozenset({"runtime", "security", "syntax", "logic"})
MAX_ATTEMPTS = 2

# The model is asked for a list of lines because a response schema can limit a list's length but
# not a string's line count. The fallback bank already stores joined strings.
SnippetCode = Annotated[
    str,
    BeforeValidator(lambda code: "\n".join(code) if isinstance(code, list) else code),
    WithJsonSchema({"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 5}),
]


class SnippetItem(BaseModel):
    language: str = Field(min_length=1)
    code: SnippetCode = Field(min_length=1)
    is_valid: bool
    bug_line: int
    defect_category: str = Field(min_length=1)
    explanation: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_fairness(self) -> "SnippetItem":
        lines = self.code.splitlines()
        if not (3 <= len(lines) <= 5) or any(not line.strip() for line in lines):
            raise ValueError("snippet code must contain 3 to 5 non-empty lines")
        if self.is_valid:
            if self.bug_line != 0:
                raise ValueError("valid snippet must have bug_line == 0")
            return self
        if not (1 <= self.bug_line <= len(lines)):
            raise ValueError("defective snippet bug_line must reference 1..line_count")
        if self.defect_category.strip().lower() not in ALLOWED_DEFECT_CATEGORIES:
            raise ValueError(
                f"defect_category {self.defect_category!r}: must be one of {sorted(ALLOWED_DEFECT_CATEGORIES)}"
            )
        return self


class SnippetBatch(BaseModel):
    snippets: list[SnippetItem]
    presenter_roast: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_batch_balance(self) -> "SnippetBatch":
        if len(self.snippets) != 10:
            raise ValueError(f"expected 10 snippets, got {len(self.snippets)}")
        valid_count = sum(1 for item in self.snippets if item.is_valid)
        if not (4 <= valid_count <= 6):
            raise ValueError(f"expected 4..6 valid snippets for balance, got {valid_count}")
        return self


@dataclass(frozen=True)
class BatchTelemetry:
    llm_tokens: int
    estimated_cost_usd: float
    batches_generated: int
    fallback_mode: bool
    fallback_reason: str | None = None


def estimate_cost_usd(input_tokens: int, output_tokens: int) -> float:
    in_cost = (input_tokens / 1_000_000) * INPUT_COST_PER_MILLION_USD
    out_cost = (output_tokens / 1_000_000) * OUTPUT_COST_PER_MILLION_USD
    return round(in_cost + out_cost, 6)


def is_access_granted(configured_code: str | None, provided_code: str | None) -> bool:
    if not configured_code or not configured_code.strip():
        return True
    if not provided_code or not provided_code.strip():
        return False
    return hmac.compare_digest(configured_code.strip(), provided_code.strip())


def resolve_live_api_key(
    api_key: str | None,
    *,
    configured_code: str | None,
    provided_code: str | None,
    demo_only: bool,
    batches_generated: int,
    max_batches: int = DEFAULT_MAX_BATCHES_PER_SESSION,
) -> tuple[str | None, str | None]:
    if demo_only:
        return (None, "demo_mode")
    if not is_access_granted(configured_code, provided_code):
        return (None, "access_gate_locked")
    if batches_generated >= max_batches:
        return (None, "batch_cap_reached")
    if not api_key:
        return (None, "no_api_key")
    return (api_key, None)


def build_batch_prompt(language: str, tier: int, presenter_name: str | None) -> str:
    presenter_note = (
        f"Include a one-sentence snarky roast in the voice of presenter {presenter_name}."
        if presenter_name
        else "Include a one-sentence snarky code-review roast."
    )
    return (
        f"Generate exactly 10 self-contained {language} code snippets for Tier {tier} code-review triage. "
        "Each snippet must have 3 to 5 non-empty lines with standard indentation, sent as one string per line. "
        "Make 5 snippets valid (is_valid=true, bug_line=0, defect_category='none') and 5 snippets defective "
        "(is_valid=false, bug_line=1..line_count) with one unambiguous runtime, security, syntax, or logic defect. "
        "Never use style, formatting, comment, or missing-import nitpicks. "
        "Provide a concise one-sentence explanation for each snippet. "
        f"{presenter_note}"
    )


def _extract_usage(response: object) -> tuple[int, int, int]:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return (0, 0, 0)
    in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
    out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)
    total_tok = int(getattr(usage, "total_token_count", 0) or (in_tok + out_tok))
    return (in_tok, out_tok, total_tok)


def _parse_response(response: object) -> SnippetBatch:
    raw_text = getattr(response, "text", None)
    if isinstance(raw_text, str) and raw_text.strip():
        return SnippetBatch.model_validate_json(raw_text)
    raise ValueError("empty response from Gemini structured output")


def _fallback_result(
    tier: int,
    language: str,
    cycle_offset: int,
    reason: str,
    input_tokens: int = 0,
    output_tokens: int = 0,
    total_tokens: int = 0,
) -> tuple[SnippetBatch, BatchTelemetry]:
    raw = load_fallback_batch(tier, language, cycle_offset=cycle_offset)
    batch = SnippetBatch.model_validate(raw)
    telemetry = BatchTelemetry(
        llm_tokens=total_tokens,
        estimated_cost_usd=estimate_cost_usd(input_tokens, output_tokens),
        batches_generated=0,
        fallback_mode=True,
        fallback_reason=reason,
    )
    return (batch, telemetry)


def generate_batch(
    language: str,
    tier: int,
    presenter_name: str | None,
    api_key: str | None,
    *,
    cycle_offset: int = 0,
) -> tuple[SnippetBatch, BatchTelemetry]:
    if not api_key:
        return _fallback_result(tier, language, cycle_offset, "no_api_key")

    client = genai.Client(api_key=api_key)
    prompt = build_batch_prompt(language, tier, presenter_name)
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=SnippetBatch,
    )
    total_in = total_out = total_all = 0
    last_error = "unknown_error"

    for _ in range(MAX_ATTEMPTS):
        try:
            response = client.models.generate_content(model=DEFAULT_MODEL, contents=prompt, config=config)
            in_tok, out_tok, all_tok = _extract_usage(response)
            total_in += in_tok
            total_out += out_tok
            total_all += all_tok
            batch = _parse_response(response)
            telemetry = BatchTelemetry(
                llm_tokens=total_all,
                estimated_cost_usd=estimate_cost_usd(total_in, total_out),
                batches_generated=1,
                fallback_mode=False,
            )
            return (batch, telemetry)
        except Exception as exc:
            last_error = type(exc).__name__

    return _fallback_result(
        tier, language, cycle_offset, last_error, total_in, total_out, total_all
    )
