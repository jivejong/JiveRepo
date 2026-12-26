# Batcave IDS

A streaming data pipeline that stages a break-in at the Batcave, then asks an LLM to work out who did it and how. The model is graded against an answer key it never sees.

It runs entirely on your machine with Kafka, DuckDB and Docker. No cloud account, no trial period, no credentials.

## Description

You pick a villain and run a four-stage intrusion against a honeypot posing as Batcave infrastructure: network intrusion, initial exploit, lateral movement, and action on objectives. Lex Luthor has done the reconnaissance and left the Rogues Gallery an application, so nobody has to do their own homework.

Each villain's six powerstats gate which MITRE ATT&CK techniques they can attempt and how likely each is to succeed. Killer Croc, at intelligence 19, gets three blunt options. Ra's al Ghul, at 100, gets the full catalog, including the quiet techniques.

Every request and attempt is captured, and SQL scores each session. Sessions over the threshold go to an LLM analyst, which sees **only what the HTTP sensor logged** and must reconstruct who attacked and what they did.

The theme is a delivery vehicle. Underneath is a conventional ingest, land, transform and serve pipeline, with documented handling of bad data and a real evaluation harness.

## Design/Architecture

```
Simulator ──► attempt events ──┐
    │                          │
    │ drives                   ▼
Honeypot ──► request events ──► Kafka (3 partitions, keyed by session_id)
                                       │
                                       ▼
                                 Consumer service
                          (batch → partitioned Parquet,
                           offsets committed after flush)
                                       │
                                       ▼
                          data/raw/<event_kind>/dt=/hour=/
                                       │
                                       ▼
                                DuckDB ◄── dbt
                                       │
              ┌────────────────────────┴────────────────────────┐
              ▼                                                 ▼
    OBSERVED [triage_input]                      GROUND TRUTH [ground_truth]
    requests, chat turns, features               attempts, runs, stage progression
              │                                                 │
              ▼                                                 │
    Triage service → LLM ─────► intervention orders ────────────┤
                                                                ▼
                                                   attribution + technique evaluations
                                                   detection coverage by tier

                        Orchestrated by Dagster
```

**The asset lineage graph, from `dagster dev`** (`make dagster`, UI on `:3000`):

![Dagster asset lineage: raw_events feeding staging models, through intermediate and marts layers, into a triage source asset, into the evaluation marts](docs/images/dagster-lineage.png)

**Consumer lag during a burst, from Redpanda Console** (`make dev-up`, console on `:8080`):

![Redpanda Console showing attack.events consumer lag climbing during a burst of simulator traffic, then draining back to zero](docs/images/redpanda-lag.png)

### Decisions

Each non-obvious choice and what it displaced. Full rationale is in [docs/01](docs/01-architecture.md).

| Chosen | Over | Why |
| --- | --- | --- |
| Kafka (Redpanda) | A managed streaming service | One container, no account, no expiry. Real sub-second delivery, where managed alternatives had minimum buffering windows in the tens of seconds. |
| DuckDB | A cloud warehouse (Snowflake, BigQuery) | Trial warehouses expire, and the repository stops being runnable. DuckDB reads the Parquet directly and needs no server. |
| At-least-once, deduplicated downstream | Idempotent producing | Idempotent producing is off on purpose, so deduplication faces real duplicate rows. |
| One topic, four event kinds | A topic per kind | All events for a session share the `session_id` key, so their order holds across kinds. `mart_detection_correlation` depends on it. |
| MITRE ATT&CK technique IDs | Invented technique names | Real IDs cost nothing extra and make this a detection-engineering exercise. Every ID is verified against attack.mitre.org. |
| Observability tiers on techniques | A flat accuracy number | An HTTP sensor cannot see every technique. Saying which turns accuracy into a coverage gap analysis. |
| Dagster | Airflow | Native dbt integration gives a readable asset lineage graph almost for free. Airflow is planned for Track C, not yet built. |
| Infrastructure as an optional layer | Terraform and Kubernetes in the core | One stateless service and a local broker don't justify a cluster. **Removing a technology from where it didn't earn its place is a stronger signal than including it because it looks good.** |

