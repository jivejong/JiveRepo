import contextlib
import html
import io
import sys
from collections.abc import Callable, Iterable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import zip_longest
from pathlib import Path
from urllib.parse import parse_qs

from .cli import QUOTA_REFUSAL, connect_model, error_lines, one_line
from .comic import CHARACTERS, NarratedModel, reports, stop_report
from .core import SCHEMA_TYPES, RunResult, check_inputs, run
from .model import Field, ModelService

# R-022: bound to the loopback address, the server cannot be reached from elsewhere.
LOOPBACK = "127.0.0.1"
PORT = 8765
STYLE = Path(__file__).with_name("theme.css").read_text(encoding="utf-8")
IMAGE_FOLDER = Path(__file__).parent.parent / "images"
# Only these paths are served from disk, so a request cannot reach another file.
IMAGES = {f"/images/{image}": IMAGE_FOLDER / image for _, image in CHARACTERS}
# If this cannot be loaded, the style sheet falls back to installed fonts.
FONTS = (
    "https://fonts.googleapis.com/css2?family=Bangers"
    "&amp;family=Comic+Neue:wght@700&amp;display=swap"
)
TYPE_LABELS = {
    "string": "string",
    "integer": "integer",
    "decimal": "decimal",
    "boolean": "boolean",
    "date": "date (YYYY-MM-DD)",
    "datetime": "datetime (YYYY-MM-DDTHH:MM:SS)",
    "primary_key": "primary_key (auto 1, 2, 3...)",
}
COLUMN_SCRIPT = """<script>
function addColumn() {
  const container = document.getElementById("columns");
  const template = document.getElementById("column-template");
  const row = template.content.firstElementChild.cloneNode(true);
  container.appendChild(row);
  row.querySelector('input[name="col_name"]').focus();
}
function removeColumn(btn) {
  const container = document.getElementById("columns");
  if (container.children.length > 1) {
    btn.closest(".column-row").remove();
    return;
  }
  const row = btn.closest(".column-row");
  row.querySelector('input[name="col_name"]').value = "";
  row.querySelector('select[name="col_type"]').value = "string";
}
</script>
"""


def first_value(form: dict[str, list[str]], key: str) -> str | None:
    values = form.get(key)
    return values[0] if values else None


def form_columns(form: dict[str, list[str]]) -> list[tuple[str, str]]:
    return list(
        zip_longest(form.get("col_name", []), form.get("col_type", []), fillvalue="")
    )


def type_options(selected_type: str) -> str:
    options = []
    for field_type in SCHEMA_TYPES:
        selected = " selected" if field_type == selected_type else ""
        label = html.escape(TYPE_LABELS[field_type])
        options.append(f'<option value="{field_type}"{selected}>{label}</option>')
    return "".join(options)


def column_row(name: str = "", field_type: str = "string") -> str:
    escaped_name = html.escape(name, quote=True)
    return (
        '<div class="column-row">'
        f'<input name="col_name" value="{escaped_name}" placeholder="Column name" '
        'aria-label="Column name">'
        f'<select name="col_type" aria-label="Data type">'
        f"{type_options(field_type)}</select>"
        '<button type="button" class="col-btn remove-col" '
        'onclick="removeColumn(this)">Remove</button>'
        "</div>\n"
    )


def render_form(
    description: str = "",
    columns: list[tuple[str, str]] | None = None,
    rows: str = "",
) -> str:
    if not columns:
        columns = [("", "string")]
    escaped_desc = html.escape(description, quote=True)
    escaped_rows = html.escape(rows, quote=True)
    rows_html = "".join(
        column_row(name, field_type) for name, field_type in columns
    )
    return f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Canonical Data Maker</title>
<link rel="stylesheet" href="{FONTS}">
<style>
{STYLE}</style>
<h1>Canonical Data Maker</h1>
<form method="post" action="/run#report">
<p><label>Description<br>
<textarea name="description" rows="3" cols="80">{escaped_desc}</textarea></label></p>
<fieldset class="schema-builder">
<legend>Columns</legend>
<div id="columns">
{rows_html}</div>
<p><button type="button" class="col-btn" id="add-column" onclick="addColumn()">+ Add Column</button></p>
</fieldset>
<template id="column-template">
{column_row()}</template>
<p><label>Rows<br><input name="rows" value="{escaped_rows}"></label></p>
<p><button>Generate</button></p>
</form>
{COLUMN_SCRIPT}<div id="report"></div>
"""
# The panels shown during a run are hidden by the part written once it is over.
# The browser follows #report only after the whole page arrives, so a script
# brings the panels into view as the run starts.
OPEN_LIVE = (
    '<div class="live">\n'
    '<script>document.getElementById("report").scrollIntoView()</script>\n'
)
CLOSE_LIVE = "</div>\n<style>.live { display: none; }</style>\n"


def paragraphs(lines: Iterable[str]) -> str:
    # Error text can quote what was typed into the form, so it is escaped.
    return "".join(f'<p class="message">{html.escape(line)}</p>\n' for line in lines)


def render_result(
    result: RunResult, narrator: NarratedModel, fields: list[Field]
) -> str:
    causes = []
    if result.stopped_by_quota:
        causes.append(f"stopped: {QUOTA_REFUSAL}")
    if result.model_failure:
        causes.append(f"error: {one_line(result.model_failure)}")
    stopped = stop_report(result, narrator, paragraphs(causes)) if causes else ""
    return (
        f"{stopped}{reports(result, narrator, fields)}"
        '<p><a href="/download">Download CSV</a></p>\n'
    )


def run_form(
    form: dict[str, list[str]], model: ModelService, show: Callable[[str], None]
) -> tuple[str, str | None]:
    """Returns what to show for a submitted form, plus its CSV if a run took place.

    While a run is in progress, show is given the panel of each step it reaches.
    """
    description = first_value(form, "description")
    columns = form_columns(form)
    rows = first_value(form, "rows")
    inputs = check_inputs(description, None, None, rows, columns=columns)
    if isinstance(inputs, list):
        return paragraphs(error_lines(inputs)), None
    out_stream = io.StringIO()
    narrator = NarratedModel(model, show)
    show(OPEN_LIVE)
    result = run(inputs, narrator, out_stream)
    show(CLOSE_LIVE)
    shown = render_result(result, narrator, inputs.fields)
    return shown, out_stream.getvalue()


class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.send_text("text/html", render_form())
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
        form = parse_qs(body.decode(), keep_blank_values=True)
        description = first_value(form, "description") or ""
        columns = form_columns(form)
        rows = first_value(form, "rows") or ""
        # No Content-Length: the page is written in parts, and closing the
        # connection ends it (D-011).
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.show(render_form(description, columns, rows))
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
