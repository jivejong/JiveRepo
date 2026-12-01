# Trim baseline: synthetic-data-generator

Date: 2026-11-30
Commit measured: 71f5f5a1124f4f15997ff15e277c86039767871f
Branch: trim/2026-11-30
Tier: T1

| Measure | Value |
| --- | --- |
| Tests passed | 34 |
| Tests failed | 0 |
| Tests skipped | 3 (live tests; `GEMINI_API_KEY` not set) |
| Test runtime | 3.5 s reported by unittest; 4.4 s wall |
| Coverage | not measured (no coverage tool installed) |
| Source lines | 768 |
| Test lines | 553 |
| Test-to-implementation ratio | 72.0% |
| Tracked files | 20 (12 Python, including the spike) |
| Spike lines (outside both counts) | 42 |
| Direct dependencies | 1 (google-genai); 28 packages in uv.lock, the project included |
| Deepest call chain | 8 project functions |
| Deepest inheritance chain | 1 project class above a library or built-in base |

## How measured

- Suite: `uv run python -m unittest -v` from the project folder, Python 3.11.16.
- Lines: `wc -l` physical lines. Source is `data_maker/*.py`; tests are `tests/*.py`.
- Files: `git ls-files` in the project folder.
- Dependencies: `pyproject.toml`; `[[package]]` count in `uv.lock`.
- Call chain: read from the source. `WebHandler.do_POST` → `run_form` → `run` → `judge_next_part` → `judge_part` → `judge_sample` → `GeminiService.judge` → `GeminiService.request_json_array`.
