import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import llm_client


def test_r013_access_gate_disabled_when_unset() -> None:
    assert llm_client.is_access_granted(None, None) is True
    assert llm_client.is_access_granted("   ", None) is True
    key, reason = llm_client.resolve_live_api_key(
        "live-key",
        configured_code=None,
        provided_code=None,
        demo_only=False,
        batches_generated=0,
    )
    assert key == "live-key"
    assert reason is None


@pytest.mark.parametrize(
    ("provided", "demo_only", "expected_key", "expected_reason"),
    [
        (None, False, None, "access_gate_locked"),
        ("wrong", False, None, "access_gate_locked"),
        ("SECRET", True, None, "demo_mode"),
        ("SECRET", False, "live-key", None),
    ],
)
def test_r013_access_gate_blocks_invalid_and_unlocks_valid(
    provided: str | None,
    demo_only: bool,
    expected_key: str | None,
    expected_reason: str | None,
) -> None:
    key, reason = llm_client.resolve_live_api_key(
        "live-key",
        configured_code="SECRET",
        provided_code=provided,
        demo_only=demo_only,
        batches_generated=0,
    )
    assert key == expected_key
    assert reason == expected_reason


def test_r009_r013_batch_cap_exhaustion_forces_fallback_with_zero_extra_tokens(monkeypatch) -> None:
    payload = {
        "snippets": [
            {
                "language": "Python",
                "code": "a = 1\nb = 2\nprint(a + b)",
                "is_valid": i < 5,
                "bug_line": 0 if i < 5 else 2,
                "defect_category": "none" if i < 5 else "runtime",
                "explanation": "One-sentence explanation.",
            }
            for i in range(10)
        ],
        "presenter_roast": "Roast.",
    }
    calls = {"count": 0}

    class _FakeModels:
        def generate_content(self, **kwargs):
            calls["count"] += 1
            usage = SimpleNamespace(prompt_token_count=100, candidates_token_count=50, total_token_count=150)
            return SimpleNamespace(text=json.dumps(payload), usage_metadata=usage)

    class _FakeClient:
        def __init__(self, api_key: str):
            self.models = _FakeModels()

    monkeypatch.setattr(llm_client.genai, "Client", _FakeClient)

    key1, reason1 = llm_client.resolve_live_api_key(
        "live-key", configured_code="SECRET", provided_code="SECRET", demo_only=False, batches_generated=0, max_batches=1
    )
    assert key1 == "live-key" and reason1 is None
    _, tel1 = llm_client.generate_batch("Python", 1, "Gavin Belson", key1)
    assert tel1.batches_generated == 1 and tel1.llm_tokens == 150

    key2, reason2 = llm_client.resolve_live_api_key(
        "live-key", configured_code="SECRET", provided_code="SECRET", demo_only=False, batches_generated=1, max_batches=1
    )
    assert key2 is None and reason2 == "batch_cap_reached"
    batch2, tel2 = llm_client.generate_batch("Python", 1, "Gavin Belson", key2)
    assert len(batch2.snippets) == 10
    assert tel2.fallback_mode is True and tel2.llm_tokens == 0 and calls["count"] == 1
