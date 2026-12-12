"""Tests for the hand-run chain tools: chain/lint.py and chain/verify_proposal.py."""
import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CHAIN = ROOT / "chain"
EX = CHAIN / "example"
sys.path.insert(0, str(CHAIN))
sys.path.insert(0, str(ROOT))
import lint  # noqa: E402
import verify_proposal as vp  # noqa: E402


def run(mod, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod.main(argv)
    return code, out.getvalue() + err.getvalue()


class TestVerifyProposal(unittest.TestCase):
    def setUp(self):
        self.src = (EX / "README.md").read_text()
        self.facts = json.loads((EX / "facts.json").read_text())
        self.good = yaml.safe_load((EX / "proposal.good.yaml").read_text())

    def v(self, prop, src=None):
        return vp.verify(prop, [src or self.src], self.facts)

    def test_good_proposal_clean_and_reports_gap(self):
        fails, warns, gaps = self.v(self.good)
        self.assertEqual(fails, [])
        self.assertIn("anti_pattern", gaps)
        self.assertNotIn("pattern", gaps)  # n/a is not a gap

    def test_invented_quote_fails(self):
        p = copy.deepcopy(self.good)
        p["known_limits"][0]["quote"] = "Notes sync between devices through a server."
        fails, _, _ = self.v(p)
        self.assertTrue(any("known_limits[1]" in f and "not found" in f for f in fails))

    def test_hand_typed_number_fails_but_quoted_number_ok(self):
        p = copy.deepcopy(self.good)
        p["core_thesis"]["text"] = "A notes app in 3 KiB with no build step."
        fails, _, _ = self.v(p)
        self.assertTrue(any("number '3'" in f for f in fails))

    def test_unknown_facts_key_fails(self):
        p = copy.deepcopy(self.good)
        p["hooks"][0]["facts"] = ["bundle.nope"]
        fails, _, _ = self.v(p)
        self.assertTrue(any("bundle.nope" in f for f in fails))

    def test_missing_field_not_listed_fails(self):
        p = copy.deepcopy(self.good)
        del p["non_goals"]
        fails, _, _ = self.v(p)
        self.assertTrue(any(f.startswith("non_goals: missing") for f in fails))

    def test_hedge_dropped_warns(self):
        p = copy.deepcopy(self.good)
        p["known_limits"][1]["text"] = "Search is slow with very many notes."
        _, warns, _ = self.v(p)
        self.assertTrue(any("hedges" in w for w in warns))

    def test_quote_survives_pdf_hyphenation_and_curly_quotes(self):
        pdf = "The system is intro-\nduced here and it’s “stable”."
        self.assertIn(vp.norm_quote("introduced here and it's \"stable\"."), vp.norm_quote(pdf))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.yaml"
            p = copy.deepcopy(self.good)
            p["core_thesis"]["quote"] = "nothing like this anywhere"
            bad.write_text(yaml.safe_dump(p))
            self.assertEqual(run(vp, [str(EX / "proposal.good.yaml"), "--source", str(EX / "README.md"), "--facts", str(EX / "facts.json")])[0], 0)
            self.assertEqual(run(vp, [str(bad), "--source", str(EX / "README.md")])[0], 1)
            self.assertEqual(run(vp, [str(bad), "--source", str(Path(d) / "missing.md")])[0], 2)


class TestLint(unittest.TestCase):
    def lint(self, channel, text, extra=None):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "draft.md"
            f.write_text(text)
            return run(lint, [channel, str(f), "--facts", str(EX / "facts.json"), "--source", str(EX / "README.md")] + (extra or []))

    def test_clean_x_thread(self):
        text = "1/2 One HTML file, one script, {{bundle.code_gz}} gzipped. {{links.live_url}}\n---\n2/2 Notes stay in `localStorage`; no sync."
        code, out = self.lint("x_thread", text)
        self.assertEqual(code, 0, out)

    def test_x_defects(self):
        text = ("Built in 3 files, 100% faster! #webdev game-changer https://example.test/tiny_notes/ "
                "and see `window.invented()` plus {{bundle.nope}}\n---\n" + "x" * 300)
        code, out = self.lint("x_thread", text)
        self.assertEqual(code, 1)
        for rule in ("unplaced_number", "literal_url", "hashtags", "banned_phrase", "unverified_code",
                     "unknown_placeholder", "length_x"):
            self.assertIn(rule, out)

    def test_hn_title_over_limit(self):
        long = "Show HN: " + "a" * 75
        code, out = self.lint("hacker_news", f"{long}\n- a\n- b\n- c\n- d\n")
        self.assertEqual(code, 1)
        self.assertIn("no_valid_title", out)

    def test_hn_clean(self):
        code, out = self.lint("hacker_news", "Show HN: A one-file notes app, no build step\n- what it is\n- constraint\n- leaves out\n- feedback wanted\n")
        self.assertEqual(code, 0, out)

    def test_linkedin_opener_and_question(self):
        text = "I'm thrilled to announce a notes app. " + "It stores data in the browser. " * 30
        code, out = self.lint("linkedin", text)
        self.assertEqual(code, 1)
        self.assertIn("forbidden_opener", out)
        self.assertIn("must_end_with_question", out)

    def test_unknown_channel_and_bad_facts(self):
        self.assertEqual(self.lint("tiktok", "hi")[0], 2)


class TestChainFixes(unittest.TestCase):
    def test_na_list_item_is_not_flagged(self):
        good = yaml.safe_load((EX / "proposal.good.yaml").read_text())
        good["demo_steps"] = [{"status": "n/a"}]
        fails, _, _ = vp.verify(good, [(EX / "README.md").read_text()], json.loads((EX / "facts.json").read_text()))
        self.assertEqual(fails, [])

    def _lint(self, channel, text, extra=None):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "d.md"
            f.write_text(text)
            return run(lint, [channel, str(f), "--facts", str(EX / "facts.json"), "--source", str(EX / "README.md")] + (extra or []))

    def test_render_fills_placeholders_only_when_clean(self):
        code, out = self._lint("x_thread", "One script, {{bundle.code_gz}} gzipped. {{links.live_url}}", ["--render"])
        self.assertEqual(code, 0, out)
        self.assertIn("1/1 One script, 3.1 KiB gzipped. https://example.test/tiny_notes/", out)
        code, out = self._lint("x_thread", "Built in 3 files {{links.live_url}}", ["--render"])
        self.assertEqual(code, 1)
        self.assertIn("render skipped", out)

    def _substack(self, sections=4, words=20):
        body = " ".join(["word"] * words)
        parts = "\n\n".join(f"## S{i}\n\n{body}" for i in range(sections))
        return f"# Title\n*Sub*\n\n{parts}\n"

    def test_substack_sections_and_words(self):
        self.assertEqual(self._lint("substack", self._substack(), ["--substack-mode", "outline"])[0], 0)
        code, out = self._lint("substack", self._substack(sections=3), ["--substack-mode", "outline"])
        self.assertIn("section_count", out)
        code, out = self._lint("substack", self._substack(words=200), ["--substack-mode", "outline"])
        self.assertIn("word_count", out)
        code, out = self._lint("substack", self._substack(words=20), ["--substack-mode", "full"])
        self.assertIn("word_count", out)

    def test_substack_pull_quote_must_be_verbatim(self):
        text = self._substack() + "\n> The browser is already a framework.\n"
        code, out = self._lint("substack", text, ["--substack-mode", "outline"])
        self.assertIn("quote_not_verbatim", out)
        ok = self._substack() + "\n> There is no build step.\n"
        self.assertEqual(self._lint("substack", ok, ["--substack-mode", "outline"])[0], 0)

    def test_list_field_marked_na_as_dict(self):
        good = yaml.safe_load((EX / "proposal.good.yaml").read_text())
        good["demo_steps"] = {"status": "n/a"}
        fails, _, gaps = vp.verify(good, [(EX / "README.md").read_text()], json.loads((EX / "facts.json").read_text()))
        self.assertEqual(fails, [])
        self.assertNotIn("demo_steps", gaps)
        good["demo_steps"] = {"text": "x"}
        fails, _, _ = vp.verify(good, [(EX / "README.md").read_text()], {})
        self.assertTrue(any("must be a list" in f for f in fails))

    def test_x_prefix_width_is_counted_before_render(self):
        link = " {{links.live_url}}"
        body = "a" * 253 + link          # 253 + 1 + 23 (link) = 277 -> 281 with "1/1 "
        self.assertEqual(self._lint("x_thread", body)[0], 1)
        body = "a" * 252 + link          # 280 with the prefix
        self.assertEqual(self._lint("x_thread", body)[0], 0)

    def test_bold_line_is_not_a_subtitle(self):
        parts = "\n\n".join(f"## S{i}\n\nword word" for i in range(4))
        text = f"# T\n**Bold line**\n\n{parts}\n"
        self.assertEqual(lint.parse_draft("substack", text)["subtitle"], "")


if __name__ == "__main__":
    unittest.main()
