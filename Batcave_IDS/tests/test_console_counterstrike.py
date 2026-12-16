"""services.console.counterstrike — the finale readout script and event
emission, checked deterministically. No LLM or Kafka involved: the script
is pure text rendering over a prediction, the way `services.console.
batbot`'s `extract_signals` is pure over user text.
"""

import pytest

from services.console.counterstrike import (
    CounterstrikeEvent,
    build_degraded_script,
    build_script,
    emit_counterstrike,
)


class _FakeProducer:
    def __init__(self):
        self.produced = []

    def produce(self, topic, key, value, callback=None):
        self.produced.append((topic, key, value))

    def poll(self, timeout):
        pass


@pytest.mark.parametrize(
    ("attack_ids", "listed"),
    [
        (["T1595"], "T1595"),
        (["T1595", "T1110", "T1087"], "T1595, T1110, T1087"),
        ([], "NONE"),
    ],
)
def test_build_script_reads_out_the_prediction(attack_ids, listed):
    """A fact decided once is populated once, everywhere else null: the suspect
    on one line, attack_id on the wiper and shutdown lines only."""
    lines = build_script(
        villain_slug="522-poison-ivy",
        villain_display_name="Poison Ivy",
        confidence=0.83,
        attack_ids=attack_ids,
    )
    assert len(lines) == 11
    assert all(line["readout_line"].startswith("[BATCOMPUTER") for line in lines)
    (suspect,) = [line for line in lines if line["attributed_villain_slug"] is not None]
    assert suspect["attributed_villain_slug"] == "522-poison-ivy"
    assert suspect["attributed_confidence"] == 0.83
    assert "SUSPECT: Poison Ivy" in suspect["readout_line"]
    assert [(line["sequence"], line["attack_id"]) for line in lines if line["attack_id"]] == [
        (8, "T1561.002"),
        (9, "T1529"),
    ]
    assert lines[8]["readout_line"].endswith("SYSTEM SHUTDOWN IN 00:00:05 ...")
    (techniques,) = [line for line in lines if "TECHNIQUES RECONSTRUCTED" in line["readout_line"]]
    assert techniques["readout_line"].endswith(listed)


def test_degraded_script_names_no_suspect_and_carries_no_attribution():
    lines = build_degraded_script()
    assert all(line["attributed_villain_slug"] is None for line in lines)
    assert all(line["attack_id"] is None for line in lines)
    assert any("INCONCLUSIVE" in line["readout_line"] for line in lines)


def test_emit_counterstrike_publishes_and_returns_one_event_per_line():
    producer = _FakeProducer()
    lines = build_script(
        villain_slug="522-poison-ivy",
        villain_display_name="Poison Ivy",
        confidence=0.83,
        attack_ids=["T1595"],
    )
    events = emit_counterstrike(
        session_id="s1",
        run_id="r1",
        kafka_producer=producer,
        kafka_topic="attack.events",
        line_dicts=lines,
    )
    assert len(events) == len(lines)
    assert len(producer.produced) == len(lines)
    assert all(isinstance(e, CounterstrikeEvent) for e in events)
    assert [e.sequence for e in events] == list(range(1, len(lines) + 1))


def test_emit_counterstrike_keys_every_message_by_session_id():
    producer = _FakeProducer()
    lines = build_degraded_script()
    emit_counterstrike(
        session_id="s1",
        run_id="r1",
        kafka_producer=producer,
        kafka_topic="attack.events",
        line_dicts=lines,
    )
    assert all(key == b"s1" for _, key, _ in producer.produced)
