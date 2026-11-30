import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from data_maker.cli import main
from tests.fake_model import FakeModel

SCHEMA = "name:string, age:integer, score:decimal, registered:boolean, birth_date:date"
HEADER = "name,age,score,registered,birth_date"
GOOD = {
    "birth_date": "1984-02-29",
    "name": "Ada Quill",
    "age": "42",
    "score": "-3.5",
    "registered": "TRUE",
}
GOOD_LINE = "Ada Quill,42,-3.5,true,1984-02-29"


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.out = self.folder / "out" / "residents.csv"

    def run_cli(self, returned_rows=(), **changed_flags):
        flags = {"description": "adult residents of Ohio", "schema": SCHEMA}
        flags |= {"rows": 10, "out": self.out} | changed_flags
        argv = []
        for flag, value in flags.items():
            # None leaves the flag off the command.
            if value is not None:
                argv += [f"--{flag.replace('_', '-')}", str(value)]
        main(argv, FakeModel(returned_rows))
        return self.out.read_text(encoding="utf-8").splitlines()

    def assert_rejected(self, named, **changed_flags):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as stop:
            self.run_cli(**changed_flags)
        self.assertNotIn(stop.exception.code, (0, None))
        self.assertIn(named, f"{stderr.getvalue()}{stop.exception.code}")
        self.assertFalse(self.out.exists())

    def test_r001_non_empty_description_starts_generation(self):
        lines = self.run_cli([GOOD], description="hobbits")
        self.assertEqual(lines, [HEADER, GOOD_LINE])

    def test_r001_empty_or_missing_description_is_rejected(self):
        for description in ["", "   ", None]:
            with self.subTest(description=description):
                self.assert_rejected("description", description=description)

    def test_r002_schema_file_sets_the_header_in_schema_order(self):
        schema_file = self.folder / "schema.txt"
        schema_file.write_text(SCHEMA.replace(", ", "\n"), encoding="utf-8-sig")
        lines = self.run_cli(schema=None, schema_file=schema_file)
        self.assertEqual(lines, [HEADER])

    def test_r002_inline_schema_gives_the_same_header(self):
        self.assertEqual(self.run_cli(), [HEADER])

    def test_r002_bad_schema_is_rejected_naming_the_problem(self):
        absent = self.folder / "absent.txt"
        cases = [
            ("'age'", {"schema": "age:integer, age:string"}),
            ("'age'", {"schema": "age:number"}),
            ("'age'", {"schema": "age"}),
            ("':integer'", {"schema": ":integer"}),
            ("no fields", {"schema": " , "}),
            ("schema required (--schema or --schema-file)", {"schema": None}),
            ("absent.txt", {"schema": None, "schema_file": absent}),
        ]
        for named, flags in cases:
            with self.subTest(flags=flags):
                self.assert_rejected(named, **flags)

    def test_r002_schema_file_with_inline_schema_is_rejected(self):
        self.assert_rejected("not allowed with", schema_file="schema.txt")

    def test_r003_row_counts_at_the_limits_start_the_run(self):
        for rows in [10, 100_000]:
            with self.subTest(rows=rows):
                self.assertEqual(self.run_cli(rows=rows), [HEADER])

    def test_r003_other_row_counts_are_rejected(self):
        for rows in [9, 100_001, "12.5", "ten", None]:
            with self.subTest(rows=rows):
                self.assert_rejected("allowed range: 10 to 100000", rows=rows)

    def test_r004_csv_holds_between_zero_and_n_rows(self):
        for returned, row_count, written in [(0, 10, 0), (60, 120, 120)]:
            with self.subTest(returned=returned, row_count=row_count):
                lines = self.run_cli([GOOD] * returned, rows=row_count)
                self.assertEqual(lines[1:], [GOOD_LINE] * written)

    def test_r005_rows_failing_the_schema_are_absent(self):
        other_good = GOOD | {"name": "", "age": "-7", "score": "10", "registered": "false"}
        bad_rows = [
            GOOD | {"age": "12.5"},
            GOOD | {"birth_date": "2026-02-30"},
            GOOD | {"nickname": "Q"},
            GOOD | {"registered": "yes"},
            GOOD | {"age": 42},
            GOOD | {"score": "1,000"},
            GOOD | {"birth_date": "20260101"},
            {key: value for key, value in GOOD.items() if key != "age"},
        ]
        lines = self.run_cli([GOOD, *bad_rows, other_good])
        self.assertEqual(lines[1:], [GOOD_LINE, ",-7,10,false,1984-02-29"])

    def test_r007_file_holds_only_the_latest_run(self):
        self.run_cli([GOOD, GOOD])
        self.assertEqual(self.run_cli([GOOD]), [HEADER, GOOD_LINE])

    def test_r007_unwritable_path_is_rejected_naming_it(self):
        plain_file = self.folder / "plain.txt"
        plain_file.write_text("")
        for out in [plain_file / "residents.csv", self.folder]:
            with self.subTest(out=out):
                self.assert_rejected(str(out), out=out)
