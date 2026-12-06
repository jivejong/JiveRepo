# Trim Baseline: Quadrant Subspace Ledger

- **Repo HEAD:** `1009e6f6d60fd389c030fec0ee3baa934e06705f`
- **Branch:** `main`
- **Date:** 2026-12-05
- **Tier:** T1 (`SPEC.md` v0.3)
- **Suite commands:** `python harness/verify.py --check-infra` and `python harness/verify.py --all-factions --borg` (against Docker Compose services with `GEMINI_API_BASE_URL=http://host.docker.internal:8099`)

## Measures

| Measure | Baseline |
| --- | --- |
| Tests passed | 692 (`11` `--check-infra` + `681` `--all-factions --borg`) |
| Tests failed | 0 |
| Tests skipped | 0 |
| Suite runtime | 204.07s (`7.35s` `--check-infra` + `196.72s` `--all-factions --borg`) |
| Coverage | N/A (black-box polyglot HTTP harness; no coverage tool configured) |
| Source lines | 6898 (56 handwritten source/SQL/console/spike files; excludes 308 generated lines in `klingon/db/*.go`, lockfiles, manifests, Dockerfiles, Compose, Gradle wrapper, and docs) |
| Test lines | 1081 (5 files in `harness/`) |
| Test-to-implementation ratio | 15.7% |
| File count | 101 tracked files (`56` source, `5` test, `3` generated `sqlc`, `37` docs/configs/manifests/Docker/lockfiles/wrapper) |
| Dependency count | 32 direct manifest entries (29 runtime, 3 dev; 30 unique across `requirements.txt`, `spike/requirements.txt`, `ferengi/requirements.txt`, `federation/Federation.csproj`, `cardassian/build.gradle`, `klingon/go.mod`, `romulan/package.json`, `vulcan/Cargo.toml`) |
| Deepest inheritance chain | 3 (`BaseModel -> ClosedModel -> SynthesizedEscalation -> SynthesizedLog` and `BaseModel -> ClosedModel -> VersionedRequest -> LogPatch` in `ferengi/models.py`) |
| Deepest call chain | 5 (`simulate_escalation -> commit_once -> mutate -> change_log -> reject_unmatched_write -> fetch_log` in `ferengi/main.py` + `ferengi/store.py`; same depth 5 in `vulcan/src/simulate.rs` + `store.rs`) |
