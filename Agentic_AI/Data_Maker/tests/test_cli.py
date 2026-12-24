import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from data_maker.cli import main
from data_maker.model import Field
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
REPORT = """\
Rows requested: {}
Rows delivered: {}
Schema validation failures: {}
Check (a) ranges failures: {}
Check (b) consistency failures: {}
Check (c) vocabulary failures: {}
Rows judged: {}
Rows rejected: {}
Sample rate: {}%"""


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.out = self.folder / "out" / "residents.csv"

    def run_cli(
        self,
        returned_rows=(),
        verdicts=(),
        refused_call=None,
        repairs=(),
        suggestion="",
        failed_calls=(),
        batches=(),
        **changed_flags,
    ):
        flags = {"description": "adult residents of Ohio", "schema": SCHEMA}
        flags |= {"rows": 10, "out": self.out} | changed_flags
        argv = []
        for flag, value in flags.items():
            # None leaves the flag off the command.
            if value is not None:
                argv += [f"--{flag.replace('_', '-')}", str(value)]
        self.model = FakeModel(
            returned_rows,
            verdicts,
            refused_call,
            repairs,
            suggestion,
            failed_calls,
            batches,
        )
        stdout = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout):
                main(argv, self.model)
        finally:
            self.printed = stdout.getvalue().splitlines()
        # None means the run wrote no CSV.
        if not self.out.exists():
            return None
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

    def test_r002_file_and_inline_schemas_set_the_header_in_schema_order(self):
        schema_file = self.folder / "schema.txt"
        schema_file.write_text(SCHEMA.replace(", ", "\n"), encoding="utf-8-sig")
        lines = self.run_cli(schema=None, schema_file=schema_file)
        self.assertEqual(lines, [HEADER])
        # Removed so the inline run cannot pass on the file the first run left.
        self.out.unlink()
        self.assertEqual(self.run_cli(), [HEADER])

    def test_r002_bad_schema_is_rejected_naming_the_problem(self):
        absent = self.folder / "absent.txt"
        cases = [
            ("'age'", {"schema": "age:integer, age:string"}),
            ("'age'", {"schema": "age:number"}),
            ("'age'", {"schema": "age:Integer"}),
            ("'ts'", {"schema": "ts:DateTime"}),
            ("'id'", {"schema": "id:Primary_Key, name:string"}),
            ("'id2'", {"schema": "id:primary_key, id2:primary_key, name:string"}),
            ("'id'", {"schema": "id:primary_key"}),
            ("'age'", {"schema": "age"}),
            ("':integer'", {"schema": ":integer"}),
            ("no fields", {"schema": " , "}),
            ("absent.txt", {"schema": None, "schema_file": absent}),
        ]
        for named, flags in cases:
            with self.subTest(flags=flags):
                self.assert_rejected(named, **flags)

    def test_r002_schema_file_with_inline_schema_is_rejected(self):
        self.assert_rejected("not allowed with", schema_file="schema.txt")

    def test_r002_field_names_differing_in_letter_case_are_separate(self):
        self.assertEqual(self.run_cli(schema="age:integer, Age:integer"), ["age,Age"])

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

    def test_r005_datetime_validation(self):
        schema = "name:string, created_at:datetime"
        valid = [
            {"name": "A", "created_at": "2024-02-29T23:59:59"},
            {"name": "B", "created_at": "2026-12-31T00:00:00"},
        ]
        invalid = [
            {"name": "C", "created_at": "2026-02-29T12:00:00"},
            {"name": "D", "created_at": "2026-01-01 12:00:00"},
            {"name": "E", "created_at": "2026-01-01"},
            {"name": "F", "created_at": "2026-01-01T24:00:00"},
        ]
        lines = self.run_cli([*valid, *invalid], schema=schema)
        self.assertEqual(
            lines,
            [
                "name,created_at",
                "A,2024-02-29T23:59:59",
                "B,2026-12-31T00:00:00",
            ],
        )

    def test_r034_primary_key_is_contiguous_across_batches_and_omitted_from_model(self):
        schema = "id:primary_key, name:string, age:integer"
        row = {"name": "Ada Quill", "age": "42"}
        lines = self.run_cli([row] * 50, schema=schema, rows=120)
        self.assertEqual(lines[0], "id,name,age")
        ids = [line.split(",")[0] for line in lines[1:]]
        self.assertEqual(ids, [str(number) for number in range(1, 121)])
        expected_fields = [Field("name", "string"), Field("age", "integer")]
        self.assertTrue(self.model.generate_fields)
        self.assertTrue(self.model.judge_fields)
        self.assertTrue(all(f == expected_fields for f in self.model.generate_fields))
        self.assertTrue(all(f == expected_fields for f in self.model.judge_fields))

    def test_r034_primary_key_stays_contiguous_across_drops_repairs_and_position(self):
        schema = "name:string, age:integer, row_id:primary_key"
        rows = [
            {"name": "One", "age": "20"},
            {"name": "BadSchema", "age": "nope"},
            {"name": "Repaired", "age": "-5"},
            {"name": "Dropped", "age": "999"},
            {"name": "Last", "age": "30"},
        ]
        lines = self.run_cli(
            rows,
            schema=schema,
            verdicts=[[], ["a"], ["a"], []],
            repairs=[{"name": "Repaired", "age": "25"}, {}],
        )
        self.assertEqual(
            lines,
            [
                "name,age,row_id",
                "One,20,1",
                "Last,30,2",
                "Repaired,25,3",
            ],
        )
        expected_fields = [Field("name", "string"), Field("age", "integer")]
        self.assertEqual(self.model.repair_fields, [expected_fields, expected_fields])

    def test_r034_primary_key_across_quota_stop_and_r024_regeneration(self):
        schema = "id:primary_key, name:string"
        old = {"name": "old"}
        new = {"name": "new"}
        # Batch 1 (50 rows) generated & judged cleanly (calls 1, 2).
        # Batch 2 (50 rows): call 3 generates, call 4 fails to judge,
        # call 5 regenerates, call 6 judges.
        # Batch 3 (20 rows): call 7 generates, call 8 hits quota refusal.
        with self.assertRaises(SystemExit) as stop:
            self.run_cli(
                schema=schema,
                batches=[[old] * 50, [old] * 50, [new] * 50, [new] * 20],
                failed_calls={4},
                refused_call=8,
                rows=120,
            )
        self.assertEqual(stop.exception.code, 1)
        lines = self.out.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "id,name")
        ids = [line.split(",")[0] for line in lines[1:]]
        self.assertEqual(ids, [str(number) for number in range(1, 121)])
        names = [line.split(",")[1] for line in lines[1:]]
        self.assertEqual(names, ["old"] * 50 + ["new"] * 70)

    def test_r006_r010_quota_stop_keeps_validated_rows_and_prints_the_summary(self):
        # A rejected row adds a repair request right after its judge request, so call
        # 3 is that repair and call 5 judges the second batch.
        returned = [GOOD] * 49 + [GOOD | {"age": "?"}]
        rejects_row_1 = [["a"]]
        cases = [
            (rejects_row_1, 3, 48, "49 judged, 1 rejected, sample rate 100%"),
            (rejects_row_1, 5, 97, "49 judged, 1 rejected, sample rate 100%"),
        ]
        for verdicts, refused_call, written, summary in cases:
            with self.subTest(refused_call=refused_call, summary=summary):
                with self.assertRaises(SystemExit) as stop:
                    self.run_cli(returned, verdicts, refused_call, rows=150)
                self.assertEqual(stop.exception.code, 1)
                lines = self.out.read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines, [HEADER] + [GOOD_LINE] * written)
                refusal = "model service refused the request (rate limit or quota)"
                self.assertEqual(
                    self.printed[-2:], [f"stopped: {refusal}", f"Judging: {summary}"]
                )

    def test_r007_file_holds_only_the_latest_run(self):
        self.run_cli([GOOD, GOOD])
        self.assertEqual(self.run_cli([GOOD]), [HEADER, GOOD_LINE])

    def test_r007_unwritable_path_is_rejected_naming_it(self):
        plain_file = self.folder / "plain.txt"
        plain_file.write_text("")
        cases = [(str(out), out) for out in [plain_file / "residents.csv", self.folder]]
        for named, out in cases:
            with self.subTest(out=out):
                self.assert_rejected(named, out=out)

    def test_r008_up_to_100_rows_every_schema_valid_row_is_judged(self):
        bad = GOOD | {"age": "?"}
        cases = [(50, [GOOD] * 45 + [bad] * 5, 45), (100, [GOOD] * 50, 100)]
        for row_count, returned, judged in cases:
            with self.subTest(row_count=row_count):
                self.run_cli(returned, [["a"]] * 20, rows=row_count)
                self.assertEqual(len(self.model.judged_rows), judged)
                self.assertIn(f"{judged} judged, 20 rejected", self.printed[-1])

    def test_r009_rate_is_fixed_by_the_first_100_schema_valid_rows(self):
        # 49 valid rows a batch, so the third of 20 batches straddles row 100.
        valid = [GOOD | {"name": f"row {number}"} for number in range(49)]
        returned = [*valid, GOOD | {"age": "?"}]
        # (rejections in rows 1 to 100, rate)
        cases = [(0, 10), (5, 10), (10, 10), (11, 20), (21, 40)]
        cases += [(31, 60), (35, 60), (41, 80), (49, 80), (50, 100)]
        for rejections, rate in cases:
            with self.subTest(rejections=rejections):
                # Every sampled row after row 100 is rejected; the rate must not move.
                verdicts = [[]] * (100 - rejections) + [["a"]] * rejections
                lines = self.run_cli(returned, verdicts + [["b"]] * 880, rows=1000)
                sampled = 880 * rate // 100
                self.assertEqual(self.model.judged_rows[:100], (valid * 3)[:100])
                self.assertEqual(
                    self.printed[-1],
                    f"Judging: {100 + sampled} judged, {rejections + sampled} "
                    f"rejected, sample rate {rate}%",
                )
                self.assertEqual(len(lines) - 1, 980 - rejections - sampled)

    def test_r010_closing_line_shows_the_judging_summary(self):
        # The last two runs never pass 100 schema-valid rows, or never exceed N=100.
        cases = [
            (50, [GOOD] * 50, "50 judged, 0 rejected, sample rate 100%"),
            (1000, [GOOD] * 50, "190 judged, 0 rejected, sample rate 10%"),
            (150, [GOOD] * 20, "60 judged, 0 rejected, sample rate 100%"),
            (100, [GOOD] * 50, "100 judged, 0 rejected, sample rate 100%"),
        ]
        for row_count, returned, summary in cases:
            with self.subTest(row_count=row_count):
                self.run_cli(returned, rows=row_count)
                self.assertEqual(self.printed[-1], f"Judging: {summary}")

    def test_r011_rejected_rows_are_absent(self):
        returned = [GOOD | {"name": name} for name in ["Ada", "Bo", "Cy"]]
        # None stands for a row the judge returned no verdict for.
        lines = self.run_cli(returned, [["c"], [], None])
        self.assertEqual(lines[1:], [GOOD_LINE.replace("Ada Quill", "Bo")])
        self.assertIn("3 judged, 2 rejected", self.printed[-1])

    def test_r011_r013_r014_a_repair_is_written_only_if_changed_and_schema_valid(self):
        rejected = GOOD | {"age": "-5"}
        cases = [
            (GOOD | {"age": "40"}, [GOOD_LINE.replace("42", "40")]),
            (GOOD | {"age": "40.5"}, []),
            # A different spelling that writes the same CSV line as the rejected row.
            (rejected | {"registered": "true"}, []),
        ]
        for repair, written in cases:
            with self.subTest(repair=repair):
                lines = self.run_cli([rejected], [["a"]], repairs=[repair])
                self.assertEqual(lines[1:], written)
                self.assertIn("1 judged, 1 rejected", self.printed[-1])

    def test_r013_each_rejected_row_gets_exactly_one_repair_request(self):
        returned = [GOOD | {"name": f"row {number}"} for number in range(10)]
        # Every repair fails. The row with no verdict (None) has nothing to repair.
        lines = self.run_cli(returned, [["a"], [], ["b", "c"], None])
        self.assertEqual(
            self.model.repair_requests,
            [(returned[0], ["a"]), (returned[2], ["b", "c"])],
        )
        self.assertEqual(len(lines) - 1, 7)

    def test_r015_report_shows_the_row_counts_and_each_failure_count(self):
        bad = GOOD | {"age": "?"}
        # The second run has one generated row and one repair that fail the schema.
        verdicts = [["a", "b"], ["a", "c"], None]
        repairs = [{}, GOOD | {"age": "40"}]
        cases = [
            (1000, [GOOD] * 47 + [bad] * 3, [], [], (940, 60, 0, 0, 0, 184, 0, 10)),
            (10, [GOOD] * 9 + [bad], verdicts, repairs, (7, 2, 2, 1, 1, 9, 3, 100)),
        ]
        for row_count, returned, scripted, repaired, counts in cases:
            with self.subTest(row_count=row_count):
                self.run_cli(returned, scripted, repairs=repaired, rows=row_count)
                report = REPORT.format(row_count, *counts).splitlines()
                self.assertEqual(self.printed[:-1], report)

    def test_r015_r016_report_file_matches_the_latest_terminal_report(self):
        report_file = self.out.with_name("residents.report.txt")
        self.run_cli([GOOD] * 20, rows=20)
        written = report_file.read_text(encoding="utf-8").splitlines()
        self.assertEqual(written, self.printed[:-1])
        # A second run to the same path, cut short at its judge request.
        with self.assertRaises(SystemExit):
            self.run_cli([GOOD] * 10, refused_call=2)
        report = REPORT.format(10, 10, 0, 0, 0, 0, 0, 0, 100).splitlines()
        self.assertEqual(self.printed[:-2], report)
        self.assertEqual(report_file.read_text(encoding="utf-8").splitlines(), report)

    def test_r017_suggestion_prints_one_schema_line_and_writes_no_csv(self):
        census = "census of Minas Tirith residents"
        for suggestion in ["name:string, age:integer", "name : string\nage:integer\n"]:
            with self.subTest(suggestion=suggestion):
                lines = self.run_cli(
                    schema=None, out=None, description=census, suggestion=suggestion
                )
                self.assertEqual(self.printed, ["name:string, age:integer"])
                self.assertIsNone(lines)
        # With --out given, suggestion mode still writes nothing there.
        self.assertIsNone(self.run_cli(schema=None, suggestion="name:string"))

    def test_r017_unusable_suggestion_or_missing_row_count_prints_no_schema(self):
        cases = [
            ("suggested schema", {"suggestion": "name:string, name:date"}),
            ("suggested schema", {"suggestion": "name:text"}),
            ("suggested schema", {"suggestion": ""}),
            ("allowed range: 10 to 100000", {"rows": None}),
            ("description", {"description": ""}),
        ]
        for named, flags in cases:
            with self.subTest(flags=flags):
                self.assert_rejected(named, schema=None, **flags)
                self.assertEqual(self.printed, [])

    def test_r018_printed_suggestion_works_as_the_inline_schema(self):
        self.run_cli(schema=None, suggestion="name:string, age:integer")
        [printed] = self.printed
        self.assertEqual(self.run_cli(schema=printed), ["name,age"])
        edited = printed.replace(", age:integer", "")
        self.assertEqual(self.run_cli(schema=edited), ["name"])

    def test_r023_r024_a_failure_in_the_further_attempt_stops_the_run(self):
        kept, lost = [GOOD] * 50, [GOOD | {"name": "lost"}] * 50
        # Call 3 generates the second batch and call 4 judges it. A failed generation
        # request gets no further attempt; a failed judging request gets one.
        for failed_calls in [{3}, {4, 5}, {4, 6}]:
            with self.subTest(failed_calls=failed_calls):
                stderr, batches = io.StringIO(), [kept, lost, lost]
                captured = contextlib.redirect_stderr(stderr)
                with captured, self.assertRaises(SystemExit) as stop:
                    self.run_cli(batches=batches, failed_calls=failed_calls, rows=100)
                self.assertEqual(stop.exception.code, 1)
                # No request follows the one that ends the run.
                self.assertEqual(self.model.calls, max(failed_calls))
                self.assertEqual(
                    stderr.getvalue().splitlines(), ["error: scripted model failure"]
                )
                report = REPORT.format(100, 50, 0, 0, 0, 0, 50, 0, 100).splitlines()
                self.assertEqual(self.printed[:-1], report)
                self.assertIn("50 judged, 0 rejected", self.printed[-1])
                lines = self.out.read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines[1:], [GOOD_LINE] * 50)

    def test_r024_a_failed_judging_request_replaces_every_unwritten_row(self):
        bad = GOOD | {"age": "?"}
        lost = GOOD | {"name": "lost"}
        full, lost_full = [GOOD] * 50, [lost] * 50
        # (rows, generated batches, failed calls, counts asked for, written, judged)
        cases = [
            (10, [[lost] * 7 + [bad] * 3, [GOOD] * 7], {2}, [10, 7], 7, 7),
            # Two failures with a success between them get a further attempt each.
            (100, [lost_full, full, lost_full, full], {2, 6}, [50] * 4, 100, 100),
            # A sampled request: the rows never sent to the judge are replaced too.
            (150, [full, full, lost_full, full], {6}, [50] * 4, 150, 105),
        ]
        for row_count, batches, failed_calls, asked, written, judged in cases:
            with self.subTest(row_count=row_count, failed_calls=failed_calls):
                lines = self.run_cli(
                    batches=batches, failed_calls=failed_calls, rows=row_count
                )
                self.assertEqual(self.model.requested_counts, asked)
                self.assertEqual(lines[1:], [GOOD_LINE] * written)
                self.assertIn(f"{judged} judged, 0 rejected", self.printed[-1])

    def test_r006_r024_quota_stop_in_the_further_attempt_keeps_validated_rows(self):
        old, new = GOOD | {"name": "old"}, GOOD | {"name": "new"}
        # Call 2 fails to judge, call 3 generates again, and call 4 judges again.
        for refused_call, written in [(3, "old"), (4, "new")]:
            with self.subTest(refused_call=refused_call):
                with self.assertRaises(SystemExit) as stop:
                    self.run_cli(
                        batches=[[old] * 10, [new] * 10],
                        failed_calls={2},
                        refused_call=refused_call,
                    )
                self.assertEqual(stop.exception.code, 1)
                lines = self.out.read_text(encoding="utf-8").splitlines()
                line = GOOD_LINE.replace("Ada Quill", written)
                self.assertEqual(lines[1:], [line] * 10)
                self.assertIn("0 judged, 0 rejected", self.printed[-1])
