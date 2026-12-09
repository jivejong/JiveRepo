import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

MODEL = "gemini-3.1-flash-lite"


class BettingDecision(BaseModel):
    private_thought: str
    bluffing: bool
    action_id: str
    table_talk: str


PROMPT = (
    "You are Shipwreck at a poker table. Hole cards: Ah Kd. Pot 60, to call 20. "
    "Legal action_ids: fold, call_20, raise_min_40, all_in_980. Pick one action_id."
)

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
response = client.models.generate_content(
    model=MODEL,
    contents=PROMPT,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=BettingDecision,
    ),
)

print("native parsed type:", type(response.parsed).__name__)
print("validated via model_validate_json:", BettingDecision.model_validate_json(response.text))
usage = response.usage_metadata
print("usage fields:", sorted(k for k, v in usage.model_dump().items() if v is not None))
print("prompt_token_count:", usage.prompt_token_count)
print("candidates_token_count:", usage.candidates_token_count)
print("thoughts_token_count:", usage.thoughts_token_count)
print("total_token_count:", usage.total_token_count)
