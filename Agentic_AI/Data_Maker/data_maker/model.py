import json
from dataclasses import dataclass
from typing import Protocol

from google import genai
from google.genai import types

MODEL_CODE = "gemini-3.1-flash-lite"


@dataclass(frozen=True)
class Field:
    name: str
    type: str


class ModelService(Protocol):
    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]: ...


class GeminiService:
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]:
        field_lines = "\n".join(f"- {field.name} ({field.type})" for field in fields)
        prompt = (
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
        response = self.client.models.generate_content(
            model=MODEL_CODE,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema={"type": "ARRAY", "items": row_schema},
            ),
        )
        return json.loads(response.text)
