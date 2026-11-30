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
        self.out = Path(folder.name, "out", "residents.csv")

    def csv_after_run(self, returned_rows, row_count=10):
        argv = ["--description", "adult residents of Ohio", "--schema", SCHEMA]
        argv += ["--rows", str(row_count), "--out", str(self.out)]
        main(argv, FakeModel(returned_rows))
        return self.out.read_text(encoding="utf-8").splitlines()

    def test_r004_csv_holds_between_zero_and_n_rows(self):
        for returned, row_count, written in [(0, 10, 0), (60, 120, 120)]:
            with self.subTest(returned=returned, row_count=row_count):
                lines = self.csv_after_run([GOOD] * returned, row_count)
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
        lines = self.csv_after_run([GOOD, *bad_rows, other_good])
        self.assertEqual(lines[1:], [GOOD_LINE, ",-7,10,false,1984-02-29"])

    def test_r007_file_holds_only_the_latest_run(self):
        self.csv_after_run([GOOD, GOOD])
        self.assertEqual(self.csv_after_run([GOOD]), [HEADER, GOOD_LINE])
