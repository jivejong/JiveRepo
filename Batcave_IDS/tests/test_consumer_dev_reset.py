from services.consumer.dev_reset import reset


def _touch(root, relpath):
    path = root / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x")
    return path


def test_reset_deletes_generated_data_and_keeps_the_sample(tmp_path):
    kept = [
        _touch(tmp_path, "raw/request/dt=2026-09-17/hour=04/sample-0.parquet"),
        _touch(tmp_path, "villains/.gitkeep"),
    ]
    _touch(tmp_path, "raw/request/dt=2026-09-17/hour=04/part-a.parquet")
    _touch(tmp_path, "raw/attempt/dt=2026-10-08/hour=01/part-b.parquet")
    _touch(tmp_path, "quarantine/undeserializable/partition=0-offset=1.json")
    _touch(tmp_path, "warehouse.duckdb")

    reset(tmp_path)

    assert sorted(p for p in tmp_path.rglob("*") if p.is_file()) == sorted(kept)
    assert not (tmp_path / "raw/attempt").exists()
    assert not (tmp_path / "quarantine").exists()


def test_reset_with_nothing_to_delete_is_not_an_error(tmp_path):
    reset(tmp_path)

    assert list(tmp_path.iterdir()) == []
