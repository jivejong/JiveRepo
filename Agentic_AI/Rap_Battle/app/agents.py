"""Gemini 3.1 Flash Lite agent calls and verse validation."""

import asyncio
import json
import os
import re
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.models import (
    LIGHTING_THEMES,
    STROBE_STATES,
    HeatIndexOutput,
    JudgeVerdictOutput,
    MCName,
    ModeratorIntroOutput,
    VerseOutput,
    VerseRecord,
    load_beats_catalog,
    resolve_first_mc,
    validate_heat_index,
    validate_judge_verdict,
)

StageCall = tuple[str, dict[str, object]]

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


BeatId = Literal[
    "beat_01",
    "beat_02",
    "beat_03",
    "beat_04",
    "beat_05",
    "beat_06",
    "beat_07",
    "beat_08",
    "beat_09",
    "beat_10",
]
LightingTheme = Literal["default", "east_coast", "west_coast", "hype", "lockdown"]
StrobeState = Literal["off", "slow", "fast"]


def change_beat(beat_id: BeatId) -> str:
    """Switch the active background beat to a beat_id from beat_01 through beat_10."""
    return beat_id


def change_lighting(theme: LightingTheme, strobe: StrobeState) -> str:
    """Update stage lighting theme and strobe state."""
    return f"{theme}:{strobe}"


def _extract_tokens(response: object) -> int:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return 0
    return int(getattr(usage, "prompt_token_count", 0) or 0) + int(
        getattr(usage, "candidates_token_count", 0) or 0
    )


