import unittest

from harness.gates import classify, ratio_findings
from tests.repo import PROMPTS_DIR, make_repo, run_harness, write_files

CLASSES = {
    "tests/App.Tests/RebuildTests.cs": "test", "src/__tests__/parse.js": "test", "src/App/Pages/Lore.razor": "impl",
    "src/parse_test.go": "test", "src/a.spec.ts": "test", "src/App.Test/x.cs": "test", "test_a.py": "test", "a.py": "impl",
    "package-lock.json": None, "data/big.json": None, "node_modules/x/a.js": None, "docs/x.py": None,
    "harness/cli.py": None, ".harness/x.py": None, "src/build/gen.py": None,
}
OVER = "B12 ratio: 40 test / 100 impl = 40.0%"
DEVIATION = "## L-001 t\nType: DEVIATION\nStatus: active\nWhat: Tests run over the B12 cap.\n"
FINDINGS = [  # stage, test lines, impl lines, log text, expected (violations, warnings)
    ("4", 40, 100, "", ([OVER], [])),
    ("6b", 40, 100, "", ([OVER], [])),
    ("4", 35, 100, "", ([], [])),
    ("4", 0, 0, "", ([], [])),
    ("4", 10, 0, "", (["B12 ratio: 10 test / 0 impl = n/a"], [])),
    ("4", 40, 100, DEVIATION, ([], ["WARN " + OVER])),
    ("4", 40, 100, DEVIATION.replace("active", "superseded by L-002"), ([OVER], [])),
    *[(stage, 40, 100, "", ([], ["WARN " + OVER])) for stage in ("5a", "5b", "6a")],
]


def lines(name, count):
    return {name: "x = 1\n\n" * count}


class RatioTest(unittest.TestCase):
    def test_R003_files_are_classified_as_test_implementation_or_skipped(self):
        for path, expected in CLASSES.items():
            self.assertEqual(classify(path, "harness"), expected, path)

    def test_R003_ratio_fails_or_warns_by_stage_and_deviation(self):
        for stage, test_lines, impl_lines, log_text, expected in FINDINGS:
            with self.subTest(stage=stage, test=test_lines, impl=impl_lines):
                self.assertEqual(ratio_findings(stage, test_lines, impl_lines, log_text), expected)

    def test_R003_check_counts_only_this_projects_code_lines(self):
        files = {**lines("proj/src/a.py", 100), **lines("proj/tests/test_a.py", 30), **lines("proj/data.json", 500)}
        repo = make_repo({}, [{**files, **lines("other/tests/test_o.py", 900)}])
        proj = str(repo / "proj")
        run_harness("start", "4", "--repo", proj)
        self.assertNotIn("B12", run_harness("check", "--repo", proj, "--prompts", str(PROMPTS_DIR)).stderr)
        write_files(repo, lines("proj/tests/test_b.py", 10))
        result = run_harness("check", "--repo", proj, "--prompts", str(PROMPTS_DIR))
        self.assertIn(OVER, result.stderr)
        self.assertEqual(result.returncode, 1)
