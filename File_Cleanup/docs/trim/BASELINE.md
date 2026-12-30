# Trim baseline

Date: 2026-12-30
HEAD: 90f4a021
Command: `uv run --no-project --with pytest --with httpx --with pydantic --with "pymupdf>=1.24.3,<2" --with python-docx --with rapidocr --with onnxruntime python -m pytest tests -q -p no:cacheprovider`

| Measure | Value |
| --- | --- |
| Tests passed / failed / skipped | 57 / 0 / 0 |
| Runtime | 25.73 s (Python 3.12.10) |
| Coverage | not measured; no tool installed |
| Source lines (file_cleanup/*.py) | 882 |
| Spike lines (spikes/) | 115 |
| Test lines (tests/*.py) | 580 |
| Test-to-source ratio | 66% |
| Tracked files | 28 |
| Dependencies | 6 runtime, 1 dev |
| Deepest call chain | 8: main, run_cleanup, plan_cleanup, classify_records, classify_record, classify_cached, review_failure, review_decision |
