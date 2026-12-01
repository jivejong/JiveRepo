import contextlib
import html
import io
import sys
from collections.abc import Callable, Iterable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl

from .cli import QUOTA_REFUSAL, connect_model, error_lines, one_line
from .core import RunResult, check_inputs, format_report, run
from .model import Field, ModelService

# R-022: bound to the loopback address, the server cannot be reached from elsewhere.
LOOPBACK = "127.0.0.1"
PORT = 8765
STYLE = Path(__file__).with_name("theme.css").read_text(encoding="utf-8")
IMAGE_FOLDER = Path(__file__).parent.parent / "images"
# Only these paths are served from disk, so a request cannot reach another file.
IMAGES = {
    f"/images/{name}": IMAGE_FOLDER / name
    for name in ("stanLee.png", "comicBookGuy.png")
}
# If this cannot be loaded, the style sheet falls back to installed fonts.
FONTS = (
    "https://fonts.googleapis.com/css2?family=Bangers"
    "&amp;family=Comic+Neue:wght@700&amp;display=swap"
)
FORM = f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Canonical Data Maker</title>
<link rel="stylesheet" href="{FONTS}">
<style>
{STYLE}</style>
<h1>Canonical Data Maker</h1>
<form method="post" action="/run">
<p><label>Description<br>
<textarea name="description" rows="3" cols="80"></textarea></label></p>
<p><label>Schema (name:type, ...)<br>
<textarea name="schema" rows="5" cols="80"></textarea></label></p>
<p><label>Rows<br><input name="rows"></label></p>
<p><button>Generate</button></p>
</form>
"""


def paragraphs(lines: Iterable[str]) -> str:
    # Error text can quote what was typed into the form, so it is escaped.
    return "".join(f'<p class="message">{html.escape(line)}</p>\n' for line in lines)


def render_result(result: RunResult) -> str:
    messages = []
    if result.stopped_by_quota:
        messages.append(f"stopped: {QUOTA_REFUSAL}")
    if result.model_failure:
        messages.append(f"error: {one_line(result.model_failure)}")
    return (
        f"{paragraphs(messages)}<pre>{format_report(result)}</pre>\n"
        '<p><a href="/download">Download CSV</a></p>\n'
    )


def step_panel(image: str, name: str, action: str) -> str:
    return (
        f'<figure class="step"><img src="/images/{image}" alt="{name}">'
        f'<figcaption class="bubble">{name} is {action}...</figcaption></figure>\n'
    )


# R-028: what the page shows while each kind of request is in progress.
GENERATING = step_panel("stanLee.png", "Stan Lee", "generating rows")
JUDGING = step_panel("comicBookGuy.png", "Comic Book Guy", "judging the rows")
REPAIRING = step_panel("comicBookGuy.png", "Comic Book Guy", "retconning rejected rows")
# The panels sit on a stage, which is hidden once the run is over.
OPEN_STAGE = '<div class="stage">\n'
CLOSE_STAGE = "</div>\n<style>.stage { display: none; }</style>\n"


class NarratedModel:
    """Shows the step each request belongs to, then passes it to the model (D-011)."""

    def __init__(self, model: ModelService, show: Callable[[str], None]):
        self.model = model
        self.show = show
        self.panel = None

    def show_step(self, panel: str) -> None:
        # Repairs come one request per row, so a panel is shown only on a change.
        if panel != self.panel:
            self.show(panel)
            self.panel = panel

    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]:
        self.show_step(GENERATING)
        return self.model.generate(description, fields, n)

    def judge(
        self, description: str, fields: list[Field], rows: list[dict]
    ) -> list[list[str] | None]:
        self.show_step(JUDGING)
        return self.model.judge(description, fields, rows)

    def repair(
        self,
        description: str,
        fields: list[Field],
        row: dict,
        failed_checks: list[str],
    ) -> dict:
        self.show_step(REPAIRING)
        return self.model.repair(description, fields, row, failed_checks)


def run_form(
    form: dict[str, str], model: ModelService, show: Callable[[str], None]
) -> tuple[str, str | None]:
    """Returns what to show for a submitted form, plus its CSV if a run took place.

    While a run is in progress, show is given the panel of each step.
    """
    # A blank field is absent from the form; the schema is then checked as empty text.
    inputs = check_inputs(
        form.get("description"), form.get("schema", ""), None, form.get("rows")
    )
    if isinstance(inputs, list):
        return paragraphs(error_lines(inputs)), None
    out_stream = io.StringIO()
    show(OPEN_STAGE)
    result = run(inputs, NarratedModel(model, show), out_stream)
    show(CLOSE_STAGE)
    return render_result(result), out_stream.getvalue()


class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.send_text("text/html", FORM)
        elif self.path == "/download" and self.server.last_csv is not None:
            disposition = "attachment; filename=data.csv"
            self.send_text("text/csv", self.server.last_csv, disposition)
        elif self.path in IMAGES:
            self.send_body("image/png", IMAGES[self.path].read_bytes())
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.path != "/run":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = self.rfile.read(int(self.headers["Content-Length"]))
        form = dict(parse_qsl(body.decode()))
        # No Content-Length: the page is written in parts, and closing the
        # connection ends it (D-011).
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.show(FORM)
        shown, csv_text = run_form(form, self.server.model, self.show)
        if csv_text is not None:
            self.server.last_csv = csv_text
        self.show(shown)

    def show(self, part: str) -> None:
        """Writes one part of a page, if the browser is still there."""
        # R-028: a closed browser must not end the run, so a failed write is ignored.
        with contextlib.suppress(OSError):
            self.wfile.write(part.encode("utf-8"))

    def send_text(
        self, content_type: str, text: str, disposition: str | None = None
    ) -> None:
        body = text.encode("utf-8")
        self.send_body(f"{content_type}; charset=utf-8", body, disposition)

    def send_body(
        self, content_type: str, body: bytes, disposition: str | None = None
    ) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if disposition:
            self.send_header("Content-Disposition", disposition)
        self.end_headers()
        self.wfile.write(body)


class WebServer(ThreadingHTTPServer):
    # R-025: with reuse on, Windows lets a second server bind a port already in use.
    allow_reuse_address = False


def create_server(model: ModelService, port: int) -> WebServer:
    server = WebServer((LOOPBACK, port), WebHandler)
    server.model = model
    server.last_csv = None
    return server


def main() -> None:
    model = connect_model()
    try:
        server = create_server(model, PORT)
    except OSError as failure:
        sys.exit(
            f"error: cannot start the web UI on {LOOPBACK}:{PORT}: {failure.strerror}"
        )
    server.serve_forever()


if __name__ == "__main__":
    main()
