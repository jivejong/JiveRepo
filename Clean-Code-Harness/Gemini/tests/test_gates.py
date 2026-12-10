import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

from tests.fixtures import git, init_repo, run_cli, write_files

REPO_ROOT = Path(__file__).resolve().parents[2]
STD_LOG = (REPO_ROOT / "prompts" / "engineering-log-standard.md").read_text(encoding="utf-8")
CHUCK_FIXTURE = REPO_ROOT / "fixtures" / "chuck-norris-vs-the-world"
LOG_HDR = "# Engineering log: p\nOpened: 2026-12-09\nSPEC version: 0.1\nLock: tier T1; situation greenfield; style minimalist_surgeon\nStandard: engineering-log-standard 1.1\n"


def _entry(lid="L-001", date="2026-12-09", stage="build", typ="SLICE", what="Done.", why="Needed.", basis="ACTUAL", ev="pytest passed.", tr="R-001", st="active") -> str:
    return f"\n## {lid} T\nDate: {date}\nStage: {stage}\nType: {typ}\nWhat: {what}\nWhy: {why}\nBasis: {basis}\nEvidence: {ev}\nTraces: {tr}\nStatus: {st}\n"


BASE = {
    "README.md": "i\n", "SPEC.md": '<requirement id="R-001"/>\n', "src/app.py": "x=1\n",
    "prompts/04-build.md": "p\n", "prompts/engineering-log-standard.md": STD_LOG,
    "docs/ENGINEERING_LOG.md": LOG_HDR, "docs/KICKOFF/PLAN.md": "| S-001 |\n",
    "docs/KICKOFF/DESIGN.md": "### D-001\n### SP-001\n", "docs/KICKOFF/BRAINSTORM.md": "b\n",
    "docs/KICKOFF/HANDOFF.md": "h\n",
}


