import contextlib
import copy
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import fixtures  # noqa: F401
import approve
import checks
import fanout_agents as fa
from fixtures import CLEAN, FakeClient, make_brief
from google.genai import errors as genai_errors


def err(code):
    cls = genai_errors.ServerError if code >= 500 else genai_errors.ClientError
    return cls(code, {"error": {"message": f"http {code}", "status": "X"}})


def clean_script(override=None):
    s = {
        fa.XThread: [CLEAN["x_thread"]], fa.LinkedIn: [CLEAN["linkedin"]],
        fa.HackerNews: [CLEAN["hacker_news"]], fa.Reddit: [CLEAN["reddit"]],
        fa.CriticReport: [{"findings": []}],
    }
    s.update(override or {})
    return s


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        os.environ["PIPELINE_CORPUS_DIR"] = str(self.tmp / "corpus")
        brief, rep, *_ = make_brief(self.tmp / "src")
        assert brief is not None, rep.errors
        self.brief = brief
        self.staging = self.tmp / "staging"
        checks.write_json_atomic(self.staging / "brief.json", brief)
        self.brief_path = self.staging / "brief.json"
        self.sleeps: list[float] = []

    def tearDown(self):
        os.environ.pop("PIPELINE_CORPUS_DIR", None)
        self._t.cleanup()

    def run_stage2(self, script, *extra):
        client = FakeClient(script)
        out, err_ = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err_):
            code = fa.main([str(self.brief_path), *extra], client=client, sleep=self.sleeps.append)
        self.client, self.out = client, out.getvalue() + err_.getvalue()
        return code

    def report(self):
        return checks.load_json(self.staging / "report.json")


