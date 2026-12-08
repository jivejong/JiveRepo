import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import llm_client


def _make_batch_dict(valid_count: int = 5, *, line_count: int = 3, bug_line_override: int | None = None, defect_cat: str = "runtime") -> dict:
    code = "\n".join(f"line_{idx} = {idx}" for idx in range(1, line_count + 1))
    snippets = []
    for i in range(10):
        is_valid = i < valid_count
        snippets.append({
            "language": "Python",
            "code": code,
            "is_valid": is_valid,
            "bug_line": bug_line_override if bug_line_override is not None else (0 if is_valid else 2),
            "defect_category": "none" if is_valid else defect_cat,
            "explanation": "One-sentence review note.",
        })
    return {"snippets": snippets, "presenter_roast": "Gavin nods silently."}


def _fake_client_factory(responses: list[object]):
    calls = {"count": 0}

    class _FakeModels:
        def generate_content(self, **kwargs):
            idx = calls["count"]
            calls["count"] += 1
            item = responses[idx]
            if isinstance(item, Exception):
                raise item
            return item

    class _FakeClient:
        def __init__(self, api_key: str):
            self.models = _FakeModels()

    return _FakeClient, calls


def test_r008_valid_batch_and_r012_token_cost_telemetry(monkeypatch) -> None:
    payload = json.dumps(_make_batch_dict())
    usage = SimpleNamespace(prompt_token_count=1000, candidates_token_count=500, total_token_count=1500)
    fake_cls, calls = _fake_client_factory([SimpleNamespace(text=payload, usage_metadata=usage)])
    monkeypatch.setattr(llm_client.genai, "Client", fake_cls)

    batch, tel = llm_client.generate_batch("Python", 1, "Gavin Belson", "fake-key")
    assert calls["count"] == 1
    assert len(batch.snippets) == 10
    assert tel.fallback_mode is False
    assert tel.batches_generated == 1
    assert tel.llm_tokens == 1500
    assert tel.estimated_cost_usd == 0.000225


@pytest.mark.parametrize(
    "bad_payload",
    [
        "{not-json",
        json.dumps(_make_batch_dict(line_count=2)),
        json.dumps(_make_batch_dict(bug_line_override=4)),
        json.dumps(_make_batch_dict(defect_cat="style")),
        json.dumps(_make_batch_dict(valid_count=9)),
    ],
)
def test_r008_malformed_and_unfair_batches_retry_once_then_fallback(monkeypatch, bad_payload: str) -> None:
    usage = SimpleNamespace(prompt_token_count=100, candidates_token_count=50, total_token_count=150)
    responses = [
        SimpleNamespace(text=bad_payload, usage_metadata=usage),
        SimpleNamespace(text=bad_payload, usage_metadata=usage),
    ]
    fake_cls, calls = _fake_client_factory(responses)
    monkeypatch.setattr(llm_client.genai, "Client", fake_cls)

    batch, tel = llm_client.generate_batch("Python", 1, "Gavin Belson", "fake-key")
    assert calls["count"] == 2
    assert len(batch.snippets) == 10
    assert tel.fallback_mode is True
    assert tel.batches_generated == 0
    assert tel.llm_tokens == 300


def test_r008_transient_failure_recovers_on_single_retry(monkeypatch) -> None:
    usage = SimpleNamespace(prompt_token_count=200, candidates_token_count=100, total_token_count=300)
    good = SimpleNamespace(text=json.dumps(_make_batch_dict()), usage_metadata=usage)
    fake_cls, calls = _fake_client_factory([RuntimeError("transient"), good])
    monkeypatch.setattr(llm_client.genai, "Client", fake_cls)

    batch, tel = llm_client.generate_batch("Python", 1, "Gavin Belson", "fake-key")
    assert calls["count"] == 2
    assert len(batch.snippets) == 10
    assert tel.fallback_mode is False
    assert tel.batches_generated == 1


def test_r008_code_sent_as_a_list_of_lines_keeps_its_indentation(monkeypatch) -> None:
    payload = _make_batch_dict()
    for snippet in payload["snippets"]:
        snippet["code"] = ["def total(a, b):", "    result = a + b", "    return result"]
    fake_cls, _ = _fake_client_factory([SimpleNamespace(text=json.dumps(payload))])
    monkeypatch.setattr(llm_client.genai, "Client", fake_cls)

    batch, tel = llm_client.generate_batch("Python", 1, "Gavin Belson", "fake-key")
    assert tel.fallback_mode is False
    assert batch.snippets[0].code == "def total(a, b):\n    result = a + b\n    return result"


def test_r009_missing_api_key_falls_back_with_zero_tokens(monkeypatch) -> None:
    fake_cls, calls = _fake_client_factory([])
    monkeypatch.setattr(llm_client.genai, "Client", fake_cls)

    batch, tel = llm_client.generate_batch("Python", 1, "Gavin Belson", None)
    assert calls["count"] == 0
    assert len(batch.snippets) == 10
    assert tel.fallback_mode is True
    assert tel.llm_tokens == 0
    assert tel.estimated_cost_usd == 0.0