class TestGates(unittest.TestCase):
    def _arm(self, project: Path, stage: str, close_out: bool) -> None:
        sf = project / ".harness" / "state.json"
        sf.parent.mkdir(parents=True, exist_ok=True)
        sf.write_text(json.dumps({"active_stage": stage, "status": "READY", "close_out": close_out}), encoding="utf-8")

    def test_R001_stage_write_boundaries(self) -> None:
        cases = [
            ("5a_bad", "5a", False, {"src/app.py": "2\n"}, 1, ("TR1", "src/app.py")),
            ("5a_untracked", "5a", False, {"extra.txt": "u\n"}, 1, ("TR1", "extra.txt")),
            ("5a_log", "5a", False, {"docs/ENGINEERING_LOG.md": "e\n"}, 1, ("TR1", "docs/ENGINEERING_LOG.md")),
            ("5a_close_ok", "5a", True, {"docs/trim/TRIM-REPORT.md": "t\n", "docs/ENGINEERING_LOG.md": LOG_HDR + _entry(stage="close", typ="CLOSE", tr="none"), "docs/CLOSE-OUT.md": "c\n", "README.md": "r\n"}, 0, ()),
            ("5a_close_false", "5a", False, {"docs/CLOSE-OUT.md": "c\n"}, 1, ("TR1", "docs/CLOSE-OUT.md")),
            ("5a_close_bad", "5a", True, {"docs/trim/TRIM-REPORT.md": "t\n", "src/app.py": "2\n"}, 1, ("TR1", "src/app.py")),
            ("6a_ok", "6a", False, {"docs/followup/FOLLOWUP-PLAN.md": "f\n", ".harness/note.txt": "n\n"}, 0, ()),
            ("6a_log", "6a", False, {"docs/ENGINEERING_LOG.md": "e\n"}, 1, ("FR1", "docs/ENGINEERING_LOG.md")),
            ("6a_close_ok", "6a", True, {"docs/followup/FOLLOWUP-PLAN.md": "f\n", "docs/CLOSE-OUT.md": "c\n", "docs/ENGINEERING_LOG.md": LOG_HDR + _entry(stage="close", typ="CLOSE", tr="none")}, 0, ()),
            ("6a_close_bad", "6a", True, {"SPEC.md": "s2\n", "src/app.py": "2\n"}, 1, ("FR1", "SPEC.md", "src/app.py")),
            ("4_protected", "4", False, {"SPEC.md": "s2\n", "docs/KICKOFF/BRAINSTORM.md": "b2\n"}, 1, ("SPEC.md", "BRAINSTORM.md")),
            ("6b_spec_ok", "6b", False, {"SPEC.md": "s2\n"}, 0, ()),
            ("6b_protected", "6b", False, {"prompts/04-build.md": "p2\n", "docs/KICKOFF/BRAINSTORM.md": "b2\n", "docs/KICKOFF/HANDOFF.md": "h2\n"}, 1, ("prompts/04-build.md", "BRAINSTORM.md", "HANDOFF.md")),
            ("4_plan_nolog", "4", False, {"docs/KICKOFF/PLAN.md": "p2\n", "docs/KICKOFF/DESIGN.md": "d2\n"}, 1, ("PLAN.md", "DESIGN.md")),
            ("4_design_spike", "4", False, {"docs/KICKOFF/DESIGN.md": "### SP-001\nd2\n", "docs/ENGINEERING_LOG.md": LOG_HDR + _entry(typ="SPIKE", tr="SP-001")}, 0, ()),
        ]
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), BASE)
            for name, stage, close_out, edits, code, needles in cases:
                with self.subTest(name=name):
                    git(repo, "reset", "--hard", "HEAD")
                    git(repo, "clean", "-fdx")
                    self._arm(repo, stage, close_out)
                    write_files(repo, edits)
                    res = run_cli("--project", str(repo), "check", "--no-state")
                    self.assertEqual(res.returncode, code, res.stderr)
                    self.assertTrue(all(n in res.stderr for n in needles), res.stderr)
        with self.subTest(name="ext_prompt_monorepo"), tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {"shared_prompts/04-build.md": "p\n", "shared_prompts/engineering-log-standard.md": STD_LOG, **{f"proj_a/{k}": v for k, v in BASE.items()}, "proj_b/b.py": "1\n"})
            proj_a = repo / "proj_a"
            self.assertEqual(run_cli("--project", str(proj_a), "start", "4").returncode, 0)
            write_files(repo, {"proj_b/b.py": "2\n", "proj_b/u.txt": "u\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "check").returncode, 0)
            write_files(repo, {"shared_prompts/04-build.md": "dirty\n", "proj_a/SPEC.md": "s2\n"})
            res = run_cli("--project", str(proj_a), "--prompt-dir", str(repo / "shared_prompts"), "check")
            self.assertEqual(res.returncode, 1)
            self.assertTrue("shared_prompts/04-build.md" in res.stderr and "SPEC.md" in res.stderr)

    def test_R002_engineering_log_lint(self) -> None:
        s2 = "Commit `dea52ac`, 13 test lines removed; 53 tests pass (54 before). The threshold stays 0.68 in `Matcher.cs`."
        bad = [
            ("hdr", "Opened: 2026-12-09\n", ("rule 1",)),
            ("skip_id", LOG_HDR + _entry("L-001") + _entry("L-003"), ("rule 2", "L-003")),
            ("dup_id", LOG_HDR + _entry("L-001") + _entry("L-001"), ("rule 2", "L-001")),
            ("miss_fld", LOG_HDR + _entry().replace("Why: Needed.\n", ""), ("rule 3", "L-001")),
            ("bad_stg", LOG_HDR + _entry(stage="qa"), ("rule 3", "L-001")),
            ("bad_typ", LOG_HDR + _entry(typ="BUG"), ("rule 3", "L-001")),
            ("bad_bas", LOG_HDR + _entry(basis="GUESS"), ("rule 3", "L-001")),
            ("bad_pst", LOG_HDR + _entry(typ="PROPOSAL", basis="SPECULATIVE", st="active"), ("rule 3", "L-001")),
            ("bad_nst", LOG_HDR + _entry(st="open"), ("rule 3", "L-001")),
            ("bad_dt", LOG_HDR + _entry(date="12/09/2026"), ("rule 4", "L-001")),
            ("reg_dt", LOG_HDR + _entry("L-001", date="2026-12-09") + _entry("L-002", date="2026-12-08"), ("rule 4", "L-002")),
            ("spec_nonp", LOG_HDR + _entry(basis="SPECULATIVE"), ("rule 5", "L-001")),
            ("ev_empty", LOG_HDR + _entry(ev=""), ("rule 6", "L-001")),
            ("ev_tbd", LOG_HDR + _entry(ev="TBD"), ("rule 6", "L-001")),
            ("ev_brace", LOG_HDR + _entry(ev="{x}"), ("rule 6", "L-001")),
            ("sent3", LOG_HDR + _entry(what=f"{s2} Third sentence."), ("rule 7", "L-001")),
            ("bad_tr", LOG_HDR + _entry(tr="R-999"), ("rule 9", "L-001")),
        ]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for d in ("root", "rd", "mono"): (root / d).mkdir()
            repo = init_repo(root / "root", BASE | {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001", ev=s2)})
            run_cli("--project", str(repo), "start", "4")
            ok = run_cli("--project", str(repo), "check")
            self.assertEqual((ok.returncode, "rule 10: na" in ok.stdout), (0, True), ok.stderr)
            write_files(repo, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001", ev=s2, st="superseded by L-002") + _entry("L-002", tr="L-001")})
            self.assertEqual(run_cli("--project", str(repo), "check").returncode, 0)
            for name, content, needles in bad:
                with self.subTest(name=name):
                    write_files(repo, {"docs/ENGINEERING_LOG.md": content})
                    res = run_cli("--project", str(repo), "check", "--no-state")
                    self.assertTrue(res.returncode == 1 and all(n in res.stderr for n in needles), res.stderr)
            for mod in (LOG_HDR + _entry("L-001", what="Changed."), LOG_HDR + _entry("L-002", tr="R-001")):
                write_files(repo, {"docs/ENGINEERING_LOG.md": mod})
                r8 = run_cli("--project", str(repo), "check", "--no-state")
                self.assertTrue(r8.returncode == 1 and "rule 8" in r8.stderr and "L-001" in r8.stderr, r8.stderr)
            git(repo, "checkout", "--", "docs/ENGINEERING_LOG.md")
            alt = root / "alt_prompts"
            write_files(alt, {"engineering-log-standard.md": STD_LOG.replace("{design, build, trim, or close}", "{design, build, trim, followup, or close}")})
            write_files(repo, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001", ev=s2) + _entry("L-002", stage="followup", tr="L-001")})
            self.assertEqual(run_cli("--project", str(repo), "--prompt-dir", str(alt), "check").returncode, 0)
            write_files(alt, {"engineering-log-standard.md": STD_LOG.replace("Stage: {design, build, trim, or close}", "Stage: broken")})
            bad_std = run_cli("--project", str(repo), "--prompt-dir", str(alt), "check", "--no-state")
            self.assertTrue(bad_std.returncode == 1 and "Stage: broken" in bad_std.stderr, bad_std.stderr)
            rd_repo = init_repo(root / "rd", {k: v for k, v in BASE.items() if k != "SPEC.md"} | {"docs/trim/REQUIREMENTS-DERIVED.md": "| RD-001 | x |\n", "docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001", tr="RD-001")})
            run_cli("--project", str(rd_repo), "start", "4")
            res_rd = run_cli("--project", str(rd_repo), "check")
            self.assertEqual((res_rd.returncode, "rule 10: na" in res_rd.stdout), (0, True), res_rd.stderr)
            chuck = root / "chuck"
            shutil.copytree(CHUCK_FIXTURE, chuck)
            write_files(chuck, {"prompts/engineering-log-standard.md": STD_LOG})
            init_repo(chuck, {})
            run_cli("--project", str(chuck), "start", "4")
            res_c = run_cli("--project", str(chuck), "check")
            self.assertTrue(res_c.returncode == 1 and "rule 3" in res_c.stderr and all(f"L-{n:03d}" in res_c.stderr for n in range(54, 68)), res_c.stderr)
            self.assertFalse(any(f"rule {r}" in res_c.stderr for r in (1, 2, 4, 5, 6, 7, 8, 9)), res_c.stderr)
            mono = init_repo(root / "mono", {"prompts/engineering-log-standard.md": STD_LOG.replace("{design, build, trim, or close}", "{design, build, trim, followup, or close}"), **{f"proj_a/{k}": v for k, v in BASE.items()}, "proj_a/docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001")})
            pa = mono / "proj_a"
            run_cli("--project", str(pa), "start", "4")
            write_files(pa, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001") + _entry("L-002", stage="followup", tr="L-001")})
            r_iso = run_cli("--project", str(pa), "check")
            self.assertTrue(r_iso.returncode == 1 and "rule 3" in r_iso.stderr, r_iso.stderr)
            write_files(pa, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry("L-001", what="Changed.")})
            r_m8 = run_cli("--project", str(pa), "check")
            self.assertTrue(r_m8.returncode == 1 and "rule 8" in r_m8.stderr and "L-001" in r_m8.stderr, r_m8.stderr)

    def test_R010_clean_tree_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_b/app.py": "1\n"})
            proj_a = repo / "proj_a"
            write_files(repo, {"proj_a/src/app.py": "dirty\n"})
            for stage in ("4", "5b", "6b"):
                res = run_cli("--project", str(proj_a), "start", stage)
                self.assertEqual((res.returncode, "R-010" in res.stderr, (proj_a / ".harness/state.json").exists()), (1, True, False))
            git(repo, "checkout", "--", "proj_a/src/app.py")
            write_files(repo, {"proj_a/docs/trim/TRIM-REPORT.md": "t\n", "proj_a/docs/ENGINEERING_LOG.md": "l\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "5b").returncode, 0)
            git(repo, "clean", "-fd", "proj_a/docs/trim")
            run_cli("--project", str(proj_a), "new-session")
            write_files(repo, {"proj_a/docs/followup/FOLLOWUP-PLAN.md": "f\n", "proj_b/app.py": "2\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "6b").returncode, 0)
            git(repo, "reset", "--hard", "HEAD")
            git(repo, "clean", "-fd", "proj_a/docs/followup")
            run_cli("--project", str(proj_a), "new-session")
            write_files(repo, {"proj_b/app.py": "2\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "4").returncode, 0)

    def test_R006_install_and_monorepo_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {"proj_a/a.py": "1\n", "proj_b/b.py": "1\n"})
            hook = repo / ".git/hooks/pre-commit"
            hook.parent.mkdir(parents=True, exist_ok=True)
            hook.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")
            bad = run_cli("--project", str(repo / "proj_a"), "install", "--test-cmd", "pytest -q")
            self.assertEqual((bad.returncode, "pre-commit" in bad.stderr, "echo custom" in hook.read_text()), (1, True, True))
            hook.unlink()
            self.assertEqual(run_cli("--project", str(repo / "proj_a"), "install", "--test-cmd", "pytest -q").returncode, 0)
            self.assertEqual(run_cli("--project", str(repo / "proj_b"), "install", "--test-cmd", "unittest").returncode, 0)
            self.assertEqual(json.loads((repo / "proj_a/.harness/state.json").read_text())["test_cmd"], "pytest -q")
            self.assertEqual(json.loads((repo / "proj_b/.harness/state.json").read_text())["test_cmd"], "unittest")
            self.assertIn(".harness/", (repo / ".git/info/exclude").read_text())
            self.assertFalse((repo / ".gitignore").exists())

    def test_R006_pre_commit_uses_installed_prompt_dir(self) -> None:
        files = {f"proj_a/{k}": v for k, v in BASE.items() if not k.startswith("prompts/")} | {"shared_prompts/engineering-log-standard.md": STD_LOG}
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), files)
            cli = lambda *a: run_cli("--project", str(repo / "proj_a"), "--prompt-dir", str(repo / "shared_prompts"), *a)
            self.assertEqual((cli("install").returncode, cli("start", "4").returncode), (0, 0))
            write_files(repo, {"proj_a/src/app.py": "x=2\n"})
            git(repo, "add", "proj_a/src/app.py")
            res = subprocess.run(["git", "commit", "-m", "S-001"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)

    def test_R003_b12_ratio(self) -> None:
        lines = lambda n: "".join(f"x{i}={i}\n" for i in range(n))
        base_nolog = {k: v for k, v in BASE.items() if k not in ("src/app.py", "docs/ENGINEERING_LOG.md")}
        chk = lambda p, s: (self._arm(p, s, False), run_cli("--project", str(p), "check"))[1]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for d in ("r", "z", "m"): (root / d).mkdir()
            repo = init_repo(root / "r", base_nolog | {"src/app.py": lines(100), "tests/test_app.py": lines(40)})
            res = chk(repo, "4")
            self.assertTrue(res.returncode == 1 and "B12" in res.stderr and "40.0%" in res.stderr, res.stderr)
            for stg in ("5a", "5b", "6a"):
                w = chk(repo, stg)
                self.assertTrue(w.returncode == 0 and "WARNING" in w.stderr and "40.0%" in w.stderr, w.stderr)
            write_files(repo, {"docs/ENGINEERING_LOG.md": LOG_HDR + _entry(typ="DEVIATION", what="Keep B12 tests.", tr="R-001")})
            d = chk(repo, "4")
            self.assertTrue(d.returncode == 0 and "WARNING" in d.stderr and "40.0%" in d.stderr, d.stderr)
            (repo / "docs/ENGINEERING_LOG.md").unlink()
            write_files(repo, {"tests/test_app.py": lines(30), "fixtures/data.json": lines(500), "package-lock.json": lines(500), "node_modules/m.py": lines(500)})
            self.assertEqual(chk(repo, "4").returncode, 0)
            z = init_repo(root / "z", base_nolog)
            self.assertEqual(chk(z, "4").returncode, 0)
            write_files(z, {"tests/test_z.py": lines(10)})
            rz = chk(z, "4")
            self.assertTrue(rz.returncode == 1 and "B12" in rz.stderr, rz.stderr)
            mono = init_repo(root / "m", {f"proj_a/{k}": v for k, v in base_nolog.items()} | {"proj_a/tests/App.Tests/RebuildTests.cs": lines(15), "proj_a/src/__tests__/parse.js": lines(15), "proj_a/src/App/Pages/Lore.razor": lines(100), "proj_b/tests/test_b.py": lines(200)})
            pa = mono / "proj_a"
            rm = chk(pa, "4")
            self.assertTrue(rm.returncode == 0 and "30.0%" in rm.stdout, rm.stderr)
            write_files(pa, {"tests/App.Tests/RebuildTests.cs": lines(25)})
            rm2 = chk(pa, "4")
            self.assertTrue(rm2.returncode == 1 and "B12" in rm2.stderr and "40.0%" in rm2.stderr, rm2.stderr)

    def test_R012_review_pass_suppresses_tests(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), BASE)
            marker = repo / ".harness" / "ran.txt"
            ok_cmd = f'"{sys.executable}" -c "open(r\'{marker}\', \'w\').write(\'1\')"'
            for stg, co, ran in (("5a", False, False), ("5a", True, True), ("6a", False, False), ("6a", True, True)):
                if marker.exists(): marker.unlink()
                self._arm(repo, stg, co)
                self.assertEqual((run_cli("--project", str(repo), "check", "--test-cmd", ok_cmd).returncode, marker.exists()), (0, ran))
            self._arm(repo, "4", False)
            self.assertEqual(run_cli("--project", str(repo), "check", "--test-cmd", f'"{sys.executable}" -c "raise SystemExit(1)"').returncode, 1)