class HappyPath(Base):
    def test_all_channels_ok(self):
        code = self.run_stage2(clean_script())
        self.assertEqual(code, 0, self.out)
        rep = self.report()
        self.assertEqual({c: r["status"] for c, r in rep["channels"].items()},
                         {"x_thread": "ok", "linkedin": "ok", "hacker_news": "ok", "reddit": "ok"})
        self.assertEqual(rep["critic"]["verdict"], "PASS")
        d = self.staging / "drafts"
        for name in ("x_thread.md", "bluesky.md", "linkedin.md", "hacker_news.md", "reddit.md", "x_thread.json"):
            self.assertTrue((d / name).is_file(), name)
        text = (d / "x_thread.md").read_text(encoding="utf-8")
        self.assertIn("1/4 A 2-skin offline notepad", text)  # placeholders rendered by Python
        self.assertNotIn("{{", text)
        self.assertIn("https://jivejong.github.io/JiveRepo/Websites/vintage_editor/", text)
        self.assertEqual(checks.load_json(self.staging / "status.json")["channels"]["linkedin"]["state"], "drafted")
        log = (self.staging / "run.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(log), 5)  # 4 agents + critic; one telemetry line each
        self.assertIn("total_tokens", json.loads(log[0]))

    def test_least_privilege_context(self):
        self.run_stage2(clean_script())
        by_schema = {c["schema"]: c["contents"] for c in self.client.models.calls}
        self.assertNotIn("source_context", by_schema[fa.XThread])
        self.assertIn("source_context", by_schema[fa.LinkedIn])
        self.assertNotIn("measured_files", by_schema[fa.LinkedIn])  # bulky artifacts never reach agents

    def test_dry_run_makes_no_calls(self):
        self.assertEqual(self.run_stage2({}, "--dry-run"), 0)
        self.assertEqual(self.client.models.calls, [])
        self.assertIn("[DRY] linkedin", self.out)


class Repair(Base):
    def test_violation_is_fed_back_once_and_fixed(self):
        bad = {"posts": ["Only 15 KB gzipped. {{links.live_url}}"]}
        code = self.run_stage2(clean_script({fa.XThread: [bad, CLEAN["x_thread"]]}))
        self.assertEqual(code, 0, self.out)
        x_calls = [c for c in self.client.models.calls if c["schema"] is fa.XThread]
        self.assertEqual(len(x_calls), 2)
        self.assertIn("<violations>", x_calls[1]["contents"])
        self.assertIn("unplaced_number", x_calls[1]["contents"])
        self.assertEqual(len(self.report()["channels"]["x_thread"]["attempts"]), 2)

    def test_gives_up_after_max_repairs_and_flags_human(self):
        bad = {"posts": ["Only 15 KB. {{links.live_url}}"]}
        code = self.run_stage2(clean_script({fa.XThread: [bad] * 3}))
        self.assertEqual(code, 1)
        r = self.report()["channels"]["x_thread"]
        self.assertEqual(r["status"], "needs_human")
        self.assertEqual(len(r["attempts"]), 3)
        self.assertTrue(r["violations"])
        self.assertEqual(self.report()["channels"]["linkedin"]["status"], "ok")  # others unaffected

    def test_empty_and_truncated_responses_are_not_silent_drafts(self):
        script = clean_script({fa.LinkedIn: [("", "STOP"), ('{"post":"x', "MAX_TOKENS"), CLEAN["linkedin"]]})
        self.assertEqual(self.run_stage2(script), 0, self.out)
        self.assertEqual(len(self.report()["channels"]["linkedin"]["attempts"]), 3)

    def test_schema_violation_is_repaired(self):
        script = clean_script({fa.LinkedIn: [('{"wrong": 1}', "STOP"), CLEAN["linkedin"]]})
        self.assertEqual(self.run_stage2(script), 0, self.out)


class Isolation(Base):
    def test_one_channel_raising_does_not_discard_the_others(self):
        code = self.run_stage2(clean_script({fa.LinkedIn: [err(400)]}))
        self.assertEqual(code, 1)
        rep = self.report()["channels"]
        self.assertEqual(rep["linkedin"]["status"], "error")
        self.assertIn("ClientError", rep["linkedin"]["error"])
        for ch in ("x_thread", "hacker_news", "reddit"):
            self.assertEqual(rep[ch]["status"], "ok")
            self.assertTrue((self.staging / "drafts" / f"{ch}.md").is_file())
        self.assertEqual(checks.load_json(self.staging / "status.json")["channels"]["linkedin"]["state"], "error")

    def test_transient_error_retried_with_backoff(self):
        code = self.run_stage2(clean_script({fa.HackerNews: [err(503), err(429), CLEAN["hacker_news"]]}))
        self.assertEqual(code, 0, self.out)
        self.assertEqual(len(self.sleeps), 2)
        self.assertGreater(self.sleeps[1], self.sleeps[0])

    def test_permanent_error_not_retried(self):
        self.run_stage2(clean_script({fa.HackerNews: [err(400)]}))
        self.assertEqual(self.sleeps, [])

    def test_only_flag_preserves_other_channels_in_report(self):
        self.run_stage2(clean_script())
        code = self.run_stage2({fa.LinkedIn: [CLEAN["linkedin"]], fa.CriticReport: [{"findings": []}]}, "--only", "linkedin")
        self.assertEqual(code, 0, self.out)
        self.assertEqual(set(self.report()["channels"]), {"x_thread", "linkedin", "hacker_news", "reddit"})
        self.assertEqual(len([c for c in self.client.models.calls if c["schema"] is fa.LinkedIn]), 1)

    def test_approved_files_are_never_touched(self):
        self.run_stage2(clean_script())
        with contextlib.redirect_stdout(io.StringIO()):
            approve.main([str(self.staging), "--init"])
        mine = self.staging / "approved" / "linkedin.md"
        mine.write_text("MY HAND EDITS", encoding="utf-8")
        self.run_stage2({fa.LinkedIn: [CLEAN["linkedin"]], fa.CriticReport: [{"findings": []}]}, "--only", "linkedin")
        self.assertEqual(mine.read_text(encoding="utf-8"), "MY HAND EDITS")
        self.assertIn("NOT touched", self.out)


class Critic(Base):
    def quote(self):
        return "Where would you draw the line between a utility and an application"

    def finding(self, severity, quote=None):
        return {"findings": [{"channel": "linkedin", "severity": severity, "rule": "overclaim", "quote": quote or self.quote(), "reason": "r"}]}

    def test_fabricated_quote_is_ignored(self):
        code = self.run_stage2(clean_script({fa.CriticReport: [self.finding("high", "text that is nowhere in the draft")]}))
        c = self.report()["critic"]
        self.assertEqual(c["verdict"], "PASS")
        self.assertEqual(len(c["unverified_findings_ignored"]), 1)
        self.assertEqual(code, 0)

    def test_verified_high_fails_and_python_decides_verdict(self):
        code = self.run_stage2(clean_script({fa.CriticReport: [self.finding("high")]}))
        self.assertEqual(self.report()["critic"]["verdict"], "FAIL")
        self.assertEqual(code, 1)

    def test_medium_warns_without_failing(self):
        code = self.run_stage2(clean_script({fa.CriticReport: [self.finding("medium")]}))
        self.assertEqual(self.report()["critic"]["verdict"], "WARN")
        self.assertEqual(code, 0)

    def test_critic_error_is_reported_not_swallowed(self):
        code = self.run_stage2(clean_script({fa.CriticReport: [err(400)]}))
        self.assertEqual(self.report()["critic"]["verdict"], "ERROR")
        self.assertEqual(code, 1)

    def test_critic_skips_channels_that_failed_validation(self):
        bad = {"posts": ["Only 15 KB. {{links.live_url}}"]}
        self.run_stage2(clean_script({fa.XThread: [bad] * 3}))
        critic_call = [c for c in self.client.models.calls if c["schema"] is fa.CriticReport][0]
        self.assertNotIn('channel="x_thread"', critic_call["contents"])
        self.assertIn('channel="linkedin"', critic_call["contents"])


class Approval(Base):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.run_stage2(clean_script()), 0, self.out)

    def approve(self, *args):
        out, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(e):
            code = approve.main([str(self.staging), *args])
        return code, out.getvalue() + e.getvalue()

    def test_init_does_not_overwrite(self):
        self.approve("--init")
        p = self.staging / "approved" / "x_thread.md"
        p.write_text("edited", encoding="utf-8")
        self.approve("--init")
        self.assertEqual(p.read_text(encoding="utf-8"), "edited")

    def test_edit_that_breaks_limits_is_blocked_then_fixed(self):
        self.approve("--init")
        p = self.staging / "approved" / "x_thread.md"
        good = p.read_text(encoding="utf-8")
        p.write_text(good.replace("No build step.", "No build step, " + "and a very long digression " * 12), encoding="utf-8")
        code, out = self.approve("x_thread")
        self.assertEqual(code, 1)
        self.assertIn("length_x", out)
        self.assertNotEqual(checks.load_json(self.staging / "status.json")["channels"]["x_thread"]["state"], "approved")
        p.write_text(good.replace("No build step.", "No build step at all."), encoding="utf-8")
        code, out = self.approve("x_thread")
        self.assertEqual(code, 0, out)
        st = checks.load_json(self.staging / "status.json")["channels"]["x_thread"]
        self.assertEqual(st["state"], "approved")
        self.assertGreater(st["edit_ratio"], 0)

    def test_all_approved_writes_results_template_and_corpus(self):
        self.approve("--init")
        code, out = self.approve("x_thread", "bluesky", "linkedin", "hacker_news", "reddit")
        self.assertEqual(code, 0, out)
        self.assertEqual(checks.load_json(self.staging / "status.json")["state"], "approved")
        results = (self.staging / "results.yaml").read_text(encoding="utf-8")
        self.assertIn('collect_on: "2027-04-08"', results)
        rows = (self.tmp / "corpus" / "linkedin.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(json.loads(rows[0])["drop_id"], "2027-04-w1-vintage-editor")
        # next run borrows the approved voice as a style example
        self.run_stage2({fa.LinkedIn: [CLEAN["linkedin"]], fa.CriticReport: [{"findings": []}]}, "--only", "linkedin")
        call = [c for c in self.client.models.calls if c["schema"] is fa.LinkedIn][0]
        self.assertIn("<voice_examples", call["contents"])

    def test_stale_brief_blocks_approval(self):
        self.approve("--init")
        b = checks.load_json(self.brief_path)
        b["facts"]["bundle.code_gz"] = "99.9 KiB"
        checks.write_json_atomic(self.brief_path, b)
        code, out = self.approve("linkedin")
        self.assertEqual(code, 1)
        self.assertIn("brief.json changed", out)


if __name__ == "__main__":
    unittest.main()
