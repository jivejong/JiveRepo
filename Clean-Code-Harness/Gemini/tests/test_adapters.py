import json
import tempfile
import unittest
from pathlib import Path

from tests.fixtures import GEMINI_ROOT, init_repo, run_cli, write_files
from tests.test_gates import BASE, LOG_HDR

PROMPTS_ROOT = GEMINI_ROOT.parent / "prompts"


class TestAdapters(unittest.TestCase):
    def _hook(self, project: Path, event: str, payload: dict) -> dict:
        res = run_cli("--project", str(project), "hook", "--event", event, input_text=json.dumps(payload))
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_R007_no_prompt_duplication_and_hooks_config(self) -> None:
        hooks = json.loads((GEMINI_ROOT / ".agents" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        for event in ("PreInvocation", "PreToolUse", "SessionStart", "Stop", "PostInvocation"):
            cmds = [h["command"] for item in hooks[event] for h in item["hooks"]]
            self.assertTrue(any("harness hook" in c and "--prompt-dir" in c for c in cmds), event)
        markers = [
            "<build_agent", "<trim_review_agent", "<trim_execute_agent",
            "<followup_review_agent", "<followup_execute_agent", "<anti_bloat_baseline",
        ]
        for folder in ("harness", ".agents"):
            for fpath in (GEMINI_ROOT / folder).rglob("*"):
                if fpath.is_file() and fpath.suffix in (".py", ".json"):
                    text = fpath.read_text(encoding="utf-8")
                    for marker in markers:
                        self.assertNotIn(marker, text, f"{marker} in {fpath}")
        self.assertTrue((PROMPTS_ROOT / "04-build.md").is_file())

    def test_R001_R006_R007_R009_pre_tool_guards(self) -> None:
        files = {
            **{f"proj_a/{k}": v for k, v in BASE.items()},
            "proj_b/src/app.py": "b = 1\n",
            "prompts/04-build.md": "root prompt\n",
        }
        with tempfile.TemporaryDirectory() as td:
            mono = init_repo(Path(td), files)
            pa = mono / "proj_a"
            self.assertEqual(run_cli("--project", str(pa), "start", "4").returncode, 0)
            edit_cases = [
                ("edit_file", {"path": "SPEC.md"}, "deny", "SPEC.md"),
                ("write_file", {"file_path": "proj_b/src/app.py"}, "deny", "proj_b/src/app.py"),
                ("edit_file", {"path": str(mono / "prompts" / "04-build.md")}, "deny", "04-build.md"),
                ("edit_file", {"path": "src/app.py"}, "allow", ""),
            ]
            for tool, inp, decision, needle in edit_cases:
                with self.subTest(tool=tool, inp=inp):
                    out = self._hook(pa, "pre-tool", {"tool_name": tool, "tool_input": inp})
                    self.assertEqual(out["decision"], decision, out)
                    if needle:
                        self.assertIn(needle, out["reason"])
            shell_cases = [
                ("git commit --no-verify", "deny", "R-006"),
                ("git commit -n", "deny", "R-006"),
                ("git commit -an", "deny", "R-006"),
                ("git commit -S -n", "deny", "R-006"),
                ("git commit -u -n", "deny", "R-006"),
                ("git -c core.hooksPath=/dev/null commit", "deny", "R-006"),
                ('git commit -m "no-verify"', "allow", ""),
            ]
            for cmd, decision, needle in shell_cases:
                with self.subTest(cmd=cmd):
                    out = self._hook(pa, "pre-tool", {"tool_name": "run_command", "tool_input": {"CommandLine": cmd}})
                    self.assertEqual(out["decision"], decision, out)
                    if needle:
                        self.assertIn(needle, out["reason"])
            sf = pa / ".harness" / "state.json"
            for status, cmd in (
                ("APPROVAL_REQUIRED", "python -m harness approve T-001"),
                ("ESCALATED", "python -m harness reset"),
                ("HANDOFF_REQUIRED", "python -m harness new-session"),
            ):
                with self.subTest(status=status, cmd=cmd):
                    st = json.loads(sf.read_text(encoding="utf-8"))
                    st["status"] = status
                    sf.write_text(json.dumps(st), encoding="utf-8")
                    raw_before = sf.read_text(encoding="utf-8")
                    out = self._hook(pa, "pre-tool", {"tool_name": "run_command", "tool_input": {"CommandLine": cmd}})
                    self.assertEqual(out["decision"], "deny", out)
                    self.assertIn("R-009", out["reason"])
                    self.assertEqual(sf.read_text(encoding="utf-8"), raw_before)

    def test_R004_R007_stop_post_invocation_and_session_start(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), BASE | {"docs/KICKOFF/PLAN.md": "| S-001 | none |\n", "docs/ENGINEERING_LOG.md": LOG_HDR})
            self.assertEqual(run_cli("--project", str(repo), "start", "4").returncode, 0)
            write_files(repo, {"SPEC.md": "bad edit\n"})
            s1 = self._hook(repo, "stop", {"terminationReason": "NO_TOOL_CALL"})
            self.assertEqual(s1["decision"], "continue", s1)
            self.assertIn("R-001", s1["reason"])
            self.assertIn("SPEC.md", s1["reason"])
            s2 = self._hook(repo, "stop", {"terminationReason": "NO_TOOL_CALL"})
            self.assertEqual(s2["decision"], "allow", s2)
            self.assertTrue(all(k in s2["reason"] for k in ("READY", "S-001", "SPEC.md")), s2["reason"])
            sf = repo / ".harness" / "state.json"
            self.assertEqual(json.loads(sf.read_text(encoding="utf-8"))["consecutive_failures"], 1)
            self.assertEqual(self._hook(repo, "stop", {"terminationReason": "TERMINAL_CUSTOM_HOOK"})["decision"], "allow")
            for status, detail in (
                ("ESCALATED", "3rd fail"),
                ("HANDOFF_REQUIRED", "3 slices"),
                ("APPROVAL_REQUIRED", "Gate report"),
            ):
                st = json.loads(sf.read_text(encoding="utf-8"))
                st["status"], st["last_error"], st["target_id"] = status, detail, "S-001"
                sf.write_text(json.dumps(st), encoding="utf-8")
                stop_out = self._hook(repo, "stop", {"terminationReason": "NO_TOOL_CALL"})
                post_out = self._hook(repo, "post-invocation", {})
                self.assertEqual(stop_out["decision"], "allow", stop_out)
                self.assertTrue(all(k in stop_out["reason"] for k in (status, "S-001", detail)), stop_out)
                self.assertEqual(post_out.get("terminationBehavior"), "terminate", post_out)
                msg = post_out["errorMessage"]["userMessage"]
                self.assertTrue(all(k in msg for k in (status, "S-001", detail)), post_out)
            st = json.loads(sf.read_text(encoding="utf-8"))
            st["status"], st["completed_slices_in_session"] = "HANDOFF_REQUIRED", ["S-001", "S-002", "S-003"]
            sf.write_text(json.dumps(st), encoding="utf-8")
            for payload in ({"source": "resume"}, {"source": "compact"}):
                self._hook(repo, "session-start", payload)
                self.assertEqual(json.loads(sf.read_text(encoding="utf-8"))["status"], "HANDOFF_REQUIRED")
            self._hook(repo, "session-start", {"sessionId": "fresh-1"})
            after = json.loads(sf.read_text(encoding="utf-8"))
            self.assertEqual((after["status"], after["slices_in_session"], after["session_id"]), ("READY", 0, "fresh-1"))

    def test_R009_pre_prompt_human_only_channel(self) -> None:
        files = BASE | {"docs/trim/TRIM-REPORT.md": "### T-001 Drop unused\n\n## Gate report\n", "docs/ENGINEERING_LOG.md": LOG_HDR}
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), files)
            self.assertEqual(run_cli("--project", str(repo), "install", "--test-cmd", "echo ok").returncode, 0)
            self.assertEqual(run_cli("--project", str(repo), "start", "5a").returncode, 0)
            sf = repo / ".harness" / "state.json"
            sf.write_text(json.dumps(json.loads(sf.read_text(encoding="utf-8")) | {"status": "APPROVAL_REQUIRED"}), encoding="utf-8")
            raw_before = sf.read_text(encoding="utf-8")
            for payload in ({"invocationNum": 0, "lastUserInput": "implement slice"}, {"invocationNum": 1, "lastUserInput": "!harness reset"}):
                self.assertEqual(self._hook(repo, "pre-prompt", payload), {})
                self.assertEqual(sf.read_text(encoding="utf-8"), raw_before)
            for cmd, needle in (("!harness approve T-099", "T-099"), ("!harness check", "R-009"), ("!harness", "R-009"), ('!harness approve "unclosed', "R-009")):
                out = self._hook(repo, "pre-prompt", {"invocationNum": 0, "lastUserInput": cmd})
                self.assertEqual(out.get("terminationBehavior"), "terminate", out)
                self.assertIn(needle, out["errorMessage"]["userMessage"])
                self.assertEqual(sf.read_text(encoding="utf-8"), raw_before)
            for patch, cmd, needle, ok_fn in (
                ({}, "!harness approve T-001", "T-001", lambda s: (s["approved_ids"], s["status"]) == (["T-001"], "READY")),
                ({"status": "HANDOFF_REQUIRED", "completed_slices_in_session": ["S-001", "S-002", "S-003"]}, "!harness new-session", "New session", lambda s: (s["status"], s["slices_in_session"]) == ("READY", 0)),
                ({"status": "ESCALATED"}, "!harness reset", "IDLE", lambda s: (s["status"], s["test_cmd"]) == ("IDLE", "echo ok")),
            ):
                if patch:
                    sf.write_text(json.dumps(json.loads(sf.read_text(encoding="utf-8")) | patch), encoding="utf-8")
                out = self._hook(repo, "pre-prompt", {"invocationNum": 0, "lastUserInput": cmd})
                self.assertEqual(out.get("terminationBehavior"), "terminate", out)
                self.assertIn(needle, out["systemMessage"]["systemMessage"])
                self.assertTrue(ok_fn(json.loads(sf.read_text(encoding="utf-8"))), cmd)
