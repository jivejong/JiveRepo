import unittest

from tests.repo import FIXTURES_DIR, PROMPTS_DIR, make_repo, run_harness, write_files

LOG = "docs/ENGINEERING_LOG.md"
DOCS = {"SPEC.md": '<r id="R-001"/>', "docs/KICKOFF/DESIGN.md": "### D-001 x", "docs/KICKOFF/PLAN.md": "| S-001 | x |"}
HEADER = "# Engineering log: t\n\nOpened: 2026-12-02\nSPEC version: 0.1\nLock: tier T1; situation greenfield; style unset\nStandard: engineering-log-standard 1.1\n\n"
DEA52AC = "Commit `dea52ac`, 13 test lines removed; 53 tests pass (54 before). The threshold stays 0.68 in `Matcher.cs`."


def build_log(ids=(1, 2, 3), header=HEADER, edits=None):
    def entry(number):
        fields = {
            "Date": "2026-12-09", "Stage": "build", "Type": "SLICE", "What": "A result.", "Why": "A reason.",
            "Basis": "ACTUAL", "Evidence": "A command.", "Traces": "S-001, R-001", "Status": "active", **(edits or {}).get(number, {}),
        }
        return f"## L-{number:03d} Title\n" + "".join(f"{name}: {value}\n" for name, value in fields.items()) + "\n"
    return header + "".join(entry(number) for number in ids)


def armed_repo(commits):
    repo = make_repo({}, commits)
    run_harness("start", "4", "--repo", str(repo))
    return repo


def check(repo, prompts=PROMPTS_DIR):
    return run_harness("check", "--repo", str(repo), "--prompts", str(prompts))


CASES = [
    ((), {}),
    ((), {"edits": {2: {"What": DEA52AC}}}),
    (("LOG-7 L-002",), {"edits": {2: {"What": DEA52AC + " A third sentence."}}}),
    (("LOG-1 header",), {"header": HEADER.replace("Opened: 2026-12-02", "Opened-x:")}),
    (("LOG-2 L-004: expected L-003", "LOG-2 L-004: expected L-005"), {"ids": (1, 2, 4, 4)}),
    (("LOG-3 L-002", "LOG-3 L-003"), {"edits": {2: {"Stage": "deploy"}, 3: {"Type": "NOTE"}}}),
    (("LOG-3 L-002", "LOG-3 L-003"), {"edits": {2: {"Basis": "MAYBE"}, 3: {"Status": "open"}}}),
    (("LOG-4 L-002", "LOG-4 L-003"), {"edits": {2: {"Date": "09/12/2026"}, 3: {"Date": "2026-12-01"}}}),
    (("LOG-5 L-002", "LOG-6 L-003"), {"edits": {2: {"Basis": "SPECULATIVE"}, 3: {"Evidence": ""}}}),
    (("LOG-6 L-002", "LOG-9 L-003"), {"edits": {2: {"Evidence": "TBD"}, 3: {"Traces": "R-999"}}}),
]


class LogLintTest(unittest.TestCase):
    def test_R002_each_rule_reports_its_rule_number_and_entry(self):
        for expected, build_args in CASES:
            with self.subTest(expected=expected, build_args=build_args):
                repo = armed_repo([DOCS])  # a fresh repo, so the cases add no strikes to each other
                write_files(repo, {LOG: build_log(**build_args)})
                result = check(repo)
                self.assertIn("LOG-10 na", result.stdout)
                self.assertEqual(result.returncode, 1 if expected else 0, result.stderr)
                for line in expected:
                    self.assertIn(line, result.stderr)

    def test_R002_a_missing_log_fails_rule_1(self):
        result = check(armed_repo([DOCS]))
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"LOG-1 {LOG}: file not found", result.stderr)

    def test_R002_edited_past_entry_fails_rule_8(self):
        repo = armed_repo([DOCS, {LOG: build_log()}])
        write_files(repo, {LOG: build_log(edits={2: {"What": "Edited."}})})
        self.assertIn("LOG-8 L-002", check(repo).stderr)

    def test_R002_stage_value_added_to_the_standard_passes_rule_3(self):
        standard = (PROMPTS_DIR / "engineering-log-standard.md").read_text(encoding="utf-8")
        repo = armed_repo([DOCS, {"std/engineering-log-standard.md": standard.replace("trim, or close}", "trim, close, or deploy}")}])
        write_files(repo, {LOG: build_log(edits={2: {"Stage": "deploy"}})})
        self.assertEqual(check(repo, repo / "std").returncode, 0)

    def test_R002_chuck_norris_fixture_fails_only_rule_3_for_the_followup_stage(self):
        files = {p.relative_to(FIXTURES_DIR / "chuck-norris-vs-the-world").as_posix(): p.read_text(encoding="utf-8")
                 for p in (FIXTURES_DIR / "chuck-norris-vs-the-world").rglob("*") if p.is_file()}
        result = check(armed_repo([files]))
        flagged = {line.split(":")[0] for line in result.stderr.splitlines() if line.startswith("LOG-")}
        self.assertEqual(flagged, {f"LOG-3 L-{number:03d}" for number in range(54, 68)})
        self.assertEqual(result.returncode, 1)
