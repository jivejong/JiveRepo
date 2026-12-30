# File cleanup

A command-line tool that sorts the files in a cluttered folder. It finds exact duplicates, reads each remaining file's text or first page, asks a model served by [Ollama](https://ollama.com) where the file belongs, and writes a plan. Files move only when you pass `--apply`, and each move is logged so it can be undone. With the default settings, file contents stay on your machine.

## Prerequisites

- Python 3.11 or newer
- Ollama running locally, with a model that accepts text and images. The default is `gemma4:12b`; `ollama list` shows what is installed. On an RTX 5060 Ti it used about 10 GB of GPU memory.

## Setup

From this folder:

```
python -m venv .venv
.venv\Scripts\activate          # macOS or Linux: source .venv/bin/activate
python -m pip install .
```

## Usage

Dry run first. It moves nothing and writes the plan to `<destination>/_logs/plan_<run_id>.csv`:

```
python -m file_cleanup path/to/source path/to/destination
```

The plan has one row per file: `src_path`, `action` (`keep`, `move` or `quarantine`), `target_folder`, `confidence`, `reason` and `extraction_tier`.

Apply the moves:

```
python -m file_cleanup path/to/source path/to/destination --apply
```

`--apply` builds the plan again and does not read the CSV, so editing the CSV has no effect. Unchanged files keep the decision from the dry run. Files that are new or changed since then are classified and moved in the same run.

Undo the latest run, or a named one (each entry in the log has a `run_id`):

```
python -m file_cleanup --undo path/to/destination/_logs/undo.jsonl
python -m file_cleanup --undo path/to/destination/_logs/undo.jsonl --run-id <run_id>
```

## What it does with your files

- Byte-identical copies go to `_Duplicates`. The copy with the oldest modified time stays as the original.
- Junk goes to `_Quarantine`. Nothing is deleted.
- A decision below the confidence threshold, a folder that is not on the list, or a file the model cannot handle goes to `_Review`.
- An existing file is never overwritten: the incoming one gets a suffix such as `_1`. Undo does not overwrite either.
- A file that cannot be moved or restored is reported, the rest continue, and the exit code is 1.
- Folders starting with `.`, `node_modules`, `__pycache__`, `venv` and links are not scanned.
- Hidden and system **files** such as `desktop.ini`, `Thumbs.db` and dot-files are scanned and can be moved. Check the plan for them.
- The source and destination may be the same folder.

`.txt`, `.md`, `.csv`, `.pdf` and `.docx` files are read as text. Images (`.png`, `.jpg`, `.jpeg`, `.webp`) and PDFs with little text are judged from the first page. Other files are classified from their name, size and date.

## Configuration

| Option | Default | Meaning |
| --- | --- | --- |
| `--apply` | off | Move the files |
| `--undo LOG` | | Reverse the moves in an undo log |
| `--run-id ID` | latest | Run to undo |
| `--ignore-dir DIR` | | Extra folder name to skip; repeatable |
| `--taxonomy FILE` | built-in list | TOML file with your folder list |
| `--confidence-threshold X` | 0.7 | Below this, the file goes to `_Review` |
| `--snippet-chars N` | 2000 | Characters of file text sent to the model |
| `--min-chars N` | 50 | A PDF with less text than this is treated as a scan |
| `--tier2-mode vision\|ocr` | vision | Send the page image to the model, or run local OCR and send the text |
| `--ollama-url URL` | `http://localhost:11434/v1` | Or `CLEANUP_OLLAMA_URL`. A remote URL receives your file contents. |
| `--text-model NAME` | `gemma4:12b` | Or `CLEANUP_TEXT_MODEL` |
| `--vision-model NAME` | `gemma4:12b` | Or `CLEANUP_VISION_MODEL` |

The built-in folders are listed in `DEFAULT_FOLDERS` in `file_cleanup/config.py`. A taxonomy file replaces them; `_Review` and `_Quarantine` are always available:

```toml
folders = ["Receipts", "Manuals", "Photos/Family"]
```
