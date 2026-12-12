#!/usr/bin/env python3
"""Stage 2: structured fan-out, Python validation, bounded repair, semantic critic.

    python fanout_agents.py staging/<drop_id>/brief.json
    python fanout_agents.py staging/<drop_id>/brief.json --only linkedin,x_thread
    python fanout_agents.py staging/<drop_id>/brief.json --dry-run          # no API calls; prints input sizes

Flow per channel:  generate JSON (placeholders only) -> checks.validate_channel (Python) ->
if violations, one bounded repair loop with the exact violations -> write drafts/.
Then one semantic critic pass over drafts that passed. Python recomputes the verdict.
A failure in one channel never discards another channel's draft.
Human edits live in approved/ (see approve.py); this script only ever writes drafts/.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import threading
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable

import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, ValidationError

import checks

HERE = Path(__file__).resolve().parent
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")  # pin the exact string; models get retired
AGENT_CHANNELS = ("x_thread", "linkedin", "substack", "hacker_news", "reddit")
RETRY_CODES = {408, 429, 500, 502, 503, 504}
MAX_OUTPUT_TOKENS = 8192
# Least-privilege context: which source_context parts each agent may see.
CONTEXT_KEYS = {
    "x_thread": [], "linkedin": ["readme"], "substack": ["readme", "entry_files", "abstract"],
    "hacker_news": ["readme"], "reddit": ["readme"],
}


# --------------------------------------------------------------------------- response schemas

class XThread(BaseModel):
    posts: list[str]


class LinkedIn(BaseModel):
    post: str


class SubstackSection(BaseModel):
    heading: str
    body_markdown: str


class Substack(BaseModel):
    title: str
    subtitle: str
    sections: list[SubstackSection]
    pull_quotes: list[str]


class HackerNews(BaseModel):
    title_candidates: list[str]
    comment_outline: list[str]


class RedditPost(BaseModel):
    subreddit: str
    title: str
    body: str


class Reddit(BaseModel):
    posts: list[RedditPost]


class Finding(BaseModel):
    channel: str
    severity: str  # high | medium | low
    rule: str      # overclaim | unsupported_claim | thesis_drift | limitation_smoothing | cross_channel | tone
    quote: str     # copied exactly from the draft
    reason: str


class CriticReport(BaseModel):
    findings: list[Finding]


SCHEMAS: dict[str, type[BaseModel]] = {
    "x_thread": XThread, "linkedin": LinkedIn, "substack": Substack, "hacker_news": HackerNews, "reddit": Reddit,
}


# --------------------------------------------------------------------------- model calls

class EmptyResponse(RuntimeError):
    pass


class RunLog:
    def __init__(self, path: Path):
        self.path, self._lock = path, threading.Lock()

    def write(self, rec: dict) -> None:
        with self._lock, self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": checks.utc_now(), **rec}, ensure_ascii=False) + "\n")


class Caller:
    """One place for timeouts, retry/backoff, empty/truncated-response detection and telemetry."""

    def __init__(self, client: Any, log: RunLog, sleep: Callable[[float], None] = time.sleep, attempts: int = 4):
        self.client, self.log, self.sleep, self.attempts = client, log, sleep, attempts

    def call(self, *, label: str, model: str, system: str, contents: str, schema: type[BaseModel], temperature: float) -> tuple[str, dict]:
        sys_sha = checks.sha256_text(system)[:12]
        for attempt in range(1, self.attempts + 1):
            t0 = time.time()
            try:
                resp = self.client.models.generate_content(
                    model=model, contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system, temperature=temperature, max_output_tokens=MAX_OUTPUT_TOKENS,
                        response_mime_type="application/json", response_schema=schema))
            except (genai_errors.APIError, httpx.TimeoutException, httpx.TransportError) as e:
                code = getattr(e, "code", None)
                transient = code in RETRY_CODES or isinstance(e, (httpx.TimeoutException, httpx.TransportError))
                self.log.write({"label": label, "model": model, "attempt": attempt, "error": f"{type(e).__name__}: {str(e)[:200]}", "transient": transient})
                if transient and attempt < self.attempts:
                    self.sleep(2.0 * 2 ** (attempt - 1) + random.uniform(0, 1))
                    continue
                raise
            cand = resp.candidates[0] if getattr(resp, "candidates", None) else None
            fr = getattr(cand, "finish_reason", None)
            finish = getattr(fr, "name", str(fr)) if fr is not None else "NONE"
            um = getattr(resp, "usage_metadata", None)
            usage = {"prompt_tokens": getattr(um, "prompt_token_count", None), "output_tokens": getattr(um, "candidates_token_count", None),
                     "total_tokens": getattr(um, "total_token_count", None)}
            self.log.write({"label": label, "model": model, "attempt": attempt, "system_sha": sys_sha, "finish": finish,
                            "seconds": round(time.time() - t0, 2), **usage})
            text = (getattr(resp, "text", None) or "").strip()
            if not text:
                raise EmptyResponse(f"empty response (finish_reason={finish})")
            if finish != "STOP":
                raise EmptyResponse(f"response ended with finish_reason={finish}; output may be truncated")
            return text, usage
        raise RuntimeError("unreachable")


def get_client() -> Any:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=key, http_options=types.HttpOptions(timeout=120_000))


# --------------------------------------------------------------------------- prompt assembly

def agent_view(brief: dict, channel: str) -> dict:
    view = {k: brief[k] for k in ("drop", "links", "editorial", "attested", "verified", "facts")}
    view["channel_config"] = brief["channels"].get(channel, {})
    sc = brief.get("source_context") or {}
    ctx: dict[str, Any] = {}
    for key in CONTEXT_KEYS[channel]:
        val = sc.get(key)
        if not val:
            continue
        ctx[key] = {p: e["text"] for p, e in val.items()} if key == "entry_files" else val["text"]
    if ctx:
        view["source_context"] = ctx
    return view


def critic_view(brief: dict) -> dict:
    view = {k: brief[k] for k in ("drop", "links", "editorial", "attested", "verified", "facts")}
    sc = brief.get("source_context") or {}
    view["source_context"] = {
        k: ({p: e["text"] for p, e in v.items()} if k == "entry_files" else v["text"]) for k, v in sc.items() if v}
    return view


def load_examples(channel: str, k: int = 2) -> list[str]:
    path = Path(os.environ.get("PIPELINE_CORPUS_DIR", HERE / "corpus")) / f"{channel}.jsonl"
    if not path.is_file():
        return []
    rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return [r["text"] for r in rows[-k:]]


def build_user(channel: str, brief: dict, cfg: dict, overlays: dict, examples: list[str]) -> str:
    limits = {k: v for k, v in cfg.get(channel, {}).items() if k not in ("subs", "forbidden_openers", "extra_banned")}
    if channel == "x_thread" and "bluesky" in brief["channels"]:
        limits["bluesky_mirror_max_graphemes"] = cfg["bluesky"]["max_graphemes"]
    ov = overlays.get(channel, {})
    overlay = ov.get(brief["drop"]["pillar_type"]) or ov.get("default") or ""
    parts = [
        "<brief>\n" + json.dumps(agent_view(brief, channel), ensure_ascii=False, separators=(",", ":")) + "\n</brief>",
        "<channel_limits>\n" + json.dumps(limits) + "\n</channel_limits>",
    ]
    if overlay.strip():
        parts.append("<pillar_overlay>\n" + overlay.strip() + "\n</pillar_overlay>")
    if examples:
        parts.append('<voice_examples note="style reference only; their facts and numbers are not available to you">\n'
                     + "\n---\n".join(examples) + "\n</voice_examples>")
    return "\n\n".join(parts)


def repair_block(prev_text: str, violations: list[dict]) -> str:
    lines = "\n".join(f"- [{v['rule']}] {v['detail']}" for v in violations)
    return (f"\n\n<previous_output>\n{prev_text}\n</previous_output>\n<violations>\n{lines}\n</violations>\n"
            "Return the full corrected JSON. Change only what is needed to fix these violations.")


# --------------------------------------------------------------------------- per-channel run

def run_channel(caller: Caller, model: str, channel: str, brief: dict, cfg: dict, overlays: dict,
                prompts: dict[str, str], max_repairs: int) -> dict:
    schema = SCHEMAS[channel]
    system = prompts["_common"] + "\n\n" + prompts[channel]
    user = build_user(channel, brief, cfg, overlays, load_examples(channel))
    attempts: list[dict] = []
    violations: list[dict] = []
    draft, files, prev = None, {}, None
    for n in range(1, max_repairs + 2):
        contents = user if prev is None else user + repair_block(prev, violations)
        try:
            text, usage = caller.call(label=f"{channel}#{n}", model=model, system=system, contents=contents, schema=schema, temperature=0.4)
        except EmptyResponse as e:
            violations = [checks.viol("empty_response", str(e))]
            attempts.append({"attempt": n, "violations": 1})
            continue
        prev = text
        try:
            draft = schema.model_validate_json(text).model_dump()
        except ValidationError as e:
            draft, violations = None, [checks.viol("schema", str(e)[:300])]
            attempts.append({"attempt": n, "violations": 1, "usage": usage})
            continue
        files, violations = checks.validate_channel(channel, draft, brief, cfg)
        attempts.append({"attempt": n, "violations": len(violations), "usage": usage})
        if not violations:
            break
    ok = draft is not None and not violations
    return {"channel": channel, "status": "ok" if ok else "needs_human", "attempts": attempts,
            "violations": violations, "draft": draft, "files": files}


def safe_run(*args: Any, **kwargs: Any) -> dict:
    channel = args[2] if len(args) > 2 else kwargs.get("channel")  # run_channel(caller, model, channel, ...)
    try:
        return run_channel(*args, **kwargs)
    except Exception as e:  # one channel failing must never discard the others
        return {"channel": channel, "status": "error", "error": f"{type(e).__name__}: {e}", "attempts": [], "violations": [], "draft": None, "files": {}}


# --------------------------------------------------------------------------- critic

def run_critic(caller: Caller, model: str, brief: dict, drafts_md: dict[str, str], prompts: dict[str, str]) -> dict:
    contents = ("<brief>\n" + json.dumps(critic_view(brief), ensure_ascii=False, separators=(",", ":")) + "\n</brief>\n\n"
                + "\n\n".join(f'<draft channel="{ch}">\n{md}\n</draft>' for ch, md in drafts_md.items()))
    text, usage = caller.call(label="critic", model=model, system=prompts["grounding_critic"], contents=contents,
                              schema=CriticReport, temperature=0.1)
    report = CriticReport.model_validate_json(text)
    verified, unverified = [], []
    for f in report.findings:
        q, md = checks.norm_ws(f.quote), checks.norm_ws(drafts_md.get(f.channel, ""))
        (verified if q and q in md else unverified).append(f.model_dump())
    sev = {f["severity"] for f in verified}
    verdict = "FAIL" if "high" in sev else "WARN" if "medium" in sev else "PASS"
    return {"verdict": verdict, "verified_findings": verified, "unverified_findings_ignored": unverified, "usage": usage, "model": model}


# --------------------------------------------------------------------------- main

def load_config() -> tuple[dict, dict, dict[str, str]]:
    cfg = tomllib.loads((HERE / "channels.toml").read_text(encoding="utf-8"))
    overlays = tomllib.loads((HERE / "overlays.toml").read_text(encoding="utf-8"))
    prompts = {}
    for name in ("_common", *AGENT_CHANNELS, "grounding_critic"):
        p = HERE / "prompts" / f"{name}.md"
        if not p.is_file():
            raise FileNotFoundError(f"missing prompt file: {p}")
        prompts[name] = p.read_text(encoding="utf-8")
    return cfg, overlays, prompts


def main(argv: list[str] | None = None, client: Any = None, sleep: Callable[[float], None] = time.sleep) -> int:
    ap = argparse.ArgumentParser(description="Stage 2: fan-out agents, validators, critic.")
    ap.add_argument("brief_path", type=Path)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--critic-model", default=None, help="default: same as --model; a stronger model is cheap here (small input)")
    ap.add_argument("--only", default="", help="comma-separated channels to (re)run")
    ap.add_argument("--max-repairs", type=int, default=2)
    ap.add_argument("--no-critic", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    brief_path = args.brief_path.resolve()
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    if brief.get("schema_version") != 2:
        print("[ERROR] brief.json schema_version != 2; re-run extract_brief.py", file=sys.stderr)
        return 2
    cfg, overlays, prompts = load_config()
    staging = brief_path.parent
    channels = [c for c in AGENT_CHANNELS if c in brief["channels"]]
    if args.only:
        wanted = {c.strip() for c in args.only.split(",") if c.strip()}
        unknown = wanted - set(AGENT_CHANNELS)
        if unknown:
            print(f"[ERROR] unknown channel(s) in --only: {sorted(unknown)}", file=sys.stderr)
            return 2
        channels = [c for c in channels if c in wanted]
    if not channels:
        print("[WARN] nothing to run (no enabled channels match)")
        return 0

    if args.dry_run:
        for c in channels:
            n = len(prompts["_common"]) + len(prompts[c]) + len(build_user(c, brief, cfg, overlays, load_examples(c)))
            print(f"[DRY] {c}: ~{n} chars of input (~{n // 4} tokens)")
        return 0

    try:
        client = client or get_client()
    except RuntimeError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    log = RunLog(staging / "run.jsonl")
    caller = Caller(client, log, sleep=sleep)
    drafts_dir = staging / "drafts"
    drafts_dir.mkdir(exist_ok=True)
    report_path = staging / "report.json"
    report = checks.load_json(report_path, {}) or {}
    report.setdefault("channels", {})
    report.update({"brief_sha256": checks.sha256_bytes(brief_path.read_bytes()), "generated_at_utc": checks.utc_now(),
                   "model": args.model})

    print(f"[INFO] {len(channels)} agent(s) in parallel: {', '.join(channels)} ({args.model})")
    with ThreadPoolExecutor(max_workers=len(channels)) as pool:
        futs = [pool.submit(safe_run, caller, args.model, c, brief, cfg, overlays, prompts, args.max_repairs) for c in channels]
        for fut in as_completed(futs):
            res = fut.result()  # safe_run never raises
            ch = res["channel"]
            for name, text in res["files"].items():
                (drafts_dir / name).write_text(text, encoding="utf-8")
            if res["draft"] is not None:
                checks.write_json_atomic(drafts_dir / f"{ch}.json", {"draft": res["draft"], "violations": res["violations"]})
            report["channels"][ch] = {k: res[k] for k in ("status", "attempts", "violations")} | (
                {"error": res["error"]} if "error" in res else {}) | {"files": sorted(res["files"])}
            state = {"ok": "drafted", "needs_human": "needs_human", "error": "error"}[res["status"]]
            checks.update_status(staging, lambda st, ch=ch, state=state, res=res: (
                st["channels"].setdefault(ch, {}).update({"state": state, "draft_sha256": checks.sha256_text("".join(res["files"].values()))}),
                st["history"].append({"at": checks.utc_now(), "event": f"{ch}:{state}"})))
            tag = {"ok": "OK  ", "needs_human": "HUMAN", "error": "ERROR"}[res["status"]]
            extra = f" - {len(res['violations'])} violation(s) after {len(res['attempts'])} attempt(s)" if res["violations"] else ""
            print(f"  [{tag}] {ch}{extra}{(' - ' + res['error']) if 'error' in res else ''}")
            for v in res["violations"][:6]:
                print(f"         - [{v['rule']}] {v['detail']}")
            if (staging / "approved" / f"{ch}.md").exists():
                print(f"         note: approved/{ch}.md exists and was NOT touched; new draft is in drafts/")

    ok_channels = [c for c, r in report["channels"].items() if r["status"] == "ok"]
    if ok_channels and not args.no_critic:
        drafts_md = {c: (drafts_dir / f"{c}.md").read_text(encoding="utf-8") for c in ok_channels if (drafts_dir / f"{c}.md").is_file()}
        try:
            report["critic"] = run_critic(caller, args.critic_model or args.model, brief, drafts_md, prompts)
            print(f"[CRITIC] {report['critic']['verdict']} ({len(report['critic']['verified_findings'])} verified finding(s), "
                  f"{len(report['critic']['unverified_findings_ignored'])} ignored: quote not found in draft)")
            for f in report["critic"]["verified_findings"]:
                print(f"         - {f['severity']:6} {f['channel']}: [{f['rule']}] {f['reason']}")
        except Exception as e:
            report["critic"] = {"verdict": "ERROR", "error": f"{type(e).__name__}: {e}"}
            print(f"[CRITIC] ERROR {e}", file=sys.stderr)

    checks.write_json_atomic(report_path, report)
    bad = [c for c, r in report["channels"].items() if r["status"] != "ok"]
    critic_bad = report.get("critic", {}).get("verdict") in ("FAIL", "ERROR")
    print(f"[DONE] {len(report['channels']) - len(bad)} ok, {len(bad)} need attention; report: {report_path.name}")
    return 1 if bad or critic_bad else 0


if __name__ == "__main__":
    sys.exit(main())