### Data quality: ten deliberate pathologies

Most portfolio pipelines only ever meet clean data. This one injects ten failure modes into the **observed** request stream, never into ground truth, at fixed rates set in `services/simulator/pathologies.yml`.

`make pathology-check` runs a seeded corpus with all of them enabled, reads the topic back raw and counts each one. These counts come from `runs=12`, `time_scale=0.02`, `seed=0`: 144 sessions and 2,592 request events.

| # | Pathology | Injection | Observed count | Handled in |
| --- | --- | --- | --- | --- |
| 1 | Duplicate delivery | ~2% re-sent with identical `event_id` | 40 | dedupe (Phase 5) |
| 2 | Out-of-order `client_ts` | shuffled within a 30s window | 137 | never order on `client_ts` |
| 3 | Unkeyed messages | ~1% with a null Kafka key | 24 | land normally; span partitions |
| 4 | Late arrivals | ~1% with `client_ts` 1–6h old | 36 | partition on `received_at` |
| 5 | Malformed JSON bodies | ~3% truncated/unbalanced | 21 | `body_is_valid_json = false` |
| 6 | Undeserializable | ~0.2% raw non-JSON bytes | 2 | quarantine (Phase 4 consumer) |
| 7 | Missing required fields | ~0.5% null `source_ip` / null `path` | 12 / 16 | null-ip kept, null-path quarantined |
| 8 | Schema drift | mid-run bump to `schema_version=v2` + `tls_fingerprint` | 1,141 | staging tolerates the new column |
| 9 | Clock skew | future `received_at` / negative `response_time_ms` | 20 / 24 | quarantine / clamp to null |
| 10 | Burst | occasional 10x rate spike | 78 | consumer lag recovers, no loss |

- Rows 7 and 9 have two counts because their halves are handled differently downstream. A null `source_ip` still feeds a ratio, and a negative `response_time_ms` is counted.
- The schema drift count is high because the new version persists for the rest of a run once it starts.
- Two-Face sends duplicate _requests_ on purpose (distinct `event_id`). They must survive the dedupe that removes duplicate _delivery_ (identical `event_id`).

## Evaluation

The villain, techniques and outcomes are isolated in the data model and never reach the LLM. `assert_no_ground_truth_leakage` walks the dbt lineage graph and fails the build if a `triage_input` model has a `ground_truth` ancestor. The answer key stays in the drawer.

There are two tasks, and a rule-based baseline runs both:

- **Attribution:** which of twelve villains was this? Scored as exact match, top-3 and archetype. Random baselines are 8.3%, 25% and ~20%.
- **Technique reconstruction:** which ATT&CK techniques were used? Scored as precision, recall and F1, plus tactic-level recall and hallucination rate.

If the LLM does not beat a regex on high-observability techniques, this README says so.

Technique recall is reported **by observability tier**. Of the 23 catalog techniques:

- 7 leave a distinctive trace in web logs.
- 7 leave ambiguous signal.
- 8 never send an HTTP request, so no event exists and recall has a hard ceiling.
- 1 (T1078 Valid Accounts) sends a real request that looks like a successful login. Recall is possible only from session context.

All 23 techniques are reachable in the corpus behind the figures below.

### Honest limitations

Read these before the numbers, not after.

