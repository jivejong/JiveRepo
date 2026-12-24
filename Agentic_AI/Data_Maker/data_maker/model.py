import copy
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from google import genai
from google.genai import errors, types

MODEL_CODE = "gemini-3.1-flash-lite"
VALUE_FORMAT = (
    "Write every value as a string: integers as digits, decimals as plain "
    "numbers without thousands separators, booleans as true or false, "
    "dates as YYYY-MM-DD, and datetimes as YYYY-MM-DDTHH:MM:SS."
)
CHECKS = {
    "a": "a (ranges): each value is within the range or distribution the domain "
    "description states for its field. Where it states none, use your own "
    "knowledge of the domain.",
    "b": "b (consistency): the values within the row agree with one another.",
    "c": "c (vocabulary): the wording of the values suits the domain.",
}
VERDICT_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "row": {"type": "INTEGER"},
        "failed_checks": {
            "type": "ARRAY",
            "items": {"type": "STRING", "enum": ["a", "b", "c"]},
        },
    },
    "required": ["row", "failed_checks"],
}
SUGGESTED_FIELD_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "name": {"type": "STRING"},
        "type": {
            "type": "STRING",
            "enum": [
                "string",
                "integer",
                "decimal",
                "boolean",
                "date",
                "datetime",
                "primary_key",
            ],
        },
    },
    "required": ["name", "type"],
}


class QuotaRefused(Exception):
    pass


class ModelFailure(Exception):
    """Any model-service failure but a quota refusal; the message names the cause."""


@dataclass(frozen=True)
class Field:
    name: str
    type: str


@dataclass(frozen=True)
class Usage:
    """The token counts of one reply, as the model service reports them."""

    input_tokens: int
    output_tokens: int
    thinking_tokens: int
    total_tokens: int


class ModelService(Protocol):
    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]: ...

    def judge(
        self, description: str, fields: list[Field], rows: list[dict]
    ) -> list[list[str] | None]: ...

    def repair(
        self,
        description: str,
        fields: list[Field],
        row: dict,
        failed_checks: list[str],
    ) -> dict: ...

    def suggest_schema(self, description: str) -> str: ...

    def metered(self, on_usage: Callable[[Usage], None]) -> "ModelService":
        """Returns a service that calls on_usage with each reply's token counts."""
        ...


def prompt_header(task: str, fields: list[Field]) -> str:
    field_lines = "\n".join(f"- {field.name} ({field.type})" for field in fields)
    return (
        f"Today's date is {date.today()}. "
        "An age counts only the birthdays reached by that date.\n"
        f"{task}\n"
        f"Fields:\n{field_lines}\n"
    )


def read_objects(text: str) -> list[dict]:
    """Reads a reply as the array of objects that every request asks for."""
    try:
        items = json.loads(text)
    except ValueError as failure:
        raise ModelFailure(f"model response is not valid JSON: {failure}") from failure
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ModelFailure("model response is not a JSON array of objects")
    return items


def read_verdict(item: dict) -> tuple[int, list[str]]:
    number, failed = item.get("row"), item.get("failed_checks")
    if (
        not isinstance(number, int)
        or not isinstance(failed, list)
        # Compared with a list, a value that cannot be hashed is simply not found.
        or any(check not in list(CHECKS) for check in failed)
    ):
        raise ModelFailure("model response holds an unreadable verdict")
    return number, failed


def read_usage(counts: types.GenerateContentResponseUsageMetadata) -> Usage:
    # A count that does not apply to a reply is left out of it.
    return Usage(
        input_tokens=counts.prompt_token_count or 0,
        output_tokens=counts.candidates_token_count or 0,
        thinking_tokens=counts.thoughts_token_count or 0,
        total_tokens=counts.total_token_count or 0,
    )


