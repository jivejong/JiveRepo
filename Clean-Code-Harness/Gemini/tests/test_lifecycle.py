import json, subprocess, sys, tempfile, unittest
from pathlib import Path

from tests.fixtures import git, init_repo, run_cli, write_files
from tests.test_gates import BASE, LOG_HDR, _entry

PLAN = "| Slice | Goal | Traces | Depends |\n| --- | --- | --- | --- |\n| S-001 | Sp | R-001 | none |\n| S-002 | A | R-001 | S-001 |\n| S-003 | B | R-001 | S-001 |\n| S-004 | C | R-001 | S-002, S-003 |\n"
TRIM_RPT = "### T-001 One\n### T-003 Three\n### T-004 Four\n### T-012 Twelve\n### TT-007 Tied\nTied to: T-012\n"


class TestLifecycle(unittest.TestCase):
    def _state(self, project: Path) -> dict:
        return json.loads((project / ".harness/state.json").read_text(encoding="utf-8"))

    def test_R004_R008_stage4_resolver_and_handoffs(self) -> None:
        log = LOG_HDR + _entry("L-001", typ="SPIKE", tr="S-001, SP-001")
        files = BASE | {"docs/KICKOFF/PLAN.md": PLAN, "docs/ENGINEERING_LOG.md": log, "prompts/05a-trim-review.md": "r\n"}
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), files)
            cli = lambda *a: run_cli("--project", str(repo), *a)
            self.assertEqual(cli("next").stdout.strip(), "IDLE: no active stage")
            self.assertEqual(cli("start", "4").returncode, 0)
            n1 = cli("next")
            self.assertTrue(n1.returncode == 0 and "target=S-002" in n1.stdout and "04-build.md" in n1.stdout, n1.stdout)
            log += _entry("L-002", tr="S-002, R-001") + _entry("L-003", tr="S-003, R-001")
            write_files(repo, {"docs/ENGINEERING_LOG.md": log})
            self.assertTrue(cli("check").returncode == 0 and self._state(repo)["status"] == "READY")
            log += _entry("L-004", tr="S-004, R-001")
            write_files(repo, {"docs/ENGINEERING_LOG.md": log, "src/app.py": "x=2\n"})
            self.assertEqual((cli("check").returncode, cli("check").returncode), (0, 0))
            st = self._state(repo)
            self.assertEqual((st["status"], st["slices_in_session"], st["completed_slices_in_session"]), ("HANDOFF_REQUIRED", 3, ["S-002", "S-003", "S-004"]))
            raw_before = (repo / ".harness/state.json").read_text()
            for cmd in (("start", "4"), ("next",)):
                p = cli(*cmd)
                self.assertTrue(p.returncode == 2 and ("/clear" in p.stderr or "new session" in p.stderr), p.stderr)
            self.assertEqual((repo / ".harness/state.json").read_text(), raw_before)
            self.assertEqual(cli("new-session").returncode, 0)
            self.assertEqual((self._state(repo)["status"], self._state(repo)["slices_in_session"], cli("next").returncode), ("READY", 0, 0))
            git(repo, "add", "docs/ENGINEERING_LOG.md", "src/app.py"); git(repo, "commit", "-m", "S-004")
            self.assertEqual(cli("start", "4").returncode, 0)
            xstage = cli("start", "5a")
            self.assertTrue(xstage.returncode == 2 and self._state(repo)["status"] == "HANDOFF_REQUIRED", xstage.stderr)
            self.assertEqual((cli("new-session").returncode, cli("start", "5a").returncode), (0, 0))
            slog = (repo / ".harness/status.log").read_text()
            self.assertTrue("SLICE_COMPLETE" in slog and "HANDOFF_REQUIRED" in slog, slog)

    def test_R004_R008_execute_batches_block_and_monorepo(self) -> None:
        base_m = {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_a/docs/trim/TRIM-REPORT.md": TRIM_RPT, "proj_a/docs/followup/FOLLOWUP-PLAN.md": "### FU-001 A\n### FU-002 B\n", "proj_a/prompts/05b-trim-execute.md": "e\n", "proj_a/prompts/06b-followup-execute.md": "f\n", "proj_b/b.py": "1\n"}
        with tempfile.TemporaryDirectory() as td:
            mono = init_repo(Path(td), base_m)
            pa = mono / "proj_a"
            cli = lambda *a: run_cli("--project", str(pa), *a)
            write_files(mono, {"proj_b/b.py": "2\n"})
            git(mono, "add", "proj_b/b.py"); git(mono, "commit", "-m", "trim: T-001 drop sibling")
            self.assertEqual(cli("start", "5b").returncode, 0)
            st = self._state(pa); st["approved_ids"] = ["T-003", "T-004"]
            (pa / ".harness/state.json").write_text(json.dumps(st), encoding="utf-8")
            raw = (pa / ".harness/state.json").read_text()
            for _ in range(2):
                nx = cli("next")
                self.assertTrue(nx.returncode == 0 and "target=T-003" in nx.stdout, nx.stdout)
            self.assertEqual(((pa / ".harness/state.json").read_text(), cli("block", "T-099", "-m", "bad").returncode), (raw, 1))
            write_files(pa, {"src/app.py": "dirty\n"})
            self.assertEqual((cli("block", "T-003", "-m", "bad").returncode, (pa / ".harness/state.json").read_text()), (1, raw))
            git(mono, "checkout", "--", "proj_a/src/app.py")
            write_files(pa, {"docs/trim/TRIM-REPORT.md": TRIM_RPT + "\n", "docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001")})
            self.assertEqual(cli("block", "T-003", "-m", "R005_ExactMatch failed").returncode, 0)
            self.assertEqual(self._state(pa)["blocked_ids"].get("T-003"), "R005_ExactMatch failed")
            self.assertTrue("T-003" in (pa / ".harness/status.log").read_text() and "target=T-004" in cli("next").stdout)
            git(mono, "reset", "--hard", "HEAD")
            st["approved_ids"], st["blocked_ids"] = ["T-001", "T-012", "TT-007"], {}
            (pa / ".harness/state.json").write_text(json.dumps(st), encoding="utf-8")
            self.assertIn("target=T-001", cli("next").stdout)
            for msg in ("trim: T-001 drop wrapper", "trim: T-012 drop checks"):
                write_files(pa, {"src/app.py": f"# {msg}\n"})
                git(mono, "add", "proj_a/src/app.py"); git(mono, "commit", "-m", msg)
            write_files(pa, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001")})
            self.assertTrue(cli("check").returncode == 0 and self._state(pa)["status"] == "READY")
            git(mono, "add", "proj_a/docs/ENGINEERING_LOG.md"); git(mono, "commit", "-m", "trim: log L-001")
            self.assertTrue(cli("check").returncode == 0 and self._state(pa)["status"] == "HANDOFF_REQUIRED")
            self.assertEqual((cli("new-session").returncode, cli("start", "6b").returncode), (0, 0))
            st6 = self._state(pa); st6["approved_ids"] = ["FU-001", "FU-002"]
            (pa / ".harness/state.json").write_text(json.dumps(st6), encoding="utf-8")
            write_files(pa, {"SPEC.md": '<requirement id="R-001" note="fu1"/>\n'})
            git(mono, "add", "proj_a/SPEC.md"); git(mono, "commit", "-m", "followup: FU-001 route to 2a")
            n6 = cli("next")
            self.assertTrue(n6.returncode == 0 and "target=FU-002" in n6.stdout and "06b-followup-execute.md" in n6.stdout, n6.stdout)

    def test_R011_R008_review_approval_and_closeout(self) -> None:
        cases = [("5a", "5b", "docs/trim/TRIM-REPORT.md", "T-001", "T-099", "trim: close-out", {"docs/CLOSE-OUT.md": "c\n", "README.md": "r\n"}), ("6a", "6b", "docs/followup/FOLLOWUP-PLAN.md", "FU-001", "FU-099", "followup: close-out", {"docs/CLOSE-OUT.md": "c\n"})]
        close_log = LOG_HDR + _entry("L-001", stage="close", typ="CLOSE", tr="none")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); (root / "m").mkdir(); (root / "s").mkdir()
            mono = init_repo(root / "m", {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_a/prompts/05a-trim-review.md": "r\n", "proj_a/prompts/05b-trim-execute.md": "e\n", "proj_a/prompts/06a-followup-review.md": "r\n", "proj_a/prompts/06b-followup-execute.md": "e\n", "proj_b/b.py": "1\n"})
            pa = mono / "proj_a"; cli = lambda *a: run_cli("--project", str(pa), *a)
            for rev, exe, rpt, good_id, bad_id, close_msg, co_files in cases:
                with self.subTest(rev=rev):
                    git(mono, "reset", "--hard", "HEAD"); git(mono, "clean", "-fdx")
                    body = f"### {good_id} One\n"
                    self.assertEqual(cli("start", rev).returncode, 0)
                    write_files(pa, {rpt: body})
                    self.assertTrue(cli("check").returncode == 0 and self._state(pa)["status"] == "READY" and cli("approve", "--close-out").returncode == 1)
                    write_files(pa, {rpt: body + "\n## Gate report\n"})
                    self.assertTrue(cli("check").returncode == 2 and self._state(pa)["status"] == "APPROVAL_REQUIRED" and cli("start", exe).returncode == 2)
                    raw = (pa / ".harness/state.json").read_text(); bad = cli("approve", bad_id)
                    self.assertTrue(bad.returncode == 1 and bad_id in bad.stderr and (pa / ".harness/state.json").read_text() == raw)
                    self.assertTrue(cli("approve", good_id).returncode == 0 and self._state(pa)["approved_ids"] == [good_id] and self._state(pa)["status"] == "READY")
                    self.assertEqual((cli("new-session").returncode, cli("start", exe).returncode), (0, 0))
                    if exe == "5b":
                        self.assertTrue(cli("approve", "--close-out").returncode == 0 and self._state(pa)["close_out"] and self._state(pa)["status"] == "READY")
                    else:
                        write_files(pa, {"src/app.py": f"# {good_id}\n"}); git(mono, "add", "proj_a/src/app.py"); git(mono, "commit", "-m", f"followup: {good_id}")
                        self.assertTrue(cli("check").returncode == 0 and self._state(pa)["status"] == "HANDOFF_REQUIRED" and cli("approve", "--close-out").returncode == 0)
                    write_files(mono, {"proj_b/b.py": "sib1\n"}); git(mono, "add", "proj_b/b.py"); git(mono, "commit", "-m", close_msg)
                    self.assertTrue(cli("check").returncode == 0 and self._state(pa)["close_out"] and self._state(pa)["status"] == "READY")
                    write_files(pa, co_files | {"docs/ENGINEERING_LOG.md": close_log}); self.assertEqual(cli("check").returncode, 0)
                    git(mono, "add", "proj_a"); git(mono, "commit", "-m", close_msg)
                    write_files(mono, {"proj_b/b.py": "sib2\n"}); git(mono, "add", "proj_b/b.py"); git(mono, "commit", "-m", "sibling later")
                    self.assertEqual(cli("check").returncode, 0)
                    st = self._state(pa); self.assertEqual((st["status"], st["close_out"], st["approved_ids"], st["blocked_ids"]), ("IDLE", False, [], {}))
                    self.assertTrue(all(k in (pa / ".harness/status.log").read_text() for k in ("APPROVAL_REQUIRED", "APPROVED", "CLOSE_OUT_APPROVED", "IDLE")))
            single = init_repo(root / "s", BASE | {"docs/trim/TRIM-REPORT.md": "### T-001 One\n## Gate report\n", "prompts/05a-trim-review.md": "r\n"})
            scli = lambda *a: run_cli("--project", str(single), *a)
            self.assertEqual((scli("start", "5a").returncode, scli("check").returncode, scli("approve", "--close-out").returncode), (0, 2, 0))
            write_files(single, {"docs/CLOSE-OUT.md": "c\n", "README.md": "r\n", "docs/ENGINEERING_LOG.md": close_log}); self.assertEqual(scli("check").returncode, 0)
            git(single, "add", "-A"); git(single, "commit", "-m", "trim: close-out")
            self.assertTrue(scli("check").returncode == 0 and self._state(single)["status"] == "IDLE")

    def test_R005_R008_circuit_breaker_and_reset(self) -> None:
        log1 = LOG_HDR + _entry("L-001", typ="SPIKE", tr="S-001, SP-001")
        with tempfile.TemporaryDirectory() as td:
            mono = init_repo(Path(td), {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_a/docs/KICKOFF/PLAN.md": PLAN, "proj_a/docs/ENGINEERING_LOG.md": log1, "proj_b/b.py": "1\n"})
            pa = mono / "proj_a"; cli = lambda *a: run_cli("--project", str(pa), *a)
            self.assertEqual((cli("install", "--test-cmd", "echo ok").returncode, cli("start", "4").returncode), (0, 0))
            write_files(pa, {"SPEC.md": "bad1\n"}); self.assertTrue(cli("check").returncode == 1 and self._state(pa)["consecutive_failures"] == 1)
            write_files(mono, {"proj_b/b.py": "2\n"})
            self.assertTrue(cli("check").returncode == 1 and cli("check").returncode == 1 and self._state(pa)["consecutive_failures"] == 1)
            git(mono, "checkout", "--", "proj_a/SPEC.md")
            self.assertTrue(cli("check").returncode == 0 and self._state(pa)["consecutive_failures"] == 0)
            for tag in ("f1", "f2"): write_files(pa, {"SPEC.md": f"{tag}\n"}); self.assertEqual(cli("check").returncode, 1)
            self.assertEqual(self._state(pa)["consecutive_failures"], 2)
            write_files(pa, {"docs/ENGINEERING_LOG.md": log1 + _entry("L-002", tr="S-002, R-001")})
            self.assertTrue(cli("check").returncode == 1 and self._state(pa)["consecutive_failures"] == 1 and self._state(pa)["target_id"] == "S-003")
            write_files(pa, {"SPEC.md": "f3\n"}); self.assertEqual(cli("check").returncode, 1); write_files(pa, {"SPEC.md": "f4\n"}); esc = cli("check")
            self.assertTrue(esc.returncode == 2 and "S-003" in esc.stderr and "SPEC.md" in esc.stderr and self._state(pa)["status"] == "ESCALATED" and "ESCALATED" in (pa / ".harness/status.log").read_text())
            self.assertEqual((cli("check").returncode, cli("start", "4").returncode, cli("next").returncode, cli("reset").returncode), (2, 2, 2, 0))
            st = self._state(pa); self.assertEqual((st["status"], st["consecutive_failures"], st["test_cmd"]), ("IDLE", 0, "echo ok"))
            self.assertTrue(cli("check", "--stage", "4").returncode == 1 and self._state(pa)["consecutive_failures"] == 0)

    def test_R006_R008_commit_and_pre_commit_dispatcher(self) -> None:
        ok_cmd = f'"{sys.executable}" -c "raise SystemExit(0)"'
        with tempfile.TemporaryDirectory() as td:
            mono = init_repo(Path(td), {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_b/b.py": "1\n"})
            pa = mono / "proj_a"; cli = lambda *a: run_cli("--project", str(pa), *a); ran = pa / ".harness/ran.txt"
            bad_cmd = f'"{sys.executable}" -c "open(r\'{ran}\', \'w\').write(\'1\'); raise SystemExit(1)"'
            self.assertEqual((cli("install", "--test-cmd", ok_cmd).returncode, cli("install", "--project", str(mono / "proj_b"), "--test-cmd", ok_cmd).returncode, cli("start", "4").returncode), (0, 0, 0))
            head0 = git(mono, "rev-parse", "HEAD").stdout
            write_files(pa, {"SPEC.md": "bad\n"}); git(mono, "add", "proj_a/SPEC.md")
            self.assertTrue(cli("commit", "-m", "bad", "--auto").returncode == 1 and subprocess.run(["git", "commit", "-m", "bad"], cwd=mono, capture_output=True).returncode != 0)
            git(mono, "reset", "HEAD", "--", "proj_a/SPEC.md"); git(mono, "checkout", "--", "proj_a/SPEC.md")
            write_files(pa, {"src/app.py": "x=2\n"})
            self.assertEqual((cli("commit", "-m", "bad_t", "--auto", "--test-cmd", bad_cmd).returncode, git(mono, "rev-parse", "HEAD").stdout), (1, head0))
            if ran.exists(): ran.unlink()
            prop = cli("commit", "-m", "S-001: done")
            self.assertTrue(prop.returncode == 0 and "S-001: done" in prop.stdout and git(mono, "rev-parse", "HEAD").stdout == head0)
            write_files(mono, {"proj_b/b.py": "2\n"}); git(mono, "add", "proj_b/b.py")
            idx = cli("commit", "-m", "S-001", "--auto")
            self.assertTrue(idx.returncode == 1 and "proj_b/b.py" in idx.stderr and "proj_b/b.py" in git(mono, "diff", "--cached", "--name-only").stdout)
            git(mono, "add", "proj_a/src/app.py")
            self.assertTrue(subprocess.run(["git", "commit", "-m", "mixed"], cwd=mono, capture_output=True).returncode != 0 and git(mono, "rev-parse", "HEAD").stdout == head0)
            git(mono, "reset", "HEAD")
            c_ok = cli("commit", "-m", "S-001: ship", "--auto"); self.assertEqual(c_ok.returncode, 0, c_ok.stderr + c_ok.stdout)
            sha = git(mono, "rev-parse", "--short", "HEAD").stdout.strip(); self.assertTrue(git(mono, "rev-parse", "HEAD").stdout != head0 and "proj_b/b.py" in git(mono, "status", "--porcelain").stdout and sha in (pa / ".harness/status.log").read_text())
            self.assertEqual((cli("new-session").returncode, cli("start", "5b").returncode), (0, 0))
            write_files(pa, {"tests/test_app.py": "".join(f"a{i}={i}\n" for i in range(10))}); git(mono, "add", "proj_a/tests/test_app.py")
            pc = subprocess.run(["git", "commit", "-m", "trim: T-001"], cwd=mono, capture_output=True, text=True); self.assertTrue(pc.returncode == 0 and "WARNING" in pc.stderr, pc.stderr)
            self.assertEqual((cli("install", "--test-cmd", bad_cmd).returncode, cli("reset").returncode), (0, 0))
            raw_idle = (pa / ".harness/state.json").read_text(); write_files(pa, {"src/app.py": "x=3\n"}); git(mono, "add", "proj_a/src/app.py", "proj_b/b.py")
            self.assertTrue(subprocess.run(["git", "commit", "-m", "idle manual"], cwd=mono, capture_output=True).returncode == 0 and not ran.exists() and (pa / ".harness/state.json").read_text() == raw_idle)
