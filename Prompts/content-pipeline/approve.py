#!/usr/bin/env python3
"""Stage 3: the human approval gate (stdlib only).

    python approve.py staging/<drop_id> --init                # copy drafts/ -> approved/ (never overwrites your edits)
    python approve.py staging/<drop_id> linkedin x_thread     # re-lint your edited file(s), then stamp them approved
    python approve.py staging/<drop_id>                       # stamp every enabled channel

You edit files in approved/. Stage 2 never touches that folder. Approval re-runs the mechanical checks on the
text you actually edited (length, foreign URLs, banned phrases), records a hash and how much you changed the draft,
and appends the final text to corpus/<channel>.jsonl so future drafts can borrow your voice.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
import tomllib
from datetime import date, timedelta
from pathlib import Path

import checks

HERE = Path(__file__).resolve().parent
FILE_FOR = {"x_thread": "x_thread.md", "bluesky": "bluesky.md", "linkedin": "linkedin.md", "substack": "substack.md",
            "hacker_news": "hacker_news.md", "reddit": "reddit.md"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Stage 3: approve edited drafts.")
    ap.add_argument("staging", type=Path)
    ap.add_argument("channels", nargs="*")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--force", action="store_true", help="stamp even if lint violations or a stale brief are reported")
    args = ap.parse_args(argv)

    staging = args.staging.resolve()
    brief = checks.load_json(staging / "brief.json")
    if not brief:
        print(f"[ERROR] {staging / 'brief.json'} not found", file=sys.stderr)
        return 2
    cfg = tomllib.loads((HERE / "channels.toml").read_text(encoding="utf-8"))
    drafts, approved = staging / "drafts", staging / "approved"
    enabled = [c for c in FILE_FOR if c in brief["channels"]]
    chans = args.channels or enabled
    bad = [c for c in chans if c not in enabled]
    if bad:
        print(f"[ERROR] not enabled for this drop: {bad}", file=sys.stderr)
        return 2

    if args.init:
        approved.mkdir(exist_ok=True)
        for c in chans:
            src, dst = drafts / FILE_FOR[c], approved / FILE_FOR[c]
            if not src.is_file():
                print(f"  [SKIP] no draft for {c}")
            elif dst.exists():
                print(f"  [KEEP] approved/{dst.name} already exists (not overwritten)")
            else:
                dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
                print(f"  [COPY] drafts/{src.name} -> approved/{dst.name}  (edit this one)")
        return 0

    report = checks.load_json(staging / "report.json", {}) or {}
    cur_sha = checks.sha256_bytes((staging / "brief.json").read_bytes())
    if report.get("brief_sha256") and report["brief_sha256"] != cur_sha and not args.force:
        print("[ERROR] brief.json changed after these drafts were generated; re-run fanout_agents.py (or --force)", file=sys.stderr)
        return 1

    failures = 0
    for c in chans:
        final_path = approved / FILE_FOR[c]
        if not final_path.is_file():
            print(f"  [MISSING] approved/{final_path.name}: run with --init, edit it, then approve", file=sys.stderr)
            failures += 1
            continue
        text = final_path.read_text(encoding="utf-8")
        problems = checks.lint_final(c, text, brief, cfg)
        if problems and not args.force:
            print(f"  [BLOCKED] {c}:", file=sys.stderr)
            for p in problems:
                print(f"            - [{p['rule']}] {p['detail']}", file=sys.stderr)
            failures += 1
            continue
        draft_path = drafts / FILE_FOR[c]
        draft_text = draft_path.read_text(encoding="utf-8") if draft_path.is_file() else ""
        changed = round(1 - difflib.SequenceMatcher(None, draft_text, text).ratio(), 3) if draft_text else None
        sha = checks.sha256_text(text)

        def mut(st: dict, c: str = c, sha: str = sha, changed: float | None = changed) -> None:
            st["channels"].setdefault(c, {}).update({"state": "approved", "approved_sha256": sha, "approved_at": checks.utc_now(), "edit_ratio": changed})
            st["history"].append({"at": checks.utc_now(), "event": f"{c}:approved"})

        checks.update_status(staging, mut)
        corpus = Path(os.environ.get("PIPELINE_CORPUS_DIR", HERE / "corpus"))
        corpus.mkdir(exist_ok=True)
        with (corpus / f"{c}.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"drop_id": brief["drop"]["drop_id"], "text": text[:2000]}, ensure_ascii=False) + "\n")
        print(f"  [APPROVED] {c}  (changed {changed:.0%} of the draft)" if changed is not None else f"  [APPROVED] {c}")

    st = checks.load_json(staging / "status.json", {}) or {}
    if all(st.get("channels", {}).get(c, {}).get("state") == "approved" for c in enabled):
        checks.update_status(staging, lambda s: s.update({"state": "approved"}))
        results = staging / "results.yaml"
        if not results.exists():
            when = date.fromisoformat(brief["drop"]["publish_date"]) + timedelta(days=2)
            body = [f"drop_id: {brief['drop']['drop_id']}", f'collect_on: "{when.isoformat()}"   # fill in 48h after publishing', "channels:"]
            for c in enabled:
                body.append(f"  {c}: {{posted_url: null, reach_or_points: null, comments: null, clicks: null}}")
            results.write_text("\n".join(body) + "\n", encoding="utf-8")
            print(f"[INFO] wrote {results.name} template")
        print("[DONE] all enabled channels approved")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
