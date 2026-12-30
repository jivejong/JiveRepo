import csv
import os
import sqlite3
from contextlib import closing

import pytest

from file_cleanup.__main__ import main


def write(path, text, mtime):
    path.write_text(text)
    os.utime(path, (mtime, mtime))


def plan_folders(source, destination):
    main([str(source), str(destination)])
    plan = max((destination / "_logs").glob("plan_*.csv"))
    with plan.open(newline="", encoding="utf-8-sig") as plan_file:
        rows = csv.DictReader(plan_file)
        return {os.path.basename(row["src_path"]): row["target_folder"] for row in rows}


@pytest.mark.parametrize(("a_time", "b_time", "extra"), [(200, 100, "a"), (100, 100, "b")])
def test_r003_extra_copy_goes_to_duplicates(tmp_path, a_time, b_time, extra):
    source, destination = tmp_path / "in", tmp_path / "out"
    source.mkdir()
    write(source / "a", "same", a_time)
    write(source / "b", "same", b_time)
    write(source / "c", "different size", 100)
    expected = dict.fromkeys("abc", "Documents/Personal") | {extra: "_Duplicates"}
    assert plan_folders(source, destination) == expected
    with closing(sqlite3.connect(destination / "_logs" / "manifest.sqlite")) as manifest:
        unhashed = manifest.execute("SELECT src_path FROM files WHERE sha256 IS NULL").fetchall()
    assert unhashed == [(str(source.resolve() / "c"),)]


def test_r013_hash_is_reused_until_size_or_mtime_changes(tmp_path):
    source, destination = tmp_path / "in", tmp_path / "out"
    source.mkdir()
    write(source / "a", "same", 100)
    write(source / "b", "same", 200)
    assert plan_folders(source, destination)["b"] == "_Duplicates"
    write(source / "b", "diff", 200)
    assert plan_folders(source, destination)["b"] == "_Duplicates"  # cached hash, not reread
    write(source / "b", "diff", 300)
    assert plan_folders(source, destination)["b"] == "Documents/Personal"