- **Synthetic data.** Every villain, request and outcome is simulated. The point is the pipeline and the evaluation method.
- **The LLM figures belong to prompt v1.** Prompt v2 is current and has not been measured ([docs/04](docs/04-llm-triage.md)).
- **Single-node broker.** Redpanda has no replication, so durability and failover are not demonstrated, only producer, consumer and ordering behavior.
- **One writer at a time.** DuckDB allows one write connection, so Dagster and an open DuckDB CLI session can't write concurrently.
- **Cookie sessionization is generous to the defender.** A gap-enforced cookie keeps a villain who rotates source IPs and user agents (Penguin's henchmen) in one session, while the rotation still shows in `distinct_source_ips` and `distinct_user_agents`. A real attacker evading correlation is unlikely to carry such a cookie. It is a deliberate simplification so rotation features can be measured ([docs/02](docs/02-data-model.md)).
- **Compressed timing.** Compressed idle gaps flatten `inter_request_stddev_ms` below roughly `time_scale` 0.1, where it measures network jitter instead of villain pacing. Each run records its `timing_compression_factor` on `attack_runs`.
- **`deploy_batbot` cannot be measured on the headless corpus.** Its signature is `chat_turns_completed`, and the simulator never produces a chat turn: the endpoint it targets (`/api/v1/assistant`) answers 404. Only a human in the console produces them, so the exclusion stands ([docs/07](docs/07-attack-chain.md)).
- **Three models are not "LLM triage" in general.** The first ran on Groq's free tier (`qwen/qwen3.8-27b`, a substitute for a model Groq removed), where rate limits caused roughly a third of parse failures. Groq was dropped because it doesn't cooperate with the maintainer's VPN, not for quality. `gemini-3.1-flash-lite`, the current default, attributes better than `gemini-3.5-flash-lite` and reconstructs techniques worse.
- **The best early finding mostly did not replicate.** qwen found real signal on Killer Croc and Ra's al Ghul, two villains the baseline scored 0/3 on, with n of 2 real responses each. Under Gemini, Killer Croc stays 0/3 (called as Bane every time). Ra's al Ghul stays 0/3 under 3.5 and reaches 1/3 under 3.1.
- **Gemini never says "I don't know".** qwen answered `"unknown"` on 8 of 36 sessions. Both Gemini versions answered it on 0 of 36, at a flat mean confidence (0.84 for 3.5, 0.82 for 3.1) that includes wrong answers. Schema-constrained output cut parse failures from 27.8% to 0.0%, and neither property is free.

### Results

A real run of 36 sessions across all twelve villains, in three model chapters:

|                                    | baseline             | qwen (Groq)          | gemini-3.5-flash-lite | gemini-3.1-flash-lite (current) | random |
| ---------------------------------- | -------------------- | -------------------- | --------------------- | ------------------------------- | ------ |
| Attribution: exact                 | 30.6%                | 16.7%                | 13.9%                 | 27.8%                           | 8.3%   |
| Attribution: top-3                 | 77.8%                | 36.1%                | 41.7%                 | 50.0%                           | 25.0%  |
| Attribution: archetype             | 41.7%¹               | 36.1%                | 30.6%                 | 44.4%                           | ~20%   |
| Technique: precision / recall / F1 | 65.4% / 39.7% / 0.49 | 57.0% / 20.5% / 0.30 | 71.4% / 29.7% / 0.42  | 60.9% / 25.6% / 0.36            | :      |
| Coverage: high tier recall         | 89.7%                | 44.3%                | 66.0%                 | 55.7%                           | :      |
| Coverage: partial tier recall      | 0.0%                 | 0.0%                 | 0.0%                  | 3.5%                            | :      |
| **Parse-failure rate**             | 0.0%                 | **27.8%**            | **0.0%**              | **0.0%**                        | :      |

![Bar chart of technique recall by observability tier: baseline reaches 89.7% on high-observability techniques and 0% elsewhere; the current default model (gemini-3.1-flash-lite) reaches 55.7% on high, 3.5% on the partial tier, and 0% on camouflaged and no-evidence tiers](docs/images/detection-coverage.svg)

_The chart is generated from `mart_detection_coverage` by `docs/images/generate_coverage_chart.py`. It shows the most recent run only (currently `gemini-3.1-flash-lite`). The table is the record of all three chapters._

_The baseline column was measured with centroids recomputed from the whole corpus, evaluated sessions included. Since 2026-12-12 it uses a fixed reference with no evaluated session in it._

**Re-measured 2026-12-12** on 36 sessions, with that baseline and a corrected LLM input. This is a new measurement on a partly different set of sessions, so compare its two columns with each other rather than with the table above:

|                                         | baseline              | gemini-3.1-flash-lite |
| --------------------------------------- | --------------------- | --------------------- |
| Attribution: exact / top-3 / archetype  | 33.3% / 80.6% / 47.2% | 22.2% / 44.4% / 41.7% |
| Technique: precision / recall / F1      | 63.6% / 35.2% / 0.45  | 63.5% / 26.2% / 0.37  |
| Coverage: high / partial tier recall    | 87.2% / 0.0%          | 62.8% / 3.4%          |

The LLM often drops a villain's numeric prefix (`bane` for `60-bane`, 7 of 36), which this table counts as wrong. Resolving those names gives 30.6% exact and 52.8% top-3, which is what `make eval` reports for that run.

¹ Not comparable with the LLM columns. The baseline's archetype is looked up from its own villain guess, and 11 of its 15 archetype matches come free that way. Each LLM predicts archetype separately.

**What it adds up to:** the baseline still wins on pattern-matchable evidence, and in the re-measured run it leads on attribution and high-tier coverage. Between the models it is a trade, not a ranking: an answer that is sometimes missing or one that is sometimes confidently wrong, technique precision or villain attribution. This project measures that question rather than settling it. The full analysis is in [docs/04](docs/04-llm-triage.md).

## Quick start

There is no separate install step: `make dev-up` builds the service images, and `uv run`, which the Python targets use, creates the environment on first use.

```bash
make dev-up                        # Redpanda + honeypot + consumer
make attack VILLAIN=558-riddler    # run one villain against the honeypot
make transform                     # dbt build: seeds, models, tests
make triage                        # LLM triage (or baseline without a key)
make eval                          # accuracy report, latest triage run (SNAPSHOT=<id> for another)
make reconcile                     # data quality reconciliation
make coverage                      # detection coverage by observability tier
make dagster                       # orchestration UI on :3000
make dev-down
```

`GEMINI_API_KEY` is optional: without it, triage runs the rule-based baseline and every metric still reports. To use the LLM, set it in your shell before `make triage`:

```bash
export GEMINI_API_KEY=your-key          # bash
```

```powershell
$env:GEMINI_API_KEY = "your-key"        # PowerShell
```

## Requirements

- Docker
- `uv`, which manages the Python 3.11 interpreter for you
- `make`, the documented interface to everything here. Linux and macOS usually have it; on Windows, install it separately (for example `winget install ezwinports.make`)

## Configuration

All settings are environment variables. The CLI, console and dashboard processes do not load `.env`, so export them in your shell; `docker compose` does read `.env` for the container settings. `.env.example` lists the common ones.

| Variable                       | Default                                | Used by                                 |
| ------------------------------ | -------------------------------------- | --------------------------------------- |
| `GEMINI_API_KEY`               | empty                                  | LLM triage and the bat bot              |
| `TRIAGE_MODEL`                 | `gemini-3.1-flash-lite`                | LLM triage and the bat bot              |
| `TRIAGE_TIMEOUT_S`             | `30`                                   | LLM triage and the bat bot              |
| `KAFKA_BOOTSTRAP_SERVERS`      | `127.0.0.1:9092`                       | host processes; compose sets containers |
| `KAFKA_TOPIC`                  | `attack.events`                        | host processes; compose sets containers |
| `HONEYPOT_BASE_URL`            | `http://127.0.0.1:8000`                | simulator and console                   |
| `HONEYPOT_TRUST_FORWARDED_FOR` | off; `docker-compose.yml` turns it on  | honeypot                                |
| `SESSION_GAP_SECONDS`          | `120`; `make console` uses `900`       | honeypot container                      |
| `CONSUMER_FLUSH_MAX_MESSAGES`  | `5000`                                 | consumer container                      |
| `CONSUMER_FLUSH_INTERVAL_S`    | `30`; `make console` uses `3`          | consumer container                      |
| `LOG_LEVEL`                    | `INFO`                                 | triage CLI and consumer                 |

## Usage

The Quick start covers the headless pipeline. The console lets you play the villain yourself, and the dashboard shows the results.

```bash
make console       # backend on :8090: needs make dev-up first
make console-web   # static frontend, in a second terminal; open http://127.0.0.1:8091
make dashboard     # Batanalytics on :8501: needs make transform first
```

The console drives the same `StageMachine` as the headless simulator, with the same event envelope, gating and probability model. A human picks each technique instead of the autopilot. The frontend is in `console/` (no framework, no build step). The backend accepts only `http://127.0.0.1:8091`, so opening `index.html` from disk does not work.

A console run adds three things to the four attack stages:

- **Bat bot.** A deliberately adversarial chat that appears helpful while probing you. It opens only after a blocking consent notice that discloses the simulation and that typed text is retained locally. The model writes the dialogue; a small keyword extractor alone decides intent flags, refusal and whether to continue, within a hard 3-5 turn cap. Without a `GEMINI_API_KEY` it uses a script. Raw `user_text` stays out of marts and the committed sample partition, which `assert_no_user_text_in_sample` checks.
- **Counterstrike finale.** The Batcomputer accuses the suspect the triage model predicted, so a wrong prediction accuses the wrong villain. Console sessions are excluded from the evaluation marts by `session_source`.
- **Batanalytics dashboard.** A read-only Streamlit view of the marts: kill-chain funnel, technique efficacy, detection coverage and suspect ranking.

## Tests

```bash
make transform                     # builds the warehouse the dbt tests run against
make test                          # pytest, then dbt test
make lint-sql                      # sqlfluff
uv run ruff check .
uv run ruff format --check .
```

None of these needs Docker or a `GEMINI_API_KEY`. `.github/workflows/batcave-ids.yml` runs lint, tests and a dbt build in CI.

The end-to-end smoke test does need Docker. It runs all twelve villains through the pipeline without a key, adding to your local data, then plays one console run to the finale:

```bash
make e2e
```

## Layout

| Path | Contents |
| --- | --- |
| `services/` | Honeypot, consumer, simulator, triage and console backend |
| `console/` | Static console frontend |
| `dashboard/` | Streamlit dashboard |
| `transform/` | dbt project: models, tests and seeds |
| `orchestration/` | Dagster definitions |
| `data/` | Landed Parquet, quarantine and the DuckDB warehouse |
| `tests/` | pytest suite |
| `docs/` | Design documents and engineering log |

## Skills and Technologies Demonstrated

| Capability | Where |
| --- | --- |
| Streaming ingestion | `services/honeypot/` → Kafka → `services/consumer/` |
| At-least-once semantics and deduplication | `docs/03`, `transform/models/staging/` |
| Multi-grain warehouse design | Requests, attempts and chat turns joining on session |
| Partitioned Parquet lakehouse | `services/consumer/`, `data/raw/` |
| Transformation as code | `transform/`: staging → intermediate → marts |
| Data quality testing | dbt tests, quarantine path, `mart_reconciliation` |
| Handling malformed, late, duplicate, out-of-order data | `docs/03`: ten deliberate pathologies |
| Window-function analytics | `transform/models/intermediate/` |
| Train/test isolation in a data model | The observed / truth boundary, `docs/02` |
| Orchestration | `orchestration/`: Dagster |
| Measured LLM evaluation | `docs/04`: two tasks, tiered metrics, rule-based baseline |

## Notes

### Operational limits

- Every port is bound to `127.0.0.1`.
- `attack.events` has 3 partitions, replication factor 1 and 24-hour retention.
- The honeypot keeps the first 65,536 bytes of a request body and caps `X-Sim-Delay-Ms` at 5,000 ms. The simulator's HTTP client times out after 10 s.
- A run stops at 400 attempts.
- The consumer flushes at 5,000 messages or 30 s.
- `make triage` handles up to 60 sessions per call (`LIMIT=` changes it).
- The LLM sees at most 40 request paths and 5 request bodies of 200 characters per session. A call times out after 30 s and is retried once.
- The console holds 20 live sessions. Past that it frees a finished one, or, if none has finished, finishes the oldest idle session as `stalled` (publishing its `attack_run` without a finale) and retains its released state. A chat message is limited to 2,000 characters.
- The finale waits 45 s for the session to land, gives dbt 60 s and waits 120 s for the warehouse lock.
- The dashboard tries a locked warehouse 5 times, 0.5 s apart.

### Documentation

| Doc | Contents | Track |
| --- | --- | --- |
| [`docs/01-architecture.md`](docs/01-architecture.md) | Components, data flow, decisions and rejected alternatives | All |
| [`docs/02-data-model.md`](docs/02-data-model.md) | Event contracts, observed/truth boundary, dbt layers, tests | All |
| [`docs/03-attack-simulation.md`](docs/03-attack-simulation.md) | Villain behavior, signatures, ten data pathologies | All |
| [`docs/04-llm-triage.md`](docs/04-llm-triage.md) | Prompt contract, both evaluations, detection coverage | All |
| [`docs/05-local-environment.md`](docs/05-local-environment.md) | Docker, Kafka config, Dagster, Makefile, CI | A |
| [`docs/06-implementation-plan.md`](docs/06-implementation-plan.md) | Phases and checkpoints across all three tracks | All |
| [`docs/07-attack-chain.md`](docs/07-attack-chain.md) | Stage machine, technique catalog, gating, probability model | A |
| [`docs/08-interactive-experience.md`](docs/08-interactive-experience.md) | Console, bat bot, finale, dashboard | B |
| [`docs/ENGINEERING_LOG.md`](docs/ENGINEERING_LOG.md) | Bugs, diagnoses and tuning decisions: what broke, how it was caught, what changed | All |
| [`docs/exercises.md`](docs/exercises.md) | One-off demonstrations against the live stack, with real output | A |

**Tracks.** A is the headless pipeline and the shippable milestone. B adds the interactive console, bat bot, finale and dashboard, and is built through Phase 10. C is an optional cloud deployment: the same code on a local kind cluster, then on an ephemeral GKE cluster funded by the GCP Free Trial. C is **planned, not built**; `k8s-data-platform/` currently holds only its design handoff. Each track ends somewhere complete.

Infrastructure work (Terraform, Kubernetes, Airflow on the KubernetesExecutor) is confined to `k8s-data-platform/`. The pipeline never depends on it.

**The engineering log is worth a specific mention.** A rule-based classifier confused two villains on the same feature twice, in a dbt test and in a baseline model, before either was traced to the same ambiguity. A verification run silently shifted a reported number by 2.4 points until a mismatch with a published figure caught it. A JSON-validity check flagged 43 of 59 requests as invalid in a corpus with no malformed bodies, because it was answering the wrong question. Most of these were caught by a number that didn't add up, not by a test.

### Roster

Twelve villains, verified present in the source dataset. Clayface and Mad Hatter are absent from it under any name or alias. Man-Bat is present but excluded: his wings are not conducive to a keyboard.

## Attribution

Released under the [MIT License](LICENSE).

Villain metadata comes from [akabab/superhero-api](https://github.com/akabab/superhero-api) (MIT), a static dataset of 563 characters. The twelve used here are vendored as `transform/seeds/villains.csv`, so the pipeline has no runtime dependency on a third-party service.

Technique catalog mapped to [MITRE ATT&CK](https://attack.mitre.org/). ATT&CK is a registered trademark of The MITRE Corporation.

Batman and related characters are trademarks of DC Comics. This is a non-commercial technical demonstration.
