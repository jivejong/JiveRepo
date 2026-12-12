#!/usr/bin/env python3
"""Check a model-written proposal.yaml against its sources. No LLM, stdlib + pyyaml.

    python chain/verify_proposal.py proposal.yaml --source README.md [--source src/main.js ...] [--facts facts.json]

Every claim must carry a verbatim quote from a --source file (or cite measured facts).
A claim whose quote is not in the sources fails. Fields the model marked not_stated
are listed as gaps: usually the right fix is to write that thing into the artifact.

Exit code: 0 clean, 1 failures, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import checks  # noqa: E402

SINGLE = ["core_thesis", "anti_pattern", "pattern", "deterministic_boundary"]
LISTS = ["known_limits", "non_goals", "demo_steps", "hooks"]
HEDGES = ["suggests", "suggest", "may", "might", "could", "appears", "preliminary", "in our experiments",
          "in this study", "limited", "small sample", "not tested", "untested", "tentatively", "likely"]
_DASH = dict.fromkeys(map(ord, "‐‑‒–—−"), "-")
_QUOTE = {ord("‘"): "'", ord("’"): "'", ord("“"): '"', ord("”"): '"'}


def norm_quote(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).replace("­", "")
    s = re.sub(r"-\s*\n\s*", "", s)          # PDF line-break hyphenation
    s = s.translate(_DASH).translate(_QUOTE)
    return re.sub(r"\s+", " ", s).strip()


def has_hedge(text: str) -> list[str]:
    t = text.lower()
    return [h for h in HEDGES if re.search(rf"(?<!\w){re.escape(h)}(?!\w)", t)]


def check_item(label: str, item, corpus: str, facts: dict, literals: list[str], out: list[str], warn: list[str]) -> None:
    if isinstance(item, dict) and item.get("status") in ("not_stated", "n/a"):
        return
    if not isinstance(item, dict) or not str(item.get("text", "")).strip():
        out.append(f"{label}: needs a 'text'")
        return
    text = str(item["text"])
    quote, keys = str(item.get("quote") or "").strip(), item.get("facts") or []
    if not quote and not keys:
        out.append(f"{label}: no quote and no facts cited")
    if quote:
        if not str(item.get("where", "")).strip():
            out.append(f"{label}: quote has no 'where' (file or section)")
        if norm_quote(quote) not in corpus:
            out.append(f"{label}: quote not found in sources: '{quote[:80]}'")
    for k in keys:
        if k not in facts:
            out.append(f"{label}: facts key '{k}' is not in facts.json")
    allowed = list(literals) + sorted(checks.digit_tokens(quote))
    for tok in checks.find_unplaced_numbers(text, allowed):
        out.append(f"{label}: number '{tok}' in text is neither a {{{{placeholder}}}} nor in the quote")
    if quote:
        dropped = [h for h in has_hedge(quote) if h not in text.lower()]
        if dropped and not has_hedge(text):
            warn.append(f"{label}: quote hedges ({', '.join(dropped)}) but the text states it flatly")


def verify(proposal: dict, sources: list[str], facts_spec: dict) -> tuple[list[str], list[str], list[str]]:
    corpus = norm_quote("\n".join(sources))
    facts = dict(facts_spec.get("facts", {}))
    literals = list(facts_spec.get("allowed_literals", []))
    fails: list[str] = []
    warns: list[str] = []
    stated_missing = set(proposal.get("not_stated") or [])
    gaps: list[str] = []
    for f in SINGLE:
        item = proposal.get(f)
        if isinstance(item, dict) and item.get("status") == "n/a":
            continue
        if item is None or (isinstance(item, dict) and item.get("status") == "not_stated"):
            gaps.append(f)
            if item is None and f not in stated_missing:
                fails.append(f"{f}: missing; give it or list it under not_stated")
            continue
        check_item(f, item, corpus, facts, literals, fails, warns)
    for f in LISTS:
        items = proposal.get(f)
        if isinstance(items, dict) and items.get("status") == "n/a":
            continue  # whole list marked not applicable (a model may emit a dict instead of a list)
        if isinstance(items, dict) and items.get("status") == "not_stated":
            items = []
        if isinstance(items, dict):
            fails.append(f"{f}: must be a list of items, or a single {{status: n/a}} / {{status: not_stated}}")
            continue
        if not items:
            gaps.append(f)
            if f not in stated_missing and items is None:
                fails.append(f"{f}: missing; give it or list it under not_stated")
            continue
        for i, item in enumerate(items, 1):
            check_item(f"{f}[{i}]", item, corpus, facts, literals, fails, warns)
    return fails, warns, sorted(set(gaps) | stated_missing)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proposal", type=Path)
    ap.add_argument("--source", type=Path, action="append", required=True)
    ap.add_argument("--facts", type=Path)
    args = ap.parse_args(argv)
    try:
        proposal = yaml.safe_load(args.proposal.read_text(encoding="utf-8")) or {}
        if not isinstance(proposal, dict):
            raise ValueError("proposal must be a YAML mapping")
        sources = [p.read_text(encoding="utf-8", errors="replace") for p in args.source]
        facts_spec = json.loads(args.facts.read_text(encoding="utf-8")) if args.facts else {}
    except (OSError, ValueError, yaml.YAMLError) as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    fails, warns, gaps = verify(proposal, sources, facts_spec)
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    if gaps:
        print(f"[GAPS] not supported by the sources (write it into the artifact, or leave it out of the drop): {', '.join(gaps)}")
    if not fails:
        print("[OK] every cited quote is present in the sources")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
