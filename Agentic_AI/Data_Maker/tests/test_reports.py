import unittest

from data_maker.model import Usage
from data_maker.web import run_form
from tests.fake_model import FakeModel
from tests.test_cli import GOOD, REPORT
from tests.test_web import FORM_INPUT

BOB = GOOD | {"name": "Bob Reed", "age": "-5"}
CY = GOOD | {"name": "Cy Moss"}
DEE = GOOD | {"name": "Dee Park"}
FIXED_BOB = BOB | {"age": "40"}
# Input, output, thinking, and total tokens of one reply each.
WRITING = Usage(900, 600, 0, 1500)
JUDGING = Usage(400, 50, 10, 460)
REPAIRING = Usage(200, 30, 5, 235)


def run_page(rows="10", form_overrides=None, **model_script):
    """Runs the form against the stand-in model; returns the results and the model."""
    model = FakeModel([GOOD], **model_script)
    form = FORM_INPUT | {"rows": [rows]} | (form_overrides or {})
    page = run_form(form, model, lambda part: None)[0]
    return page, model


def section(page, heading):
    """Returns the part of the results from a report's heading to its end."""
    start = page.index(f"<h2>{heading}</h2>")
    return page[start : page.index("</section>", start)]


class ReportTest(unittest.TestCase):
    def test_r031_stan_lee_states_the_rows_requested_and_delivered(self):
        report = section(run_page()[0], "Generation Report")
        self.assertIn('src="/images/stanLee.png"', report)
        self.assertIn("asked for 10 rows", report)
        self.assertIn("1 row made it to print", report)

    def test_r029_r031_no_model_request_is_made_for_a_remark(self):
        model = run_page()[1]
        self.assertEqual(model.calls, 2)  # one generation and one judging request

    def test_r029_the_report_shows_comic_book_guy_and_every_field(self):
        report = section(run_page()[0], "Data Quality Report")
        self.assertIn('src="/images/comicBookGuy.png"', report)
        fields = REPORT.format(10, 1, 0, 0, 0, 0, 1, 0, 100)
        self.assertIn(f"<pre>{fields}</pre>", report)

    def test_r029_the_remark_states_the_rows_judged_and_rejected(self):
        page = run_page(batches=[[GOOD, BOB]], verdicts=[[], ["a"]])[0]
        report = section(page, "Data Quality Report")
        self.assertIn("judged 2 rows and rejected 1 row", report)

    def test_r029_the_remark_names_a_failed_check_and_a_value_of_that_row(self):
        # The schema's first field is name.
        page = run_page(batches=[[GOOD, BOB]], verdicts=[[], ["b"]])[0]
        report = section(page, "Data Quality Report")
        self.assertIn("check (b) consistency", report)
        self.assertIn("Bob Reed", report)
        self.assertNotIn("Ada Quill", report)

    def test_r029_with_no_rejected_rows_the_remark_says_so(self):
        report = section(run_page()[0], "Data Quality Report")
        self.assertIn("rejected none", report)

    def test_r030_the_report_shows_comic_book_guy_with_a_remark(self):
        report = section(run_page(verdicts=[["a"]])[0], "Retcon Report")
        self.assertIn('src="/images/comicBookGuy.png"', report)
        self.assertIn('<p class="bubble">', report)

    def test_r030_retconned_and_dropped_rows_add_up_to_the_rejected_rows(self):
        page = run_page(
            batches=[[GOOD, BOB, CY]],
            verdicts=[[], ["a"], ["c"]],
            repairs=[FIXED_BOB, {}],
        )[0]
        self.assertIn("Rows rejected: 2", page)
        report = section(page, "Retcon Report")
        self.assertIn("Rows retconned: 1", report)
        self.assertIn("Rows dropped: 1", report)

    def test_r030_each_listed_row_shows_its_failed_checks_and_outcome(self):
        page = run_page(
            batches=[[BOB, GOOD, CY, DEE]],
            verdicts=[["a", "b"], ["a"], ["c"], None],
            repairs=[FIXED_BOB, GOOD | {"age": "old"}, CY],
        )[0]
        entries = section(page, "Retcon Report").split("<li>")[1:]
        self.assertEqual(len(entries), 4)
        self.assertIn("(a) ranges, (b) consistency", entries[0])
        self.assertIn("Retconned", entries[0])
        self.assertIn("age: <del>-5</del> &rarr; <ins>40</ins>", entries[0])
        self.assertEqual(entries[0].count("<del>"), 1)
        self.assertIn("Dropped: its repair failed the schema check", entries[1])
        self.assertIn("Dropped: its repair changed nothing", entries[2])
        self.assertIn("Dropped: the judge returned no verdict", entries[3])

    def test_r030_only_the_first_20_rejected_rows_are_listed(self):
        rows = [GOOD | {"name": f"Person {number}."} for number in range(1, 26)]
        page = run_page(rows="25", batches=[rows], verdicts=[["a"]] * 25)[0]
        report = section(page, "Retcon Report")
        self.assertEqual(report.count("<li>"), 20)
        self.assertIn("Person 20.", report)
        self.assertNotIn("Person 21.", report)
        self.assertIn("Rejected rows not listed here: 5", report)

    def test_r030_with_no_rejected_rows_there_is_nothing_to_retcon(self):
        report = section(run_page()[0], "Retcon Report")
        self.assertIn("nothing to retcon", report)

    def test_r030_row_values_holding_markup_are_shown_as_text(self):
        marked = BOB | {"name": "<script>x</script>"}
        repaired = marked | {"name": "<b>Bob</b>"}
        page = run_page(batches=[[marked]], verdicts=[["a"]], repairs=[repaired])[0]
        self.assertNotIn("<script>", page)
        self.assertNotIn("<b>", page)
        self.assertIn("&lt;script&gt;x&lt;/script&gt;", page)
        self.assertIn("&lt;b&gt;Bob&lt;/b&gt;", page)

    def test_r030_a_row_left_unrepaired_by_a_stopped_run_is_listed_as_dropped(self):
        # Call 3 is the repair request.
        page = run_page(verdicts=[["a"]], refused_call=3)[0]
        report = section(page, "Retcon Report")
        self.assertIn("Dropped: the run stopped before its repair", report)
        self.assertIn("Rows dropped: 1", report)

    def assert_delivered_by(self, image, **model_script):
        with self.subTest(**model_script):
            report = section(run_page(**model_script)[0], "The Run Stopped")
            self.assertIn(f'src="/images/{image}"', report)

    def test_r032_stan_lee_delivers_a_stopped_generation_request(self):
        self.assert_delivered_by("stanLee.png", failed_calls=(1,))
        self.assert_delivered_by("stanLee.png", refused_call=1)
        # Call 2, judging, fails, and so does call 3, the further generation.
        self.assert_delivered_by("stanLee.png", failed_calls=(2, 3))

    def test_r032_comic_book_guy_delivers_a_stopped_judging_or_repair_request(self):
        # Call 2 is judging and call 4 the judging of the regenerated rows.
        self.assert_delivered_by("comicBookGuy.png", failed_calls=(2, 4))
        self.assert_delivered_by("comicBookGuy.png", refused_call=2)
        # Call 3 is the repair request.
        rejected = [["a"]]
        self.assert_delivered_by(
            "comicBookGuy.png", verdicts=rejected, failed_calls=(3,)
        )
        self.assert_delivered_by(
            "comicBookGuy.png", verdicts=rejected, refused_call=3
        )

    def test_r032_the_cause_is_named_and_the_message_makes_no_request(self):
        causes = [
            ({"failed_calls": (1,)}, "error: scripted model failure"),
            ({"refused_call": 1}, "stopped: model service refused the request"),
        ]
        for model_script, cause in causes:
            with self.subTest(cause=cause):
                page, model = run_page(**model_script)
                self.assertIn(cause, section(page, "The Run Stopped"))
                self.assertEqual(model.calls, 1)

    def test_r032_a_completed_run_shows_no_error_message(self):
        self.assertNotIn("The Run Stopped", run_page()[0])
        # One failed judging request, recovered under R-024.
        self.assertNotIn("The Run Stopped", run_page(failed_calls=(2,))[0])

    def test_r032_a_form_error_is_shown_without_a_character(self):
        page = run_page(rows="9")[0]
        self.assertIn("allowed range", page)
        self.assertNotIn("<img", page)

    def assert_token_rows(self, page, *rows):
        """Checks rows of the token table, each a name and its five numbers."""
        report = section(page, "Token Usage Report")
        for name, *numbers in rows:
            cells = "".join(f"<td>{number}</td>" for number in numbers)
            self.assertIn(f'<tr><th scope="row">{name}</th>{cells}</tr>', report)

    def test_r033_the_report_shows_the_usage_of_each_step_and_of_the_run(self):
        # Two batches of one row; the first row is rejected and repaired.
        usages = [WRITING, JUDGING, REPAIRING, WRITING, JUDGING]
        page = run_page(rows="100", verdicts=[["a"]], usages=usages)[0]
        self.assert_token_rows(
            page,
            ("Generating", "2", "1,800", "1,200", "0", "3,000"),
            ("Judging", "2", "800", "100", "20", "920"),
            ("Repairing", "1", "200", "30", "5", "235"),
            ("Run total", "5", "2,800", "1,330", "25", "4,155"),
        )

    def test_r033_a_reply_that_fails_still_has_its_tokens_counted(self):
        page = run_page(failed_calls=(1,), usages=[WRITING])[0]
        self.assert_token_rows(page, ("Generating", "1", "900", "600", "0", "1,500"))

    def test_r033_a_request_without_a_count_is_a_request_with_no_tokens(self):
        page = run_page(refused_call=2, usages=[WRITING, None])[0]
        self.assert_token_rows(
            page,
            ("Judging", "1", "0", "0", "0", "0"),
            ("Run total", "2", "900", "600", "0", "1,500"),
        )

    def test_r033_a_stopped_run_shows_the_usage_up_to_the_stop(self):
        page = run_page(refused_call=3, rows="100", usages=[WRITING, JUDGING])[0]
        self.assertIn("The Run Stopped", page)
        self.assert_token_rows(page, ("Run total", "3", "1,300", "650", "10", "1,960"))

    def test_r033_each_run_reports_only_its_own_usage(self):
        model = FakeModel([GOOD], usages=[WRITING, JUDGING, REPAIRING, JUDGING])
        run_form(FORM_INPUT, model, lambda part: None)
        page = run_form(FORM_INPUT, model, lambda part: None)[0]
        self.assert_token_rows(page, ("Run total", "2", "600", "80", "15", "695"))

    def test_r029_r030_r034_reports_omit_primary_key_from_rejected_row_display(self):
        form_overrides = {
            "col_name": ["id", "name", "age"],
            "col_type": ["primary_key", "string", "integer"],
        }
        bad = {"name": "Bob Reed", "age": "-5"}
        fixed = {"name": "Bob Reed", "age": "40"}
        page = run_page(
            form_overrides=form_overrides,
            batches=[[bad]],
            verdicts=[["a"]],
            repairs=[fixed],
        )[0]
        quality = section(page, "Data Quality Report")
        self.assertIn("whose name is &quot;Bob Reed&quot;", quality)
        self.assertNotIn("&quot;None&quot;", quality)
        retcon = section(page, "Retcon Report")
        self.assertIn("name: Bob Reed, age: -5", retcon)
        self.assertIn("age: <del>-5</del> &rarr; <ins>40</ins>", retcon)
        self.assertNotIn("id: None", retcon)

    def test_r033_mr_burns_states_the_total_and_makes_no_request(self):
        page, model = run_page(usages=[WRITING, JUDGING])
        report = section(page, "Token Usage Report")
        self.assertIn('src="/images/Mr_Burns.png"', report)
        self.assertIn("1,960 tokens", report.split("</p>")[0])
        self.assertEqual(model.calls, 2)
