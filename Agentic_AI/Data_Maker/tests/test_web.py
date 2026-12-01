import contextlib
import io
import socket
import threading
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from data_maker.web import create_server, run_form
from tests.fake_model import FakeModel
from tests.test_cli import GOOD, GOOD_LINE, HEADER, REPORT, SCHEMA

IMAGE_FOLDER = Path(__file__).parent.parent / "images"
FORM_INPUT = {"description": "adult residents of Ohio", "schema": SCHEMA, "rows": "10"}


def watch_steps(rows="10", **model_script):
    """Runs the form, noting the latest part of the page at each model request.

    Returns every part shown during the run, then the one noted for each request.
    """
    model = FakeModel([GOOD], **model_script)
    shown, at_each_request = [], []
    count_call = model.count_call

    def note_the_page_then_count_the_call():
        at_each_request.append(shown[-1])
        count_call()

    model.count_call = note_the_page_then_count_the_call
    run_form(FORM_INPUT | {"rows": rows}, model, shown.append)
    return shown, at_each_request


class WebTest(unittest.TestCase):
    def start_server(self, refused_call=None):
        self.model = FakeModel([GOOD], refused_call=refused_call)
        self.server = create_server(self.model, 0)
        threading.Thread(target=self.server.serve_forever).start()
        # Cleanups run last first: stop serving, then close the socket.
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.host, self.port = self.server.server_address

    def fetch(self, path, form=None):
        body = None if form is None else urlencode(form).encode()
        # The server logs each request to stderr.
        with contextlib.redirect_stderr(io.StringIO()):
            with urlopen(f"http://{self.host}:{self.port}{path}", body) as response:
                return response.headers, response.read()

    def request(self, path, form=None):
        headers, body = self.fetch(path, form)
        return headers, body.decode("utf-8")

    def submit(self, **changed_fields):
        return self.request("/run", FORM_INPUT | changed_fields)[1]

    def test_r019_r021_valid_form_runs_and_shows_the_report(self):
        self.start_server()
        page = self.submit(rows=500)
        report = REPORT.format(500, 10, 0, 0, 0, 0, 10, 0, 100)
        self.assertIn(f"<pre>{report}</pre>", page)

    def test_r019_invalid_input_is_shown_and_nothing_is_generated(self):
        self.start_server()
        self.assertIn("allowed range: 10 to 100000", self.submit(rows=9))
        self.assertEqual(self.model.calls, 0)

    def test_r020_finished_run_offers_its_csv_as_a_download(self):
        self.start_server()
        self.assertIn('href="/download"', self.submit())
        headers, text = self.request("/download")
        self.assertEqual(
            headers["Content-Disposition"], "attachment; filename=data.csv"
        )
        self.assertEqual(text.splitlines(), [HEADER, GOOD_LINE])

    def test_r020_quota_stop_names_the_refusal_and_keeps_validated_rows(self):
        # Call 3 is the second batch, after the first was generated and judged.
        self.start_server(refused_call=3)
        page = self.submit(rows=100)
        self.assertIn("model service refused the request (rate limit or quota)", page)
        text = self.request("/download")[1]
        self.assertEqual(text.splitlines(), [HEADER, GOOD_LINE])

    def test_r022_page_loads_from_a_server_bound_to_loopback_only(self):
        self.start_server()
        self.assertIn('action="/run#report"', self.request("/")[1])
        self.assertEqual(self.host, "127.0.0.1")

    def test_r025_a_second_server_fails_and_the_first_keeps_serving(self):
        self.start_server()
        with self.assertRaises(OSError):
            create_server(self.model, self.port)
        self.assertIn('action="/run#report"', self.request("/")[1])

    def test_r027_the_tab_title_and_heading_name_the_tool(self):
        self.start_server()
        page = self.request("/")[1]
        self.assertIn("<title>Canonical Data Maker</title>", page)
        self.assertIn("<h1>Canonical Data Maker</h1>", page)

    def test_r028_r033_only_the_character_images_are_served(self):
        self.start_server()
        for name in ("stanLee.png", "comicBookGuy.png", "Mr_Burns.png"):
            headers, body = self.fetch(f"/images/{name}")
            self.assertEqual(headers["Content-Type"], "image/png")
            self.assertEqual(body, (IMAGE_FOLDER / name).read_bytes())
        with self.assertRaises(HTTPError) as caught:
            self.fetch("/images/other.png")
        caught.exception.close()
        self.assertEqual(caught.exception.code, 404)

    def test_r028_each_step_is_shown_before_its_request_is_made(self):
        at_each_request = watch_steps(verdicts=[["a"]])[1]
        steps = [
            ("stanLee.png", "Stan Lee is generating"),
            ("comicBookGuy.png", "Comic Book Guy is judging"),
            ("comicBookGuy.png", "Comic Book Guy is retconning"),
        ]
        self.assertEqual(len(at_each_request), len(steps))
        for panel, (image, words) in zip(at_each_request, steps):
            self.assertIn(f'src="/images/{image}"', panel)
            self.assertIn(words, panel)

    def test_r028_a_shown_character_stays_on_the_page_until_the_run_ends(self):
        # Two batches, so generating and judging each happen twice.
        shown = watch_steps(rows="100", verdicts=[["a"]])[0]
        page = "".join(shown)
        for action in ("is generating", "is judging", "is retconning"):
            self.assertEqual(page.count(action), 1)
        # The one thing that hides the panels is written last, after the run.
        self.assertEqual(page.count("display: none"), 1)
        self.assertIn("display: none", shown[-1])

    def test_r028_a_run_with_no_repair_request_shows_no_repair_step(self):
        shown = watch_steps()[0]
        self.assertNotIn("retconning", "".join(shown))

    def test_r028_a_run_finishes_after_the_browser_closes(self):
        self.start_server()
        browser_closed = threading.Event()
        count_call = self.model.count_call

        def count_the_call_once_the_browser_has_closed():
            browser_closed.wait(timeout=5)
            count_call()

        self.model.count_call = count_the_call_once_the_browser_has_closed
        # Several parts of the page are still unwritten when the browser closes.
        body = urlencode(FORM_INPUT | {"rows": "500"}).encode()
        head = f"POST /run HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n".encode()
        with contextlib.redirect_stderr(io.StringIO()):
            address = (self.host, self.port)
            with socket.create_connection(address, timeout=2) as browser:
                browser.sendall(head + body)
                browser.recv(1)  # times out unless the page starts during the run
            browser_closed.set()
            deadline = time.monotonic() + 5
            while self.server.last_csv is None and time.monotonic() < deadline:
                time.sleep(0.01)
        text = self.request("/download")[1]
        self.assertEqual(text.splitlines(), [HEADER] + [GOOD_LINE] * 10)
