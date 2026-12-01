import html
import io
import sys
from collections.abc import Iterable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl

from .cli import QUOTA_REFUSAL, connect_model, one_line
from .core import RunResult, check_inputs, format_report, run
from .model import ModelService

# R-022: bound to the loopback address, the server cannot be reached from elsewhere.
LOOPBACK = "127.0.0.1"
PORT = 8765
FORM = """<!doctype html>
<meta charset="utf-8">
<title>Data Maker</title>
<h1>Data Maker</h1>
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
    return "".join(f"<p>{html.escape(line)}</p>\n" for line in lines)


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


def run_form(form: dict[str, str], model: ModelService) -> tuple[str, str | None]:
    """Returns what to show for a submitted form, plus its CSV if a run took place."""
    # A blank field is absent from the form; the schema is then checked as empty text.
    inputs = check_inputs(
        form.get("description"), form.get("schema", ""), None, form.get("rows")
    )
    if isinstance(inputs, list):
        return paragraphs(f"error: {message}" for message in inputs), None
    out_stream = io.StringIO()
    result = run(inputs, model, out_stream)
    return render_result(result), out_stream.getvalue()


class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.send_text("text/html", FORM)
        elif self.path == "/download" and self.server.last_csv is not None:
            disposition = "attachment; filename=data.csv"
            self.send_text("text/csv", self.server.last_csv, disposition)
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.path != "/run":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = self.rfile.read(int(self.headers["Content-Length"]))
        shown, csv_text = run_form(dict(parse_qsl(body.decode())), self.server.model)
        if csv_text is not None:
            self.server.last_csv = csv_text
        self.send_text("text/html", FORM + shown)

    def send_text(
        self, content_type: str, text: str, disposition: str | None = None
    ) -> None:
        body = text.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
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
