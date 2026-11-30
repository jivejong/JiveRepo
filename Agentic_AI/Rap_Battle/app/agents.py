"""Gemini 3.1 Flash Lite agent calls and verse validation."""

import asyncio
import json
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.models import (
    HeatIndexOutput,
    JudgeVerdictOutput,
    MCName,
    ModeratorIntroOutput,
    VerseOutput,
    VerseRecord,
    resolve_first_mc,
    validate_heat_index,
    validate_judge_verdict,
)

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


async def evaluate_heat_index(
    client: genai.Client,
    mc: MCName,
    round_num: int,
    subject: str,
    bars: list[str],
) -> int:
    """Score a verse's intensity/heat from 1 to 10 using gemini-3.1-flash-lite."""
    joined = "\n".join(bars)
    prompt = (
        f"You are the Heat Index Evaluator for Round {round_num} ({mc} on '{subject}').\n"
        "Rate the verse intensity and crowd-ignition risk as an integer from 1 to 10.\n"
        "Scores 1-7 are safe; 8-10 mean the verse is too explosive and Security must cut the mic.\n"
        f"Verse:\n{joined}"
    )
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=HeatIndexOutput,
            temperature=0.4,
        ),
    )
    raw = json.loads(response.text or "{}")
    return validate_heat_index(raw.get("heat_index"))


async def generate_security_intervention(
    client: genai.Client, mc: MCName, round_num: int, heat_index: int
) -> str:
    """Generate Security's mic-cut announcement for Heat Index >= 8."""
    prompt = (
        f"You are Stage Security. In Round {round_num}, {mc} hit Heat Index {heat_index}/10.\n"
        "Deliver a punchy 1-2 sentence announcement cutting their mic immediately."
    )
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7),
    )
    text = (response.text or "").strip()
    return text or f"Security cut {mc}'s mic at Heat Index {heat_index}/10!"


async def generate_moderator_intro(
    client: genai.Client, subject: str
) -> tuple[str, MCName]:
    """Generate Moderator intro naming the subject and coin toss winner."""
    prompt = (
        f"You are the Rap Battle Moderator. Introduce tonight's battle on '{subject}' "
        "in 2 punchy sentences that explicitly name the subject, then announce a coin toss "
        "choosing 'East Coast' or 'West Coast' to go first."
    )
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ModeratorIntroOutput,
            temperature=0.8,
        ),
    )
    raw = json.loads(response.text or "{}")
    text = str(raw.get("text") or "").strip()
    if subject.lower() not in text.lower():
        text = f"Welcome to the battle on {subject}! {text}".strip()
    return text, resolve_first_mc(raw.get("first_mc"))


async def generate_judge_verdict(
    client: genai.Client, subject: str, transcript: list[VerseRecord]
) -> dict[str, object]:
    """Evaluate the full 3-round transcript and return a validated Judge verdict."""
    lines = "\n".join(
        f"Round {v.round} - {v.mc} (Heat {v.heat_index}): " + " | ".join(v.bars)
        for v in transcript
    )
    prompt = (
        f"You are the Rap Battle Judges evaluating a 3-round battle on '{subject}'.\n"
        "Score both 'East Coast' and 'West Coast' from 1 to 100 (integers), pick the "
        "winner ('East Coast' or 'West Coast'), and provide a concise text rationale.\n"
        f"Transcript:\n{lines}"
    )
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=JudgeVerdictOutput,
            temperature=0.4,
        ),
    )
    raw = json.loads(response.text or "{}")
    return validate_judge_verdict(raw)
