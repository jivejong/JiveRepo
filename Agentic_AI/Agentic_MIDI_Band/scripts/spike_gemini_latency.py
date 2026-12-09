import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
BUDGET_160_BPM_S = 5.1
BUDGET_120_BPM_S = 6.8


class DrumBar(BaseModel):
    kick: list[int]
    snare: list[int]
    hat: list[int]
    perc: list[int]


class DrumsAgentOutput(BaseModel):
    bars: list[DrumBar]
    band_note: str


class KeysChordEvent(BaseModel):
    step: int
    notes: list[str]
    vel: float
    dur: int


class KeysTrackOutput(BaseModel):
    style: Literal["stabs", "pad", "arp"]
    bars: list[list[KeysChordEvent]]


class KeysAgentOutput(BaseModel):
    bpm: int
    key: str
    chords: list[str]
    keys: KeysTrackOutput
    band_note: str


class BassNoteEvent(BaseModel):
    step: int
    note: str
    vel: float
    dur: int


class BassAgentOutput(BaseModel):
    bars: list[list[BassNoteEvent]]
    band_note: str


STARTER_STATE = {
    "bpm": 120,
    "key": "A minor",
    "chords": ["Am7", "Fmaj7", "Dm7", "E7"],
    "kick_bars": [[0, 6, 8], [0, 6, 8, 14], [0, 6, 8], [0, 6, 8, 12]],
}

RUN_REQUESTS = [
    "",
    "switch to C minor, drop keys on bar 4",
    "",
]


async def call_agent(
    client: genai.Client,
    model: str,
    prompt: str,
    schema: type[BaseModel],
) -> BaseModel:
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema,
        temperature=0.7,
    )
    response = await client.aio.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )
    if not response.text:
        raise ValueError(f"Empty response for {schema.__name__}")
    return schema.model_validate_json(response.text)


def build_keys_prompt(user_request: str) -> str:
    req_line = user_request or "Evolve the groove subtly while keeping the pocket."
    return (
        "You are Keys in a 3-piece MIDI band. Produce exactly 4 bars (16 steps 0..15). "
        f"Current state: {json.dumps(STARTER_STATE)}. "
        f"Bandleader request: {req_line!r}. "
        "Return bpm (70..160), key, chords (4 strings), keys (style stabs|pad|arp, 4 bars), "
        "and a 1-line band_note (<=160 chars). Use pitch strings like C4, Eb3, F#4."
    )


def build_drums_prompt(user_request: str) -> str:
    req_line = user_request or "Evolve the groove subtly while keeping the pocket."
    return (
        "You are Drums in a 3-piece MIDI band. Produce exactly 4 bars of step indices (0..15) "
        "for kick, snare, hat, perc. "
        f"Current state: {json.dumps(STARTER_STATE)}. "
        f"Bandleader request: {req_line!r}. "
        "Return 4 bars and a 1-line band_note (<=160 chars)."
    )


def build_bass_prompt(
    keys_out: KeysAgentOutput,
    drums_out: DrumsAgentOutput,
    user_request: str,
) -> str:
    kicks = [bar.kick for bar in drums_out.bars]
    req_line = user_request or "Lock to the new chords and kick hits."
    return (
        "You are Bass in a 3-piece MIDI band. Produce exactly 4 bars (steps 0..15, "
        "pitch like C2/Eb2, vel 0.1..1.0, dur 1..16). "
        f"New bpm={keys_out.bpm}, key={keys_out.key}, chords={keys_out.chords}, "
        f"kick_bars={kicks}. Bandleader request: {req_line!r}. "
        "Return 4 bars and a 1-line band_note (<=160 chars)."
    )


def validate_counts(
    keys_out: KeysAgentOutput,
    drums_out: DrumsAgentOutput,
    bass_out: BassAgentOutput,
) -> None:
    if len(keys_out.chords) != 4 or len(keys_out.keys.bars) != 4:
        raise ValueError("Keys output did not return 4 chords and 4 bars")
    if len(drums_out.bars) != 4:
        raise ValueError("Drums output did not return 4 bars")
    if len(bass_out.bars) != 4:
        raise ValueError("Bass output did not return 4 bars")


async def run_cycle(
    client: genai.Client,
    model: str,
    user_request: str,
) -> tuple[float, float, float]:
    t0 = time.perf_counter()
    keys_task = call_agent(client, model, build_keys_prompt(user_request), KeysAgentOutput)
    drums_task = call_agent(client, model, build_drums_prompt(user_request), DrumsAgentOutput)
    keys_out, drums_out = await asyncio.gather(keys_task, drums_task)
    t1 = time.perf_counter()

    bass_prompt = build_bass_prompt(keys_out, drums_out, user_request)
    bass_out = await call_agent(client, model, bass_prompt, BassAgentOutput)
    t2 = time.perf_counter()

    validate_counts(keys_out, drums_out, bass_out)
    return (t1 - t0, t2 - t1, t2 - t0)


async def run_all(api_key: str, model: str) -> int:
    client = genai.Client(api_key=api_key)
    totals: list[float] = []
    for idx, req in enumerate(RUN_REQUESTS, start=1):
        try:
            s1, s2, total = await run_cycle(client, model, req)
        except Exception as exc:
            print(f"Run {idx}/3 FAILED ({type(exc).__name__}): {exc}")
            return 1
        totals.append(total)
        print(
            f"Run {idx}/3 OK: stage1={s1:.2f}s stage2={s2:.2f}s total={total:.2f}s "
            f"(<=5.1s@160bpm: {total <= BUDGET_160_BPM_S}, <=6.8s@120bpm: {total <= BUDGET_120_BPM_S})"
        )

    avg_total = sum(totals) / len(totals)
    max_total = max(totals)
    print(
        f"Summary ({model}): 3/3 valid DC-02..DC-04 | "
        f"avg={avg_total:.2f}s max={max_total:.2f}s | "
        f"budgets: 160bpm={BUDGET_160_BPM_S}s 120bpm={BUDGET_120_BPM_S}s"
    )
    return 0


def main() -> int:
    load_dotenv(ROOT_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print(
            f"Error: GEMINI_API_KEY is missing or empty. Set it in {ROOT_DIR / '.env'} or environment.",
            file=sys.stderr,
        )
        return 1
    model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite").strip() or "gemini-3.1-flash-lite"
    return asyncio.run(run_all(api_key, model))


if __name__ == "__main__":
    raise SystemExit(main())
