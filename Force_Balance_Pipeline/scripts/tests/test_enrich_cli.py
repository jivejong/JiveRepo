"""Offline CLI characterization tests for enrich_planets.py and enrich_jedi.py (R-065). No API calls."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLANETS = ROOT / "scripts" / "enrich_planets.py"
JEDI = ROOT / "scripts" / "enrich_jedi.py"


def _run(script, *args):
    return subprocess.run([sys.executable, str(script), *args], cwd=str(ROOT), capture_output=True, text=True, check=False)


def _write_response_pair(directory, name, *, prompt_version, ids_key):
    raw = directory / f"{name}.json"
    raw.write_text("{}", encoding="utf-8")
    meta = {
        "model": "gemini-3.1-flash-lite",
        "thinking_level": "low",
        "max_output_tokens": 1024,
        "prompt_version": prompt_version,
        "prompt_hash": "deadbeef0000",
        "requested_utc": "20260925T000000Z",
        "call": 1,
        "calls": 1,
        ids_key: [],
    }
    raw.with_name(f"{name}.meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return raw


class EnrichCliR065Tests(unittest.TestCase):
    def test_guard_refusals_exit_nonzero_r065(self):
        cases = (
            (PLANETS, ("--write",), "--write needs --from-response"),
            (PLANETS, ("--from-response", "x.json", "--write", "--trial"), "--write and --trial"),
            (PLANETS, ("--suggest-corrections",), "--suggest-corrections needs --from-response"),
            (JEDI, ("--write",), "--write needs --from-response"),
            (JEDI, ("--from-response", "x.json", "--write", "--trial"), "--write and --trial"),
        )
        for script, args, expected in cases:
            with self.subTest(script=script.name, args=args):
                res = _run(script, *args)
                self.assertNotEqual(res.returncode, 0)
                self.assertIn(expected, res.stderr)

    def test_print_prompts_runs_offline_r065(self):
        for script, schema_heading in ((PLANETS, "=== RESPONSE SCHEMA (first call) ==="), (JEDI, "=== RESPONSE SCHEMA ===")):
            with self.subTest(script=script.name):
                res = _run(script, "--print-prompts", "--thinking-level", "low")
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn("=== SYSTEM PROMPT ===", res.stdout)
                self.assertIn(schema_heading, res.stdout)

    def test_promote_refuses_mismatched_prompt_hash_r065(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        out_dir = tmp / "out"
        out_dir.mkdir()
        cases = (
            (PLANETS, "planets", "planets-v1", "sector_ids"),
            (JEDI, "jedi", "jedi-v2", "jedi_ids"),
        )
        for script, name, version, ids_key in cases:
            with self.subTest(script=script.name):
                raw = _write_response_pair(tmp, name, prompt_version=version, ids_key=ids_key)
                res = _run(script, "--from-response", str(raw), "--write", "--out-dir", str(out_dir))
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("does not match the current prompt", res.stderr)


if __name__ == "__main__":
    unittest.main()
