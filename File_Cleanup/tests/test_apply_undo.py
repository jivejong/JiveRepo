import errno
import json
import os
from pathlib import Path

import pytest

from file_cleanup.__main__ import main
from file_cleanup.executor import resolve_collision_path


def make_files(root, **files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


def contents(root):
    return {
        path.relative_to(root).as_posix(): path.read_text()
        for path in root.rglob("*")
        if path.is_file() and "_logs" not in path.parts
    }


def apply(source, destination):
    return main([str(source), str(destination), "--apply"])


def undo(destination, *options):
    return main(["--undo", str(destination / "_logs" / "undo.jsonl"), *options])


def log_entries(destination):
    log = destination / "_logs" / "undo.jsonl"
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


@pytest.mark.parametrize(
    ("action", "folder", "target"),
    [
        ("move", "Documents/Personal", "Documents/Personal"),
        ("quarantine", "", "_Quarantine"),
    ],
)
def test_r009_r010_apply_moves_and_undo_restores(tmp_path, ollama, action, folder, target):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, **{"a.txt": "alpha", "sub/b.txt": "bravo!", "sub/c.txt": "alpha"})
    before = contents(source)
    ollama.answer(action=action, target_folder=folder, confidence=0.9)
    assert apply(source, destination) == 0
    assert contents(source) == {}
    assert contents(destination) == {
        f"{target}/a.txt": "alpha",
        f"{target}/b.txt": "bravo!",
        "_Duplicates/c.txt": "alpha",
    }
    entries = log_entries(destination)
    assert len(entries) == 3
    assert set(entries[0]) == {"run_id", "timestamp", "src_path", "dst_path", "action", "reason"}
    assert undo(destination) == 0
    assert contents(source) == before
    assert contents(destination) == {}


def test_r008_keep_decisions_move_nothing(tmp_path, ollama):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, **{"a.txt": "alpha"})
    ollama.answer(action="keep", target_folder="Documents/Personal", confidence=0.9)
    assert apply(source, destination) == 0
    assert contents(source) == {"a.txt": "alpha"}


@pytest.mark.parametrize(
    ("taken", "expected"),
    [
        ([], "invoice.pdf"),
        (["invoice.pdf"], "invoice_1.pdf"),
        (["Invoice.PDF"], "invoice_1.pdf"),
        (["invoice.pdf", "invoice_1.pdf"], "invoice_2.pdf"),
    ],
)
def test_r011_collision_gets_a_numbered_name(taken, expected):
    existing = [Path("out", name) for name in taken]
    assert resolve_collision_path(Path("out/invoice.pdf"), existing).name == expected


def test_r011_existing_destination_file_is_preserved(tmp_path):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, **{"invoice.txt": "new"})
    make_files(destination, **{"Documents/Personal/invoice.txt": "old one"})
    assert apply(source, destination) == 0
    assert contents(destination) == {
        "Documents/Personal/invoice.txt": "old one",
        "Documents/Personal/invoice_1.txt": "new",
    }


def test_r010_undo_never_overwrites_and_picks_a_run(tmp_path, capsys):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, **{"a.txt": "first"})
    assert apply(source, destination) == 0
    make_files(source, **{"b.txt": "second!"})
    assert apply(source, destination) == 0
    first_run = log_entries(destination)[0]["run_id"]
    make_files(source, **{"a.txt": "newcomer"})
    assert undo(destination, "--run-id", first_run) == 1
    assert "not restored" in capsys.readouterr().err
    assert contents(source) == {"a.txt": "newcomer"}
    assert undo(destination) == 0
    assert contents(source) == {"a.txt": "newcomer", "b.txt": "second!"}
    assert contents(destination) == {"Documents/Personal/a.txt": "first"}


@pytest.mark.parametrize(
    ("code", "exit_code", "left", "moved"),
    [
        (errno.EACCES, 1, {"a.txt": "alpha"}, {"Documents/Personal/b.txt": "bravo!"}),
        # Another drive: the rename is refused and the file is copied instead.
        (
            errno.EXDEV,
            0,
            {},
            {"Documents/Personal/a.txt": "alpha", "Documents/Personal/b.txt": "bravo!"},
        ),
    ],
)
def test_r010_failed_rename(tmp_path, monkeypatch, code, exit_code, left, moved):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, **{"a.txt": "alpha", "b.txt": "bravo!"})
    real_rename = os.rename

    def rename(old, new):
        if Path(old).name == "a.txt":
            raise OSError(code, "refused")
        real_rename(old, new)

    monkeypatch.setattr(os, "rename", rename)
    assert apply(source, destination) == exit_code
    assert contents(source) == left
    assert contents(destination) == moved
    assert len(log_entries(destination)) == len(moved)


@pytest.mark.parametrize("folder", ["Documents/Personal", "_Review", "_Quarantine"])
def test_r011_in_place_rerun_leaves_sorted_files_alone(tmp_path, ollama, folder):
    make_files(tmp_path, **{"a.txt": "alpha"})
    ollama.answer(action="move", target_folder=folder, confidence=0.9)
    assert apply(tmp_path, tmp_path) == 0
    assert apply(tmp_path, tmp_path) == 0
    assert contents(tmp_path) == {f"{folder}/a.txt": "alpha"}


@pytest.mark.parametrize("log", [None, "", "not json\n"])
def test_r010_unusable_undo_log_is_an_error(tmp_path, capsys, log):
    if log is not None:
        make_files(tmp_path, **{"_logs/undo.jsonl": log})
    assert undo(tmp_path) == 1
    assert "undo.jsonl" in capsys.readouterr().err