def create_genai_client() -> genai.Client:
    """Create a Google GenAI client from GEMINI_API_KEY."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment or .env.")
    return genai.Client(api_key=api_key)


def validate_verse_bars(bars: list[str], expected_bars: int = 8) -> list[str]:
    """Ensure exact expected bar count with no standard AI filler words."""
    cleaned = [bar.strip() for bar in bars if bar.strip()]
    if len(cleaned) > expected_bars:
        cleaned = cleaned[:expected_bars]
    if len(cleaned) != expected_bars:
        raise ValueError(f"Expected {expected_bars} bars, got {len(cleaned)}.")
    words = {w for line in cleaned for w in re.findall(r"[a-z]+", line.lower())}
    found_filler = sorted(words & BANNED_FILLER_WORDS)
    if found_filler:
        raise ValueError(f"Verse used banned AI filler words: {', '.join(found_filler)}.")
    return cleaned


def _build_verse_prompt(
    mc: MCName,
    round_num: int,
    subject: str,
    history: list[VerseRecord],
    max_rounds: int = 3,
    bars_per_verse: int = 8,
) -> str:
    persona = MC_PERSONAS[mc]
    prior = "\n".join(
        f"Round {v.round} ({v.mc}): " + " / ".join(v.bars) for v in history[-2:]
    )
    prior_block = f"Recent verses:\n{prior}\n" if prior else ""
    banned = ", ".join(sorted(BANNED_FILLER_WORDS))
    beats = ", ".join(
        f"{bid} ({t['name']} - {t['style']})" for bid, t in load_beats_catalog().items()
    )
    themes = ", ".join(sorted(LIGHTING_THEMES))
    strobes = ", ".join(sorted(STROBE_STATES))
    return (
        f"You are the {mc} MC ({persona}) in Round {round_num} of {max_rounds}.\n"
        f"Battle subject: {subject}\n"
        f"{prior_block}"
        f"Available beats: {beats}.\n"
        f"Stage lighting themes: {themes}. Strobe states: {strobes}.\n"
        "Call change_beat to pick a beat matching your coast and optionally call change_lighting to set the stage vibe, "
        f"then write EXACTLY {bars_per_verse} bars ({bars_per_verse} lines) directly addressing the battle subject.\n"
        f'Your JSON "bars" array MUST have length {bars_per_verse} (no more, no fewer).\n'
        "Use strict AABB or ABAB end-rhyme schemes with punchlines.\n"
        f"NEVER use these filler words: {banned}."
    )


async def generate_mc_verse(
    client: genai.Client,
    mc: MCName,
    round_num: int,
    subject: str,
    history: list[VerseRecord],
    max_rounds: int = 3,
    bars_per_verse: int = 8,
) -> tuple[list[str], int, list[StageCall]]:
    """Generate a verse of bars_per_verse lines plus token count and stage tool calls."""
    prompt = _build_verse_prompt(
        mc, round_num, subject, history, max_rounds=max_rounds, bars_per_verse=bars_per_verse
    )
    config = types.GenerateContentConfig(
        tools=[change_beat, change_lighting],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        response_mime_type="application/json",
        response_schema=VerseOutput,
        temperature=0.9,
    )
    response = await asyncio.to_thread(
        client.models.generate_content, model=MODEL_ID, contents=prompt, config=config
    )
    tokens = _extract_tokens(response)
    raw_calls = getattr(response, "function_calls", None) or []
    stage_calls: list[StageCall] = [
        (fc.name, dict(fc.args or {})) for fc in raw_calls
    ]

    if stage_calls:
        fn_parts = [
            types.Part.from_function_response(name=name, response={"status": "applied"})
            for name, _args in stage_calls
        ]
        follow_up = await asyncio.to_thread(
            client.models.generate_content,
            model=MODEL_ID,
            contents=[
                prompt,
                response.candidates[0].content,
                types.Content(role="tool", parts=fn_parts),
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=VerseOutput,
                temperature=0.9,
            ),
        )
        tokens += _extract_tokens(follow_up)
        response = follow_up

    parsed = VerseOutput.model_validate_json(response.text or "")
    return validate_verse_bars(parsed.bars, expected_bars=bars_per_verse), tokens, stage_calls


async def evaluate_heat_index(
    client: genai.Client,
    mc: MCName,
    round_num: int,
    subject: str,
    bars: list[str],
    heat_threshold: int = 9,
) -> tuple[int, int]:
    """Score a verse's intensity/heat from 1 to 10; returns (heat_index, tokens)."""
    joined = "\n".join(bars)
    prompt = (
        f"You are the Heat Index Evaluator for Round {round_num} ({mc} on '{subject}').\n"
        "Rate the verse intensity and crowd-ignition risk as an integer from 1 to 10.\n"
        f"Scores 1-{heat_threshold - 1} are safe; {heat_threshold}-10 mean the verse is too explosive and Security must cut the mic.\n"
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
    return validate_heat_index(raw.get("heat_index")), _extract_tokens(response)


async def generate_security_intervention(
    client: genai.Client, mc: MCName, round_num: int, heat_index: int
) -> tuple[str, int, list[StageCall]]:
    """Generate Security's mic-cut announcement and optional lockdown lighting call."""
    prompt = (
        f"You are Stage Security. In Round {round_num}, {mc} hit Heat Index {heat_index}/10.\n"
        "Call change_lighting(theme='lockdown', strobe='fast') and deliver a punchy "
        "1-2 sentence announcement cutting their mic immediately."
    )
    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[change_lighting],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            temperature=0.7,
        ),
    )
    tokens = _extract_tokens(response)
    raw_calls = getattr(response, "function_calls", None) or []
    stage_calls: list[StageCall] = [
        (fc.name, dict(fc.args or {})) for fc in raw_calls
    ]
    text = (response.text or "").strip()
    if not text and stage_calls:
        fn_parts = [
            types.Part.from_function_response(name=name, response={"status": "applied"})
            for name, _args in stage_calls
        ]
        follow_up = await asyncio.to_thread(
            client.models.generate_content,
            model=MODEL_ID,
            contents=[
                prompt,
                response.candidates[0].content,
                types.Content(role="tool", parts=fn_parts),
            ],
            config=types.GenerateContentConfig(temperature=0.7),
        )
        tokens += _extract_tokens(follow_up)
        text = (follow_up.text or "").strip()
    return (
        text or f"Security cut {mc}'s mic at Heat Index {heat_index}/10!",
        tokens,
        stage_calls,
    )


async def generate_moderator_intro(
    client: genai.Client, subject: str
) -> tuple[str, MCName, int]:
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
    return text, resolve_first_mc(raw.get("first_mc")), _extract_tokens(response)


async def generate_judge_verdict(
    client: genai.Client,
    subject: str,
    transcript: list[VerseRecord],
    max_rounds: int = 3,
) -> tuple[dict[str, object], int]:
    """Evaluate the full battle transcript and return a validated Judge verdict."""
    lines = "\n".join(
        f"Round {v.round} - {v.mc} (Heat {v.heat_index}): " + " | ".join(v.bars)
        for v in transcript
    )
    prompt = (
        f"You are the Rap Battle Judges evaluating a {max_rounds}-round battle on '{subject}'.\n"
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
    return validate_judge_verdict(raw), _extract_tokens(response)
