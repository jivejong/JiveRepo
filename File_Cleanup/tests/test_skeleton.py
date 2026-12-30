import csv
import os
from pathlib import Path

import pytest

from file_cleanup.__main__ import main


def make_files(root: Path, *names: str) -> None:
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(name)


def link_folder(target: Path, link: Path) -> None:
    if os.name == "nt":
        import _winapi  # junctions need no privilege, unlike Windows symlinks

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def planned_rows(destination: Path) -> list[dict[str, str]]:
    (plan,) = (destination / "_logs").glob("plan_*.csv")
    with plan.open(newline="", encoding="utf-8-sig") as plan_file:
        return list(csv.DictReader(plan_file))


@pytest.mark.parametrize("source_name", ["missing", "a_file.txt"])
def test_r001_bad_source_exits_nonzero_without_writing(tmp_path, capsys, source_name):
    make_files(tmp_path, "a_file.txt")
    with pytest.raises(SystemExit) as exit_info:
        main([str(tmp_path / source_name), str(tmp_path / "out")])
    assert exit_info.value.code != 0
    assert source_name in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_r002_scan_includes_nested_files_and_skips_excluded_folders(tmp_path):
    source, outside = tmp_path / "in", tmp_path / "outside"
    make_files(source, "top.txt", "a/b/deep.txt", ".git/x", ".cache/x", "node_modules/x")
    make_files(source, "skipme/x", "sorted/old.txt")
    make_files(outside, "private.txt")
    link_folder(outside, source / "linked")
    main([str(source), str(source / "sorted"), "--ignore-dir", "skipme"])
    listed = {Path(row["src_path"]) for row in planned_rows(source / "sorted")}
    assert listed == {source.resolve() / "top.txt", source.resolve() / "a/b/deep.txt"}


def test_r002_in_place_run_skips_the_logs_folder(tmp_path):
    make_files(tmp_path, "a.txt", "_logs/old.txt")
    main([str(tmp_path), str(tmp_path)])
    assert [Path(row["src_path"]).name for row in planned_rows(tmp_path)] == ["a.txt"]


def test_r008_dry_run_writes_only_the_plan(tmp_path):
    source, destination = tmp_path / "in", tmp_path / "out"
    make_files(source, "a.txt", "sub/b.pdf")
    before = {path: path.stat().st_mtime_ns for path in source.rglob("*")}
    assert main([str(source), str(destination)]) == 0
    assert {path: path.stat().st_mtime_ns for path in source.rglob("*")} == before
    assert [path.name for path in destination.iterdir()] == ["_logs"]
    assert len(planned_rows(destination)) == 2
