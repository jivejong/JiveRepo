# Trim Baseline: Sunday_Service

Date: 2026-12-01
Repo HEAD: 2d290f2b8bc4c118e16607e349d915d97bbc1c55
Tier: T1
SPEC version: 0.1

## Measurements

- **Tests**: 43 passed, 0 failed, 0 skipped
- **Suite runtime**: 1.95s (`python -m pytest Agentic_AI/Sunday_Service/tests -v --rootdir=Agentic_AI/Sunday_Service -c Agentic_AI/Sunday_Service/pyproject.toml`)
- **Coverage**: unavailable (`coverage` / `pytest-cov` not installed)
- **Source lines**: 1956 (`app/` 899, `static/` 877, `scripts/spike_gemini.py` 180; production-only `app/` + `static/` = 1776)
- **Test lines**: 405 (`tests/*.py`, 5 files)
- **Test-to-implementation ratio**: 20.7% whole-repo (22.8% production-only)
- **File count**: 34 tracked files (9 source/script, 5 tests, 10 audio assets, 10 config/packaging/docs)
- **Dependency count**: 3 direct dependencies in `requirements.txt` (`fastapi==0.162.5`, `uvicorn==0.42.0`, `google-genai==1.70.0`)
- **Deepest inheritance chain**: 1 level (`* -> pydantic.BaseModel`)
- **Deepest call chain**: 10 frames (`stream_service -> event_stream -> run_service -> _run_regular_turns -> _emit_preacher_movement -> _generate_preacher_step -> GeminiAgentAdapter.generate_preacher_movement -> _complete_preacher_tool_call -> _get_client -> load_api_key`)
