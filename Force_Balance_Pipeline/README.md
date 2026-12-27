# Force Balance Pipeline

[![ci](https://github.com/jivejong/Force_Balance_Pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/jivejong/Force_Balance_Pipeline/actions/workflows/ci.yml)
[![docs](https://github.com/jivejong/Force_Balance_Pipeline/actions/workflows/docs.yml/badge.svg)](https://github.com/jivejong/Force_Balance_Pipeline/actions/workflows/docs.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Raspberry Pi checks 60 planets every 15 minutes for disturbances in the Force. The telemetry is simulated, which is a relief for everyone involved.

## Description

This is a Star Wars-themed streaming ETL portfolio project:

1. A Raspberry Pi probe simulates Force telemetry and publishes it over MQTT to a desktop bridge.
2. The bridge lands it in Databricks Unity Catalog.
3. Auto Loader and dbt medallion layers (bronze, silver, gold) detect and classify disturbances.
4. An LLM agent decides what to do about each incident, but only behind a code-enforced constraint layer.
5. A local React dashboard shows the state and offers a manual deploy path through the same constraints.

The core claim: data survives edge and bridge outages with no gaps and no loss; if a cloud outage outlasts the upload retries, events are kept in a local file for recovery. One known exception: an ungraceful Windows shutdown can lose up to the broker's 10-second autosave interval of accepted messages.

The live system is off by default, with both Databricks jobs paused, and runs only for a live demonstration. The schedules below apply while it is running.

All telemetry is simulated. Reference data comes from [SWAPI](https://swapi.info), extended by a governed AI enrichment layer that was generated once, human-reviewed and frozen (it is never called at runtime; [doc 08](docs/08-ai-enrichment.md)).

## See it run

The dbt docs site shows the model lineage: https://jivejong.github.io/Force_Balance_Pipeline/

<!-- DEMO VIDEO: Jong adds the MP4 link here -->

## Design and architecture

```mermaid
flowchart LR
  subgraph EDGE["Edge"]
    PI["Pi probe<br/>60 planets, every 15 min"]
  end
  subgraph DESKTOP["Desktop"]
    BROKER["Mosquitto broker"]
    BRIDGE["ForceBridge<br/>NDJSON batches"]
    INTAKE["Web intake"]
    AGENT["Yoda agent<br/>ForceAgent, hourly :11"]
    CON["Constraint layer<br/>agent/constraints.py"]
  end
  GEM["Gemini"]
  subgraph DBX["Databricks"]
    VOL["UC volume"]
    AL["Auto Loader<br/>Job 1, every 2 h"]
    BRONZE["bronze.events"]
    SILVER["dbt silver"]
    GOLD["dbt gold<br/>readings, baseline, disturbances"]
    JOB2["Job 2<br/>baseline rebuild, daily"]
    DEP["gold.deployment"]
  end
  subgraph SERVING["Local serving"]
    PULL["ForceServe puller<br/>hourly :12"]
    PG[("Postgres")]
    API["Dashboard backend"]
    UI["React dashboard"]
    FORM["Manual deploy form"]
  end
  subgraph MON["Monitoring"]
    HC["Healthchecks S1-S5"]
  end

  PI -->|MQTT| BROKER
  INTAKE -->|report text| GEM
  INTAKE -->|report event| BROKER
  BROKER --> BRIDGE
  BRIDGE -->|Files API| VOL
  VOL --> AL
  AL --> BRONZE --> SILVER --> GOLD
  JOB2 --> GOLD
  GOLD -->|new incident| AGENT
  AGENT <-->|function calling| GEM
  AGENT --> CON
  FORM --> CON
  CON --> DEP
  GOLD -->|read-only pull| PULL
  DEP --> PULL
  PULL --> PG --> API --> UI
  UI --> FORM

  BRIDGE -.->|S1| HC
  AL -.->|S2| HC
  VOL -.->|S3| HC
  AGENT -.->|S4| HC
  PULL -.->|S5| HC
```

### How it flows

- The probe sweeps all 60 planets every 15 minutes and publishes each sweep as one burst. If the link is down it buffers to SQLite and replays when the link returns.
- The bridge writes one NDJSON file per completed scan to a Unity Catalog volume through the Files API. It also flushes at 4 MB, after 90 seconds or at 120 pending events.
- Job 1 runs every 2 hours (at :03 on even UTC hours): Auto Loader ingests with `trigger(availableNow=True)`, then dbt builds silver and gold and runs the tests.
- Job 2 rebuilds the per-planet 90-day baseline daily at 03:40 UTC, from probe data only.
- Detection and classification are deterministic SQL. A model never sits in the per-event path; the agent sees only an incident that already has a signature.
- Web reports go through a model that infers sensor-equivalent values. They can raise an incident but never enter a baseline.
- The agent is a Windows scheduled task on the desktop. The dashboard reads only the local Postgres copy, which the ForceServe puller refreshes with read-only queries.
- Five external dead-man's-switch checks (S1 to S5) watch the bridge, Job 1, data landing, the agent and the puller, so an alert shares no failure domain with the desktop or with Databricks.

### An agent behind hard constraints

Gemini (`gemini-3.1-flash-lite`) uses function calling to propose; code decides. The agent receives an already-classified incident and has five tools (context, available Jedi, available ships, deploy, stand down). No temperature is sent.

| Rule                   | Value                                                                             |
| ---------------------- | --------------------------------------------------------------------------------- |
| Severity floor         | below 4.40 forces a stand-down                                                    |
| Master severity        | above 12.0 needs at least one Jedi of rank master, council member or grand master |
| Concurrent deployments | at most 3 galaxy-wide                                                             |
| Party size             | at most 4 Jedi per deployment                                                     |
| Mission length         | 24 hours added to the travel time to give the release time                        |

A deployment must also name no Jedi twice, use Jedi and a ship with no open deployment, match the signature's specialty, and fit the ship's capacity. An illegal proposal is rejected with every reason that applies, not just the first. A rejected manual deployment writes nothing.

Humans get the first look: the agent decides an incident only in a cycle after the one that first saw it, and only when it was first seen at least 30 minutes before, which with Job 1 every 2 hours is about a 2-hour window. Manual deployments from the dashboard run the identical constraint code; `decided_by` (`yoda_agent` or `user`) is the only difference in the record.

The agent's evaluation is 24 fixtures run 3 times each, asserting on decision class and constraint compliance ([doc 06](docs/06-yoda-agent.md)).

### Living within Free Edition

Free Edition runs serverless compute only, with one 2X-Small SQL warehouse, so the design fits the quota instead of fighting it.

- **Job 1 cadence.** It was 15 minutes, then 30, then 60, and is now every 2 hours. At 30 minutes it exhausted the daily quota on each of 3 measured days.
- **Warm window.** The agent runs at :11 and the ForceServe puller at :12, inside Job 1's already-running warehouse window.
- **Poll gate.** The agent and the puller ask the Jobs API first (no warehouse time) and poll only after a new successful Job 1 run; otherwise the cycle costs 0 statements.
- **Quota blocks.** Between 2026-10-16 and 2026-10-27 there were 5 stretches without a Job 1 run, the longest 48.9 hours (one of the five is probably not a quota block). None have been recorded since the quota lifted on 2026-10-27, and the cause of the blocks was never established.
- **Inactivity.** The workspace can stop scheduling Job 1 after a period without a login (see [Outage evidence](#outage-evidence)), so the project logs in at least weekly.

| Measured cost                                    | Value                              |
| ------------------------------------------------ | ---------------------------------- |
| First live pull (7-day backfill, dimensions due) | 31 statements, 58.4 s, 83,024 rows |
| A steady publish                                 | 7 statements, about 10 s           |
| An idle agent cycle / a gated cycle              | 2 statements / 0 statements        |
| A rejected manual deploy                         | 3 statements, all reads            |

## Quick start

No cloud account needed. Check the [requirements](#requirements), then:

```bash
git clone https://github.com/jivejong/Force_Balance_Pipeline.git
cd Force_Balance_Pipeline
make demo
```

`make demo` starts its own Postgres container and loads the display fixtures into it, builds the dashboard and serves it on http://127.0.0.1:8082/ (Postgres is on 127.0.0.1:5434). Deploy is off in the demo. It uses no live credential and makes no call to Databricks, Gemini or a broker.

## Requirements

| To run            | You need                                                                                             |
| ----------------- | ---------------------------------------------------------------------------------------------------- |
| The demo          | Docker, Python 3.10 or later, Node 24 and make                                                        |
| The full pipeline | A Databricks Free Edition workspace, a Raspberry Pi and an MQTT broker ([doc 05](docs/05-platform-setup.md)) |

## Configuration

The demo needs no configuration. For the full pipeline, copy each example file to the name shown and fill it in. The real files are gitignored; never commit them.

| Example                                                  | Copy to                                  | Used by                        |
| -------------------------------------------------------- | ---------------------------------------- | ------------------------------ |
| [`.env.example`](.env.example)                           | `.env`                                   | Databricks scripts and dbt     |
| [`.env.bridge.example`](.env.bridge.example)             | `.env.bridge`                            | Bridge and backfill upload     |
| [`.env.mqtt.example`](.env.mqtt.example)                 | `.env.mqtt`                              | Bridge broker login            |
| [`.env.intake.example`](.env.intake.example)             | `.env.intake`                            | Web intake model key           |
| [`.env.intake.mqtt.example`](.env.intake.mqtt.example)   | `.env.intake.mqtt`                       | Web intake broker login        |
| [`infra/pi/probe.env.example`](infra/pi/probe.env.example) | `/etc/force-probe/probe.env` (on the Pi) | Probe                          |

The agent reads `.env.agent`, and the puller and dashboard backend read `.env.serving`; [doc 05](docs/05-platform-setup.md) covers both.

## Usage

Stop or remove the demo:

```bash
make demo-down    # stops the database and keeps its data
make demo-clean   # removes the container, volume and local files
```

To start or stop the live system, follow [doc 09](docs/09-live-runbook.md) in order.

## Tests

```bash
make test             # Python and node suites
make test-dashboard   # builds and tests the dashboard (run npm ci in dashboard/ first)
make check-dbt        # dbt manifest check
```

`make test` expects the project venvs (`edge/.venv`, `serving/.venv`), and the serving suite needs a local Postgres on 127.0.0.1:5433 and a `.env.serving`. CI overrides the interpreters; see [doc 05](docs/05-platform-setup.md), "CI (GitHub Actions)".

| Suite                         | Tests                                                   |
| ----------------------------- | ------------------------------------------------------- |
| agent                         | 584                                                     |
| edge                          | 548                                                     |
| ingest                        | 356                                                     |
| intake                        | 328                                                     |
| serving                       | 238                                                     |
| scripts                       | 34                                                      |
| intake page (node)            | 205                                                     |
| dashboard (node)              | 52                                                      |
| Pester (desktop task scripts) | 72                                                      |
| dbt                           | 10 models, 4 seeds, 115 tests, 81 unit tests, 2 sources |

Every new test was mutation-checked: the production code is broken on a copy outside the repository and the test must fail on an assertion, because an error does not count as a catch.

CI runs in six jobs (`python`, `serving` against a throwaway Postgres, `node`, `dbt`, `demo`, and `pester` on Windows), with no secrets and no warehouse, Gemini, broker or Pi. A manifest check after `dbt parse` fails if the dbt project no longer has exactly the expected resource counts above ([`scripts/check_dbt_manifest.py`](scripts/check_dbt_manifest.py)).

## Outage evidence

Unplugging things is easy. Showing that nothing went missing takes queries.

The probe's SQLite store is write-ahead and deletion waits for the broker's acknowledgement, so a crash between a sweep and its publish loses nothing. The bridge acknowledges an MQTT message only after its event has landed or is in the local dead-letter file.

### Edge to broker, 2026-09-29

- The link was cut on the Pi itself for 42 minutes 52 seconds.
- `bronze.events` held the 180 buffered rows spanning the outage, their arrival clustered within 2 seconds of the replay.
- Proven three independent ways (workspace SQL, the Pi's journal, the bridge's landing log), with no gaps and no duplicates.
- Query: [`ingest/phase3_checkpoint.sql`](ingest/phase3_checkpoint.sql).

### Scheduled outages

The probe can force itself offline for 1 to 3 hours about twice a day. In the Phase 4 checks, a scheduled window with a backlog of 300 landed 300 rows over 5 scans with 0 duplicates ([`ingest/phase4_checkpoint.sql`](ingest/phase4_checkpoint.sql), p4-8).

### Bridge and broker

- A roughly 22-hour bridge outage (2026-10-09/10) delivered intact on a manual restart.
- In a deliberate bridge outage of about 41 minutes, the broker held three scans for the offline persistent session and delivered them when the bridge reconnected, with nothing buffered on the Pi.
- On 2026-10-14 the desktop rebooted and nothing restarted the broker, so scans stopped landing for about eleven hours. After recovery, each of the 45 fifteen-minute slots from 06:30Z to 17:30Z held exactly 60 probe events: 2,700 events and 2,700 distinct ids, 42 of the slots (2,520 events) arrived replayed, and `silver_rejects` gained 0 rows.

### Cloud side, 2026-11-03 to 11-17

- The workspace stopped scheduling Job 1 from 2026-11-03 16:03Z to 2026-11-17 02:03Z after a period without a login. The bridge kept landing files.
- When Job 1 resumed, every UTC day from 2026-11-02 to 2026-11-16 held 96 scans and 5,760 events, with 0 duplicate event ids and no interval between scans over 15.0 minutes.
- Ingest lag reached 321.81 hours (314.06 hours for the oldest day ingested entirely after the stop) and every event landed.
- Query: [`ingest/phase8_outage_check.sql`](ingest/phase8_outage_check.sql).

The catch-up also exposed a row-cap limit in the local puller, fixed with per-table paging ([doc 05, Serving (Phase 7)](docs/05-platform-setup.md#serving-phase-7)).

### Monitoring

S1 went down at exactly the period plus grace (30 minutes) in a real outage and back up on its first ping. The checks fired, but the alert email had never been verified, so nothing was delivered; that was found and fixed on 2026-10-14.

The first live manual deployment, on 2026-11-20, tested the constraints too: a party rejected with two reasons wrote nothing, and the party submitted next was accepted and recorded as one `decided_by = 'user'` row.

## Layout

| Folder       | Contents                                                                                                     |
| ------------ | ------------------------------------------------------------------------------------------------------------ |
| `agent/`     | The Yoda agent: constraint layer, Gemini loop, Statement API client, evaluation fixtures                     |
| `dashboard/` | The React and Vite dashboard and its node tests                                                              |
| `data/`      | The SWAPI snapshot and the enrichment corrections                                                            |
| `docs/`      | The design docs 00-09, the engineering log and the phase results                                             |
| `edge/`      | The probe simulator (`forcesim`, `probe_sim.py`) and the 90-day backfill generator                           |
| `infra/`     | Docker Compose files, Mosquitto config, Raspberry Pi service files and the Windows task registration scripts |
| `ingest/`    | The collector bridge, Auto Loader notebook, and the per-phase checkpoint SQL                                 |
| `intake/`    | The web intake: server, model core, page and fixtures                                                        |
| `resources/` | The Databricks job definitions (Job 1 and Job 2)                                                             |
| `scripts/`   | The demo launcher, the dbt manifest check and the enrichment and seed builders                               |
| `serving/`   | The puller, the local Postgres schema and views, and the dashboard backend                                   |
| `warehouse/` | The dbt project (`warehouse/dbt`)                                                                            |

## Skills and technologies demonstrated

- **Edge and messaging:** Python on a Raspberry Pi, MQTT with Mosquitto, SQLite store-and-forward
- **Data engineering:** Databricks Unity Catalog, Auto Loader, dbt medallion layers, deduplication and late-data handling
- **AI:** Gemini function calling behind code-enforced constraints, fixture-based agent evaluation
- **Serving and web:** Postgres, a Python backend, React and Vite
- **Operations:** dead-man's-switch monitoring, Windows scheduled tasks, GitHub Actions, Docker Compose

## Notes

### Known limits

- Queued messages across a broker restart are untested live (engineering log, Open items: "Queued-message persistence across a broker restart is untested live").
- The shutdown exception in the [Description](#description) is logged under Open items: "A Windows shutdown stops the broker ungracefully".
- An incident that arrives while the fleet cap is full is stood down permanently. It is not retried when a slot frees up.

### Documentation

| Doc                                        | Title                                                              |
| ------------------------------------------ | ------------------------------------------------------------------ |
| [00](docs/00-session-handoff.md)           | Session handoff                                                    |
| [01](docs/01-architecture.md)              | Architecture                                                       |
| [02](docs/02-event-contract.md)            | Event contract                                                     |
| [03](docs/03-data-model.md)                | Data model                                                         |
| [04](docs/04-edge-simulators.md)           | Edge simulator and web intake                                      |
| [05](docs/05-platform-setup.md)            | Platform setup                                                     |
| [06](docs/06-yoda-agent.md)                | Yoda agent and deployment decisions                                |
| [07](docs/07-implementation-plan.md)       | Implementation plan                                                |
| [08](docs/08-ai-enrichment.md)             | AI enrichment layer                                                |
| [09](docs/09-live-runbook.md)              | Live start and stop runbook                                        |
| [Engineering log](docs/ENGINEERING-LOG.md) | What happened, in order, including what broke and how it was found |

### How this repository is developed

This repository is a one-way mirror of the `Force_Balance_Pipeline` folder of [jivejong/JiveRepo](https://github.com/jivejong/JiveRepo), where development happens. Commit SHAs cited in the docs refer to JiveRepo. Issues are disabled here.

## Attribution

MIT license, see [LICENSE](LICENSE).

Star Wars reference data courtesy of [swapi.info](https://swapi.info), a community-maintained mirror of the original SWAPI project by Paul Hallett. Star Wars is a trademark of Lucasfilm Ltd. This is an unaffiliated, non-commercial portfolio exercise.
