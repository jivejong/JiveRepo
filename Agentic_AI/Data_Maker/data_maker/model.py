import json
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from google import genai
from google.genai import errors, types

MODEL_CODE = "gemini-3.1-flash-lite"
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


class QuotaRefused(Exception):
    pass


class ModelFailure(Exception):
    """Any model-service failure but a quota refusal; the message names the cause."""


@dataclass(frozen=True)
class Field:
    name: str
    type: str


class ModelService(Protocol):
    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]: ...

    def judge(
        self, description: str, fields: list[Field], rows: list[dict]
    ) -> list[list[str] | None]: ...


class GeminiService:
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]:
        field_lines = "\n".join(f"- {field.name} ({field.type})" for field in fields)
        prompt = (
            f"Today's date is {date.today()}. "
            "An age counts only the birthdays reached by that date.\n"
            f"Write {n} rows of realistic synthetic data for this domain: {description}\n"
            f"Fields:\n{field_lines}\n"
            "Keep the values within each row consistent with one another. "
            "Write every value as a string: integers as digits, decimals as plain "
            "numbers without thousands separators, booleans as true or false, "
            "and dates as YYYY-MM-DD."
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
        field_lines = "\n".join(f"- {field.name} ({field.type})" for field in fields)
        row_lines = "\n".join(
            f"Row {number}: {json.dumps(row)}" for number, row in enumerate(rows, 1)
        )
        prompt = (
            f"Today's date is {date.today()}. "
            "An age counts only the birthdays reached by that date.\n"
            f"Judge each row of synthetic data for this domain: {description}\n"
            f"Fields:\n{field_lines}\n"
            "Checks:\n"
            "a (ranges): each value is within the range or distribution the domain "
            "description states for its field. Where it states none, use your own "
            "knowledge of the domain.\n"
            "b (consistency): the values within the row agree with one another.\n"
            "c (vocabulary): the wording of the values suits the domain.\n"
            "For every row, give its row number and the checks it fails. "
            "A row that passes all three has an empty list.\n"
            f"{row_lines}"
        )
        # Verdicts are matched by row number, so a skipped row cannot shift the rest.
        verdicts = {
            verdict["row"]: verdict["failed_checks"]
            for verdict in self.request_json_array(prompt, VERDICT_SCHEMA)
        }
        return [verdicts.get(number) for number in range(1, len(rows) + 1)]

    def request_json_array(self, prompt: str, item_schema: dict) -> list:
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
        if not response.candidates:
            raise ModelFailure(f"model blocked the prompt: {response.prompt_feedback}")
        finish_reason = response.candidates[0].finish_reason
        if finish_reason != types.FinishReason.STOP or not response.text:
            raise ModelFailure(
                f"model response was blocked or truncated: {finish_reason}"
            )
        return json.loads(response.text)
