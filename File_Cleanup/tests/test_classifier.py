import csv
import json

import httpx
import pytest

from file_cleanup.__main__ import main


def run(tmp_path, *options):
    source = tmp_path / "in"
    if not source.exists():
        source.mkdir()
        (source / "scan.txt").write_text("Receipt total 17.49")
    assert main([str(source), str(tmp_path / "out"), *options]) == 0
    plan = max((tmp_path / "out" / "_logs").glob("plan_*.csv"))
    with plan.open(newline="", encoding="utf-8-sig") as plan_file:
        (row,) = csv.DictReader(plan_file)
    return row["action"], row["target_folder"]


@pytest.mark.parametrize(
    ("action", "folder", "confidence", "expected"),
    [
        ("move", "Documents/Medical", 0.9, ("move", "Documents/Medical")),
        ("keep", "Documents/Medical", 0.7, ("keep", "Documents/Medical")),
        ("move", "Documents/Made_Up", 0.9, ("move", "_Review")),
        ("move", "_Duplicates", 0.9, ("move", "_Review")),
        ("move", "Documents/Medical", 0.55, ("move", "_Review")),
        ("quarantine", "", 0.9, ("quarantine", "_Quarantine")),
        ("delete", "Documents/Medical", 0.9, ("move", "_Review")),
    ],
)
def test_r006_r007_r012_reply_is_validated_and_routed(
    tmp_path, ollama, action, folder, confidence, expected
):
    ollama.answer(action=action, target_folder=folder, confidence=confidence)
    assert run(tmp_path) == expected


def test_r004_r006_request_carries_file_details_and_folders(tmp_path, ollama):
    run(tmp_path)
    system, user = json.loads(ollama.requests[0].content)["messages"]
    for detail in ("scan.txt", ".txt", "19", "Modified: 2", "Receipt total 17.49"):
        assert detail in user["content"]
    assert "Documents/Medical" in system["content"]
    assert "_Duplicates" not in system["content"]


def test_r013_cached_decision_is_reused_until_the_inputs_change(tmp_path, ollama):
    ollama.reply = "not json"
    assert run(tmp_path) == ("move", "_Review")
    ollama.answer(action="move", target_folder="Documents/Medical", confidence=0.8)
    assert run(tmp_path) == ("move", "Documents/Medical")  # the bad reply was not cached
    assert run(tmp_path, "--confidence-threshold", "0.9") == ("move", "_Review")
    assert len(ollama.requests) == 2
    (tmp_path / "folders.toml").write_text('folders = ["Recipes"]')
    assert run(tmp_path, "--taxonomy", str(tmp_path / "folders.toml")) == ("move", "_Review")
    run(tmp_path, "--text-model", "other")
    assert len(ollama.requests) == 4


@pytest.mark.parametrize("by_flag", [True, False])
def test_r014_endpoint_and_model_are_configurable(tmp_path, ollama, monkeypatch, by_flag):
    options = ["--ollama-url", "http://gpu-box:1234/v1", "--text-model", "other"]
    if not by_flag:
        monkeypatch.setenv("CLEANUP_OLLAMA_URL", options[1])
        monkeypatch.setenv("CLEANUP_TEXT_MODEL", options[3])
    run(tmp_path, *(options if by_flag else []))
    assert str(ollama.requests[0].url) == "http://gpu-box:1234/v1/chat/completions"
    assert json.loads(ollama.requests[0].content)["model"] == "other"


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (httpx.ConnectError("refused"), "http://localhost:11434/v1: refused"),
        (httpx.Response(404, text="model not found"), "model not found"),
    ],
)
def test_r007_ollama_failure_exits_without_a_plan(tmp_path, ollama, capsys, failure, message):
    def fail(transport, request):
        if isinstance(failure, Exception):
            raise failure
        return failure

    ollama.handle = fail
    (tmp_path / "in").mkdir()
    (tmp_path / "in" / "a.txt").write_text("a")
    assert main([str(tmp_path / "in"), str(tmp_path / "out")]) == 1
    assert message in capsys.readouterr().err
    assert not list((tmp_path / "out" / "_logs").glob("plan_*.csv"))


@pytest.mark.parametrize(
    ("option", "value"),
    [
        ("--confidence-threshold", "1.5"),
        ("--taxonomy", "folders = []"),
        ("--taxonomy", 'folders = ["../outside"]'),
        ("--taxonomy", "not toml"),
    ],
)
def test_r006_bad_settings_are_rejected(tmp_path, option, value):
    if option == "--taxonomy":
        (tmp_path / "folders.toml").write_text(value)
        value = str(tmp_path / "folders.toml")
    with pytest.raises(SystemExit) as exit_info:
        main([str(tmp_path), str(tmp_path / "out"), option, value])
    assert exit_info.value.code != 0
