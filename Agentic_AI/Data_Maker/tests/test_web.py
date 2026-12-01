import contextlib
import io
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from data_maker.web import create_server
from tests.fake_model import FakeModel
from tests.test_cli import GOOD, GOOD_LINE, HEADER, REPORT, SCHEMA

IMAGE_FOLDER = Path(__file__).parent.parent / "images"


class WebTest(unittest.TestCase):
    def start_server(self, refused_call=None):
        self.model = FakeModel([GOOD], refused_call=refused_call)
        server = create_server(self.model, 0)
        threading.Thread(target=server.serve_forever).start()
        # Cleanups run last first: stop serving, then close the socket.
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.host, self.port = server.server_address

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
        form = {"description": "adult residents of Ohio", "schema": SCHEMA, "rows": 10}
        return self.request("/run", form | changed_fields)[1]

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
        self.assertIn('action="/run"', self.request("/")[1])
        self.assertEqual(self.host, "127.0.0.1")

    def test_r025_a_second_server_fails_and_the_first_keeps_serving(self):
        self.start_server()
        with self.assertRaises(OSError):
            create_server(self.model, self.port)
        self.assertIn('action="/run"', self.request("/")[1])

    def test_r027_the_tab_title_and_heading_name_the_tool(self):
        self.start_server()
        page = self.request("/")[1]
        self.assertIn("<title>Canonical Data Maker</title>", page)
        self.assertIn("<h1>Canonical Data Maker</h1>", page)

    def test_r028_only_the_two_character_images_are_served(self):
        self.start_server()
        for name in ("stanLee.png", "comicBookGuy.png"):
            headers, body = self.fetch(f"/images/{name}")
            self.assertEqual(headers["Content-Type"], "image/png")
            self.assertEqual(body, (IMAGE_FOLDER / name).read_bytes())
        with self.assertRaises(HTTPError) as caught:
            self.fetch("/images/other.png")
        caught.exception.close()
        self.assertEqual(caught.exception.code, 404)
