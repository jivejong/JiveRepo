#!/usr/bin/env python3
"""Hand-run lint: check one pasted draft against the same mechanical rules the pipeline enforces.

    python chain/lint.py x_thread draft.md --facts facts.json [--source README.md ...]

Channels with full checks: x_thread (add --mirror-bluesky), linkedin, hacker_news,
substack (add --substack-mode outline|full).
Add --render to print the final copy with {{placeholders}} filled in (only when the draft is clean).
Any other channel name in channels.toml gets the generic text checks only.

Draft formats (plain text, as you would paste it):
  x_thread     posts separated by a line containing only ---  (a leading "1/5 " is ignored)
  linkedin     the post body
  hacker_news  lines starting "Show HN:" are title candidates, lines starting "- " are the comment outline
  substack     "# Title", then "*subtitle*", then four "## Heading" sections; "> quote" lines are pull quotes

facts.json:
  {"drop_id": "...", "pillar_type": "vanilla_web_app",
   "facts": {"bundle.code_gz": "15.2 KiB", ...},          # the ONLY source of numbers
   "links": {"live_url": "...", "github_url": "...", "doi_url": "..."},
   "allowed_literals": ["gemini-3.1-flash-lite"],          # digit-bearing tokens you permit
   "demo_steps": ["open the page", "..."]}                 # optional

Exit code: 0 clean, 1 violations, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import checks  # noqa: E402


def build_brief(spec: dict, sources: list[Path], channel: str, max_posts: int, mirror: bool, mode: str = "outline") -> dict:
    facts = dict(spec.get("facts", {}))
    links = {k: v for k, v in spec.get("links", {}).items() if v}
    for k, v in links.items():
        facts.setdefault(f"links.{k}", v)
    texts = [{"text": p.read_text(encoding="utf-8", errors="replace")} for p in sources]
    channels = {channel: {"max_posts": max_posts, "include_demo_script": False, "draft_mode": mode}}
    if mirror:
        channels["bluesky"] = {}
    return {
        "drop": {"drop_id": spec.get("drop_id", "hand-run"), "pillar_type": spec.get("pillar_type", "")},
        "links": links,
        "facts": facts,
        "allowed_literals": list(spec.get("allowed_literals", [])),
        "channels": channels,
        "attested": {"demo_steps": spec.get("demo_steps", [])},
        "verified": {},
        "source_context": {"entry_files": {f"src{i}": t for i, t in enumerate(texts)}},
        "artifacts": {"tree": []},
    }


def parse_draft(channel: str, text: str) -> dict:
    if channel == "x_thread":
        chunks = [c.strip() for c in re.split(r"(?m)^\s*---\s*$", text)]
        return {"posts": [re.sub(r"^\d+/\d+\s+", "", c) for c in chunks if c]}
    if channel == "linkedin":
        return {"post": text}
    if channel == "hacker_news":
        titles, bullets = [], []
        for ln in text.splitlines():
            s = ln.strip()
            if s.lower().startswith("show hn:"):
                titles.append(s[len("show hn:"):].strip())
            elif s.startswith("- "):
                bullets.append(s[2:].strip())
        return {"title_candidates": titles, "comment_outline": bullets}
    if channel == "substack":
        title = re.search(r"(?m)^#\s+(.+)$", text)
        sub = re.search(r"(?m)^\*([^*]+)\*\s*$", text)
        quotes = [m.strip() for m in re.findall(r"(?m)^>\s*(.+)$", text)]
        body = re.sub(r"(?m)^>\s*.+$", "", text)
        parts = re.split(r"(?m)^##\s+(.+)$", body)
        sections = [{"heading": parts[i].strip(), "body_markdown": parts[i + 1].strip()} for i in range(1, len(parts) - 1, 2)]
        return {"title": title.group(1).strip() if title else "", "subtitle": sub.group(1).strip() if sub else "",
                "sections": sections, "pull_quotes": quotes}
    return {}


def render_final(channel: str, text: str, brief: dict) -> str:
    """Final copy with {{placeholders}} replaced. Only called when the draft passed every check."""
    if channel == "x_thread":
        posts = parse_draft(channel, text)["posts"]
        n = len(posts)
        return "\n\n---\n\n".join(f"{i}/{n} " + checks.render(p, brief["facts"])[0] for i, p in enumerate(posts, 1))
    return checks.render(text, brief["facts"])[0]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel")
    ap.add_argument("draft", type=Path)
    ap.add_argument("--facts", type=Path, required=True)
    ap.add_argument("--source", type=Path, action="append", default=[], help="file(s) any backticked code may be quoted from")
    ap.add_argument("--max-posts", type=int, default=5)
    ap.add_argument("--render", action="store_true", help="print the final copy with placeholders filled in (clean drafts only)")
    ap.add_argument("--substack-mode", choices=["outline", "full"], default="outline")
    ap.add_argument("--mirror-bluesky", action="store_true", help="also require every X post to fit Bluesky's limit")
    args = ap.parse_args(argv)

    try:
        cfg = tomllib.loads((HERE.parent / "channels.toml").read_text(encoding="utf-8"))
        spec = json.loads(args.facts.read_text(encoding="utf-8"))
        text = args.draft.read_text(encoding="utf-8")
        for s in args.source:
            if not s.is_file():
                raise FileNotFoundError(f"--source not found: {s}")
    except (OSError, ValueError) as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    if args.channel not in cfg or args.channel == "global":
        print(f"[ERROR] unknown channel '{args.channel}'. Known: {sorted(k for k in cfg if k != 'global')}", file=sys.stderr)
        return 2

    brief = build_brief(spec, args.source, args.channel, args.max_posts, args.mirror_bluesky, args.substack_mode)
    if args.channel in ("x_thread", "linkedin", "hacker_news", "substack"):
        _, violations = checks.validate_channel(args.channel, parse_draft(args.channel, text), brief, cfg)
    else:
        vz = checks._Validator(brief, cfg)
        vz.text(args.channel, text, cfg[args.channel])
        violations = vz.out

    if not violations:
        print(f"[OK] {args.channel}: no mechanical violations")
        if args.render:
            print("\n" + "-" * 60 + "\n" + render_final(args.channel, text, brief))
        return 0
    for v in violations:
        print(f"[FAIL] {v['rule']}: {v['detail']}")
    print(f"\n{len(violations)} violation(s). Fix these, or edit the facts/links if the facts are what is wrong.")
    if args.render:
        print("[render skipped: fix the violations first]")
    return 1


if __name__ == "__main__":
    sys.exit(main())
