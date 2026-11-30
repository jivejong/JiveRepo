"""Gemini 3.1 Flash Lite agent calls and verse validation."""

import asyncio
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.models import MCName, VerseOutput, VerseRecord

MODEL_ID = "gemini-3.1-flash-lite"

BANNED_FILLER_WORDS = frozenset(
    {
        "delve",
        "tapestry",
        "testament",
        "unleash",
        "elevate",
        "symphony",
        "beacon",
        "realm",
        "nuance",
        "myriad",
        "crucible",
        "kaleidoscope",
    }
)

MC_PERSONAS: dict[MCName, str] = {
    "East Coast": "gritty, lyrical New York boom-bap battle MC with sharp internal rhymes",
    "West Coast": "smooth, hard-hitting Los Angeles G-funk battle MC with ruthless punchlines",
}


def create_genai_client() -> genai.Client:
    """Create a Google GenAI client from GEMINI_API_KEY."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment or .env.")
    return genai.Client(api_key=api_key)


def validate_verse_bars(bars: list[str]) -> list[str]:
    """Ensure exactly 8 non-empty bars with no standard AI filler words."""
    cleaned = [bar.strip() for bar in bars if bar.strip()]
    if len(cleaned) != 8:
        raise ValueError(f"Expected 8 bars, got {len(cleaned)}.")
    words = {w for line in cleaned for w in re.findall(r"[a-z]+", line.lower())}
    found_filler = sorted(words & BANNED_FILLER_WORDS)
    if found_filler:
        raise ValueError(f"Verse used banned AI filler words: {', '.join(found_filler)}.")
    return cleaned


def _build_verse_prompt(
    mc: MCName, round_num: int, subject: str, history: list[VerseRecord]
) -> str:
    persona = MC_PERSONAS[mc]
    prior = "\n".join(
        f"Round {v.round} ({v.mc}): " + " / ".join(v.bars) for v in history[-2:]
    )
    prior_block = f"Recent verses:\n{prior}\n" if prior else ""
    banned = ", ".join(sorted(BANNED_FILLER_WORDS))
    return (
        f"You are the {mc} MC ({persona}) in Round {round_num} of 3.\n"
        f"Battle subject: {subject}\n"
        f"{prior_block}"
        "Write exactly 8 bars (8 lines) directly addressing the battle subject.\n"
        "Use strict AABB or ABAB end-rhyme schemes with punchlines.\n"
        f"NEVER use these filler words: {banned}."
    )


async def generate_mc_verse(
    client: genai.Client,
    mc: MCName,
    round_num: int,
    subject: str,
    history: list[VerseRecord],
) -> list[str]:
    """Generate and validate an 8-bar verse from gemini-3.1-flash-lite."""
    prompt = _build_verse_prompt(mc, round_num, subject, history)
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=VerseOutput,
            temperature=0.9,
        ),
    )
    parsed = VerseOutput.model_validate_json(response.text or "")
    return validate_verse_bars(parsed.bars)
