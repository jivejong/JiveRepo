# Trim baseline: Code_Matrix

Date: 2026-12-07
HEAD: 30bb560 (source and tests unchanged since 84e76b5)
Command: `python -m pytest tests -q` (Python 3.10.6, pytest 9.2.0)

| Measure | Value |
| --- | --- |
| Tests passed / failed / skipped | 58 / 0 / 0 |
| Runtime | 1.38 s |
| Coverage | no tool installed |
| Source lines | 1713 (9 files) |
| Test lines | 430 (6 files) |
| Test-to-implementation ratio | 25.1% |
| Tracked files in the project | 36 |
| Runtime dependencies | 3 (streamlit, google-genai, pydantic); no manifest |
| Test-only dependencies | 2 (pytest, Pillow) |
| Deepest call chain | 9: main > render_start_screen > start_new_run > start_tier_round > fetch_session_batch > generate_batch > _fallback_result > load_fallback_batch > get_tier_info |
| Deepest inheritance chain | 1 (SnippetItem, SnippetBatch over pydantic BaseModel) |

Source lines count app.py, badges.py, catalog.py, llm_client.py, progression.py, spike_component.py and the three component index.html files. fallback_snippets.json is data and excluded.
