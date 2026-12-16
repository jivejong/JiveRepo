"""Guards Phase 0's own invariants so a later edit can't silently break them."""

import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_compose_pins_image_tags():
    compose = (REPO_ROOT / "docker-compose.yml").read_text()
    images = re.findall(r"^\s*image:\s*(\S+)", compose, re.MULTILINE)
    assert images, "expected at least one image: line in docker-compose.yml"
    for image in images:
        assert not image.endswith(":latest"), f"{image} must pin a real tag, not :latest"
        assert ":" in image, f"{image} has no tag at all"


def test_compose_publishes_ports_on_loopback_only():
    compose = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    ports = [p for service in compose["services"].values() for p in service.get("ports", [])]
    assert len(ports) == 4
    for port in ports:
        assert str(port).startswith("127.0.0.1:"), f"{port} is reachable from other machines"


def test_host_side_servers_bind_to_loopback_only():
    makefile = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
    assert "http.server 8091 --bind 127.0.0.1" in makefile
    assert "--server.port 8501 --server.address 127.0.0.1" in makefile
    console = (REPO_ROOT / "services" / "console" / "__main__.py").read_text(encoding="utf-8")
    assert 'host="127.0.0.1"' in console


def test_makefile_creates_topic_with_three_partitions():
    makefile = (REPO_ROOT / "Makefile").read_text()
    assert "rpk topic create" in makefile
    assert "--partitions 3" in makefile


def test_makefile_console_target_sets_stack_overrides():
    makefile = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
    assert "console: export SESSION_GAP_SECONDS = 900" in makefile
    assert "console: export CONSUMER_FLUSH_INTERVAL_S = 3" in makefile
    assert "docker compose up -d --no-deps --force-recreate honeypot" in makefile
    assert "docker compose up -d --no-deps --force-recreate consumer" in makefile


def test_env_example_has_no_real_secret():
    env_example = (REPO_ROOT / ".env.example").read_text()
    assert "GEMINI_API_KEY=" in env_example
    for line in env_example.splitlines():
        if line.startswith("GEMINI_API_KEY="):
            value = line.split("=", 1)[1].strip()
            assert value == "", "GEMINI_API_KEY in .env.example must stay empty, not a real key"


def test_readme_images_exist():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    paths = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme)
    relative = [p for p in paths if not p.startswith(("http://", "https://"))]
    assert {
        "docs/images/detection-coverage.svg",
        "docs/images/dagster-lineage.png",
        "docs/images/redpanda-lag.png",
    } <= set(relative)
    for rel_path in relative:
        target = REPO_ROOT / rel_path
        assert target.is_file(), f"README image missing: {rel_path}"
        assert target.stat().st_size > 0, f"README image is empty: {rel_path}"
