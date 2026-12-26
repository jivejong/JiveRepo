# Canonical Data Maker

An LLM-backed generator of synthetic single-table datasets for development work, for when real data holds personal information or does not exist (a fictional domain). You describe the domain and give a schema; the model writes the rows, judges them for realism, and gets one chance to fix each row it rejects. A comic shop critic reviews the batches and is rarely impressed.

It runs from the command line or as a comic book themed web page on your own machine.

What it shows: a generate, judge, and repair pipeline with local checks between model calls, sampled judging to control cost, and tests that run offline.

## Design and architecture

```text
description + schema + row count
        |
        v
generate a batch -> schema check -> judge -> one repair per rejected row -> CSV + report
```

1. **Generate.** Rows are requested in batches of 50.
2. **Schema check.** A row with a missing field, an extra field, or a value that does not parse as its type is dropped. This check runs locally.
3. **Judge.** The model checks each judged row for (a) ranges, (b) consistency within the row, and (c) vocabulary that suits the domain. Where the description states no range, the model uses its own knowledge.
4. **Repair.** Each rejected row with a failed check gets one repair attempt. The repair is kept only if it passes the schema check and changes the row. It is not judged again.

Primary keys are numbered locally, not by the model, so they stay unbroken across batches and dropped rows.

The first 100 schema-valid rows are all judged. The number rejected among them then fixes the sample rate for the rest of the run:

| Rejected in the first 100 | Share of later rows judged |
| --- | --- |
| 0 to 10 | 10% |
| 11 to 20 | 20% |
| 21 to 30 | 40% |
| 31 to 40 | 60% |
| 41 to 49 | 80% |
| 50 or more | 100% |

## Quick start

From this folder, create a file named `.env` that holds your key. Git ignores it.

```text
GEMINI_API_KEY=your-key
```

Then start the web page. `uv run` installs the one dependency, `google-genai`, on first use.

```powershell
uv run --env-file .env python -m data_maker.web
```

Open <http://127.0.0.1:8765>.

## Requirements

- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/)
- A Gemini API key. The app uses `gemini-3.1-flash-lite`.
- Network access

## Usage

### Web page

Enter a description and a row count, build the schema one column at a time (a name and a type, with **+ Add Column** and **Remove**), and click **Generate**.

While the run is in progress, a panel appears for each step it reaches. When it ends, the panels give way to these reports and a CSV download:

| Report | Presented by | Shows |
| --- | --- | --- |
| Generation Report | Stan Lee | Rows requested and delivered |
| Data Quality Report | Comic Book Guy | Failures by check, rows judged and rejected, sample rate |
| Retcon Report | Comic Book Guy | Rows repaired and dropped, with before and after values for the first 20 rejected rows |
| Token Usage Report | Mr. Burns | Requests and input, output, thinking, and total tokens for each step |

If a model failure or a quota refusal stops a run, the character whose step it was says so, with the cause beneath. The characters' lines are written in the code and cost no model requests.

The server accepts connections from your own machine only, and one server can run at a time.

### Command line

```powershell
uv run --env-file .env python -m data_maker --description "adult residents of Ohio" --schema "id:primary_key, name:string, age:integer, city:string, registered:boolean, birth_date:date" --rows 20 --out out/residents.csv
```

This writes `out/residents.csv` and `out/residents.report.txt`, and prints the report followed by a one-line judging summary.

| Option | Meaning |
| --- | --- |
| `--description` | Free text describing the domain. Put any ranges or distributions here. |
| `--schema` | Fields as `name:type`, separated by commas |
| `--schema-file` | A file holding the same text, separated by commas or newlines. Use this or `--schema`. |
| `--rows` | 10 to 100,000 |
| `--out` | CSV path. Missing folders are created and an existing file is overwritten. |

### Field types

| Type | Accepted values |
| --- | --- |
| `string` | Any text |
| `integer` | Whole numbers, such as `-3` or `42` |
| `decimal` | Plain numbers with no thousands separator, such as `12.5` |
| `boolean` | `true` or `false` |
| `date` | A real calendar date as `YYYY-MM-DD` |
| `datetime` | A real date and time as `YYYY-MM-DDTHH:MM:SS` |
| `primary_key` | Filled in as 1, 2, 3 and so on. At most one per table, alongside at least one other field. |

### Suggest a schema

Leave out both schema options to have the model propose one. The command prints a single line that you can edit and pass back to `--schema`. It writes no CSV. This is available on the command line only.

```powershell
uv run --env-file .env python -m data_maker --description "census of Minas Tirith residents" --rows 100
```

## Tests

```powershell
uv run python -m unittest
```

These run offline against a stand-in for the model and skip the live tests. To run the live tests, which call Gemini with your key:

```powershell
uv run --env-file .env python -m unittest tests.test_live -v
```

## Layout

```text
data_maker/
  cli.py        command line
  core.py       input checks, pipeline, CSV writer, run report
  model.py      model-service interface and Gemini requests
  web.py        local web server and form
  comic.py      the characters' panels, remarks, and reports
  theme.css     comic book style
images/         character art
tests/          offline and live tests
SPEC.md         requirements
docs/           design, plan, engineering log, close-out, trim reports
```

For more detail, see the [requirements](SPEC.md), [design](docs/KICKOFF/DESIGN.md), [plan](docs/KICKOFF/PLAN.md), [engineering log](docs/ENGINEERING_LOG.md), and [close-out](docs/CLOSE-OUT.md).

## Skills and technologies demonstrated

- A generate, judge, and repair pipeline with local validation between model calls
- Judging by sample, at a rate set by the rejections seen early in the run
- A bounded repair step: one attempt per rejected row
- A model-service interface that lets the pipeline be tested offline
- Streaming a page to the browser as a run progresses, using only the Python standard library
- Per-run token telemetry

## Notes

### What to expect

- **A run can deliver fewer rows than you ask for.** Dropped rows are not replaced.
- **Not every delivered row has been judged** once a run passes 100 schema-valid rows.
- **A quota or rate-limit refusal stops the run.** Rows validated so far are kept, including any still awaiting a verdict, but no rejected row is written. The command line exits non-zero.
- **A failed judging request is tried again once**, with newly generated rows. Other model failures stop the run and keep the rows already written.
- **Large runs make many requests:** about one to generate and one to judge for every batch, plus one for each repair.

### Limitations

- Generated values may resemble real people's data. Nothing checks for this.
- An age derived from a birth date can be one year high before the birthday is reached, and the judge may pass it.
- Your description, schema, and rows sent for judging or repair go to Google's Gemini API.
- The web page loads its fonts from Google Fonts.
- The web UI does not check where a form submission comes from, so another page open in a browser on the same machine could submit it and use your quota.
- On the web, the CSV of the last finished run is held in memory until the next one or until the server stops.

## Attribution

Released under the MIT License; see [license](license).
