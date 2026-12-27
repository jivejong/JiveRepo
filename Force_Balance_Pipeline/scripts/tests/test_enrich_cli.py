"""Offline CLI characterization tests for enrich_planets.py and enrich_jedi.py (R-065). No API calls."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import enrich_common as ec  # noqa: E402
import enrich_jedi  # noqa: E402
import enrich_planets  # noqa: E402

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


def _seed_payload(kind):
    if kind == "jedi":
        rows = ec.read_csv(ec.SEEDS_DIR / "dim_jedi.csv")
        return {
            "jedi": [
                {
                    "jedi_id": r["jedi_id"],
                    "rank": r["rank"],
                    "primary_specialty": r["primary_specialty"],
                    "secondary_specialty": r["secondary_specialty"] or None,
                    "power_rating": int(r["power_rating"]),
                    "lightsaber_form": r["lightsaber_form"],
                    "notable_for": r["notable_for"],
                    "canon_confidence": float(r["canon_confidence"]),
                }
                for r in rows
            ]
        }
    rows = [r for r in ec.read_csv(ec.SEEDS_DIR / "dim_sector.csv") if r["is_unknown"] != "true"]
    return {
        "planets": [
            {
                "sector_id": r["sector_id"],
                "system_name": r["system_name"],
                "region": r["region"],
                "description": r["description"],
                "force_history": r["force_history"],
                **{k: float(r[k]) for k in enrich_planets.BOUNDS},
            }
            for r in rows
        ]
    }


def _fake_gemini_http_response(payload):
    body = {
        "candidates": [
            {
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps(payload)}]},
            }
        ],
        "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 20},
    }
    encoded = json.dumps(body).encode("utf-8")

    class _Response:
        status = 200

        def read(self):
            return encoded

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    return _Response()


def _invoke_main(module, argv, *, urlopen_side_effect):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__file__, *argv]), \
            mock.patch.dict(os.environ, {"GEMINI_API_KEY": "offline-test-key"}), \
            mock.patch("urllib.request.urlopen", side_effect=urlopen_side_effect), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = module.main()
    return rc, out.getvalue(), err.getvalue()


def _saved_raw_response(resp_dir):
    raw_files = [p for p in resp_dir.glob("*.json") if not p.name.endswith(".meta.json")]
    if len(raw_files) != 1:
        raise AssertionError(f"expected 1 raw response in {resp_dir}, found {raw_files}")
    return raw_files[0]


def _mutate_failing_gate(kind, payload):
    if kind == "jedi":
        for row in payload["jedi"]:
            row["primary_specialty"] = "combat"
        return payload
    for row in payload["planets"]:
        if row["sector_id"] == "mustafar":
            row["dark_baseline"] = 5.0
            row["dark_sigma"] = 0.4
    return payload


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

    def test_model_call_never_writes_seed_and_promote_writes_passing_response_r065(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cases = (
            (enrich_jedi, "jedi", "dim_jedi", 17, ()),
            (enrich_planets, "planets", "dim_sector", 60, ("--corrections", str(tmp / "no_corrections.csv"))),
        )
        for module, kind, seed_name, expected_rows, extra_args in cases:
            with self.subTest(script=kind):
                resp_dir, out_dir = tmp / f"{kind}_resp", tmp / f"{kind}_out"
                out_dir.mkdir()
                payload = _seed_payload(kind)
                rc, _, _ = _invoke_main(
                    module,
                    ["--thinking-level", "low", "--responses-dir", str(resp_dir), "--out-dir", str(out_dir), *extra_args],
                    urlopen_side_effect=lambda req, timeout=None, context=None, p=payload: _fake_gemini_http_response(p),
                )
                self.assertEqual(rc, 0)
                raw_path = _saved_raw_response(resp_dir)
                self.assertTrue(ec.meta_path_for(raw_path).is_file())
                self.assertEqual(list(out_dir.iterdir()), [])
                rc, _, _ = _invoke_main(
                    module,
                    ["--from-response", str(raw_path), "--write", "--out-dir", str(out_dir), *extra_args],
                    urlopen_side_effect=AssertionError("promote must not make network calls"),
                )
                self.assertEqual(rc, 0)
                seed_rows = ec.read_csv(out_dir / f"{seed_name}.csv")
                self.assertEqual(len(seed_rows), expected_rows)
                sidecar = json.loads((out_dir / f"{seed_name}.provenance.json").read_text(encoding="utf-8"))
                self.assertTrue(sidecar["review_gate"]["pass"])
                self.assertFalse(sidecar["accepted_failing_gate"])
                self.assertTrue((out_dir / "ENRICHMENT_PROVENANCE.md").is_file())

    def test_promote_refuses_failing_gate_without_writing_seed_r065(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cases = (
            (enrich_jedi, "jedi", ()),
            (enrich_planets, "planets", ("--corrections", str(tmp / "no_corrections.csv"))),
        )
        for module, kind, extra_args in cases:
            with self.subTest(script=kind):
                resp_dir, out_dir = tmp / f"{kind}_resp", tmp / f"{kind}_out"
                out_dir.mkdir()
                payload = _mutate_failing_gate(kind, _seed_payload(kind))
                rc, _, _ = _invoke_main(
                    module,
                    ["--thinking-level", "low", "--responses-dir", str(resp_dir), "--out-dir", str(out_dir), *extra_args],
                    urlopen_side_effect=lambda req, timeout=None, context=None, p=payload: _fake_gemini_http_response(p),
                )
                self.assertEqual(rc, 0)
                raw_path = _saved_raw_response(resp_dir)
                self.assertEqual(list(out_dir.iterdir()), [])
                with self.assertRaises(SystemExit) as ctx:
                    _invoke_main(
                        module,
                        ["--from-response", str(raw_path), "--write", "--out-dir", str(out_dir), *extra_args],
                        urlopen_side_effect=AssertionError("promote must not make network calls"),
                    )
                self.assertIn("review gate failed", str(ctx.exception))
                self.assertEqual(list(out_dir.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