class GeminiService:
    # Called with the token counts of each reply that has them; set by metered.
    on_usage: Callable[[Usage], None] | None = None

    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def metered(self, on_usage: Callable[[Usage], None]) -> "GeminiService":
        """Returns a copy, sharing this client, that reports each reply's counts."""
        service = copy.copy(self)
        service.on_usage = on_usage
        return service

    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]:
        task = f"Write {n} rows of realistic synthetic data for this domain: "
        prompt = prompt_header(task + description, fields) + (
            "Keep the values within each row consistent with one another. "
            f"{VALUE_FORMAT}"
        )
        row_schema = {
            "type": "OBJECT",
            "properties": {field.name: {"type": "STRING"} for field in fields},
            "required": [field.name for field in fields],
        }
        return self.request_json_array(prompt, row_schema)

    def judge(
        self, description: str, fields: list[Field], rows: list[dict]
    ) -> list[list[str] | None]:
        check_lines = "\n".join(CHECKS.values())
        row_lines = "\n".join(
            f"Row {number}: {json.dumps(row)}" for number, row in enumerate(rows, 1)
        )
        task = f"Judge each row of synthetic data for this domain: {description}"
        prompt = prompt_header(task, fields) + (
            f"Checks:\n{check_lines}\n"
            "For every row, give its row number and the checks it fails. "
            "A row that passes all three has an empty list.\n"
            f"{row_lines}"
        )
        # Verdicts are matched by row number, so a skipped row cannot shift the rest.
        replies = self.request_json_array(prompt, VERDICT_SCHEMA)
        verdicts = dict(read_verdict(reply) for reply in replies)
        return [verdicts.get(number) for number in range(1, len(rows) + 1)]

    def repair(
        self,
        description: str,
        fields: list[Field],
        row: dict,
        failed_checks: list[str],
    ) -> dict:
        failed_lines = "\n".join(CHECKS[check] for check in failed_checks)
        task = f"Correct one row of synthetic data for this domain: {description}"
        prompt = prompt_header(task, fields) + (
            f"The row fails these checks:\n{failed_lines}\n"
            "Return the whole row, changed as far as needed to pass them. "
            f"{VALUE_FORMAT}\n"
            f"Row: {json.dumps(row)}"
        )
        row_schema = {
            "type": "OBJECT",
            "properties": {field.name: {"type": "STRING"} for field in fields},
            "required": [field.name for field in fields],
        }
        repaired_rows = self.request_json_array(prompt, row_schema)
        # An empty answer is a failed repair: {} fails the schema check.
        return repaired_rows[0] if repaired_rows else {}

    def suggest_schema(self, description: str) -> str:
        prompt = (
            "Suggest the fields of a single-table dataset for this domain: "
            f"{description}\n"
            "Give each field a unique name, in lowercase words joined by "
            "underscores, and the one type that fits it (at most one primary_key)."
        )
        suggested = self.request_json_array(prompt, SUGGESTED_FIELD_SCHEMA)
        if any(not {"name", "type"} <= field.keys() for field in suggested):
            raise ModelFailure("model response holds a field with no name or type")
        return ", ".join(f"{field['name']}:{field['type']}" for field in suggested)

    def request_json_array(self, prompt: str, item_schema: dict) -> list[dict]:
        return read_objects(self.request_text(prompt, item_schema))

    def request_text(self, prompt: str, item_schema: dict) -> str:
        """Makes one request for an array of such items; returns the reply's text."""
        try:
            response = self.client.models.generate_content(
                model=MODEL_CODE,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema={"type": "ARRAY", "items": item_schema},
                ),
            )
        except errors.APIError as failure:
            # The SDK raises one class for every 4xx; only the code marks a quota stop.
            if failure.code == 429:
                raise QuotaRefused from failure
            raise ModelFailure(
                f"model service error {failure.code} {failure.status}: "
                f"{failure.message}"
            ) from failure
        # Network errors arrive as the HTTP library's own types, so whatever else
        # this one call raises is also a model-service failure.
        except Exception as failure:
            raise ModelFailure(
                f"model request failed: {type(failure).__name__}: {failure}"
            ) from failure
        return self.read_response(response)

    def read_response(self, response: types.GenerateContentResponse) -> str:
        """Reports the reply's token counts, then returns its text if it is whole."""
        # Counted first, because an unusable reply has used its tokens too.
        if self.on_usage and response.usage_metadata:
            self.on_usage(read_usage(response.usage_metadata))
        if not response.candidates:
            raise ModelFailure(f"model blocked the prompt: {response.prompt_feedback}")
        finish_reason = response.candidates[0].finish_reason
        if finish_reason != types.FinishReason.STOP or not response.text:
            raise ModelFailure(
                f"model response was blocked or truncated: {finish_reason}"
            )
        return response.text
