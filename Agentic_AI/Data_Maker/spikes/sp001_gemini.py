"""SP-001: does gemini-3.1-flash-lite return 50 string-valued rows in JSON mode?"""

import json
import os

from google import genai
from google.genai import types

FIELDS = ["name", "age", "city"]
ROW_COUNT = 50

row_schema = {
    "type": "OBJECT",
    "properties": {field: {"type": "STRING"} for field in FIELDS},
    "required": FIELDS,
}
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
response = client.models.generate_content(
    model="gemini-3.1-flash-lite",
    contents=(
        f"Write {ROW_COUNT} rows of fictional data about adult residents of Ohio. "
        "Fields: name (string), age (integer), city (string)."
    ),
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema={"type": "ARRAY", "items": row_schema},
    ),
)

rows = json.loads(response.text)
for row in rows:
    print(json.dumps(row))
conforming = sum(
    set(row) == set(FIELDS) and all(isinstance(value, str) for value in row.values())
    for row in rows
)
print(f"row count: {len(rows)}")
print(f"rows with exactly the schema keys and string values: {conforming}")
print(
    f"finish reason: {response.candidates[0].finish_reason.name}, "
    f"output tokens: {response.usage_metadata.candidates_token_count}"
)
