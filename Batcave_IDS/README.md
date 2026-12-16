# Batcave IDS

Streaming data pipeline that simulates a five-stage intrusion, lands the telemetry in a Parquet
lakehouse, transforms it with dbt, and asks an LLM to reconstruct both the attacker's identity and
the MITRE ATT&CK techniques they used: scored against ground truth the model never sees.

Runs entirely locally. Kafka, DuckDB, Docker. No cloud account, no trial period, no credentials.

---

## Prerequisites

Docker, Python 3.11+, and **`make`**. The Makefile is the entire documented interface (`make
dev-up`, `make attack`, ...): on Linux and macOS `make` is preinstalled or ubiquitous; on Windows
it is not and must be installed separately (e.g. `winget install ezwinports.make`). `uv` manages
the Python 3.11 interpreter itself, so no separate Python install is required beyond `uv`.

---

## What this demonstrates

| Capability                                             | Where                                                     |
| ------------------------------------------------------ | --------------------------------------------------------- |
| Streaming ingestion                                    | `services/honeypot/` → Kafka → `services/consumer/`       |
| At-least-once semantics and deduplication              | `docs/03`, `transform/models/staging/`                    |
| Multi-grain warehouse design                           | Requests, attempts, and chat turns joining on session     |
| Partitioned Parquet lakehouse                          | `services/consumer/`, `data/raw/`                         |
| Transformation as code                                 | `transform/`: staging → intermediate → marts              |
| Data quality testing                                   | dbt tests, quarantine path, `mart_reconciliation`         |
| Handling malformed, late, duplicate, out-of-order data | `docs/03`: ten deliberate pathologies                     |
| Window-function analytics                              | `transform/models/intermediate/`                          |
| Train/test isolation in a data model                   | The observed / truth boundary, `docs/02`                  |
| Orchestration                                          | `orchestration/`: Dagster                                 |
| Measured LLM evaluation                                | `docs/04`: two tasks, tiered metrics, rule-based baseline |

---

## The scenario

Lex Luthor has done the reconnaissance and left the Rogues Gallery an application. You pick a
villain and run a four-stage intrusion against a honeypot posing as Batcave infrastructure:
network intrusion, initial exploit, lateral movement, and action on objectives.

Each villain's six powerstats gate which MITRE ATT&CK techniques they can even attempt and how
likely each is to succeed. Killer Croc at intelligence 19 gets three blunt options. Ra's al Ghul at
100 gets the full catalog, including the quiet techniques.

Every request and every attempt is captured. SQL scores each session. Sessions crossing the
threshold go to an LLM analyst, which sees **only what the HTTP sensor logged** and must reconstruct
who attacked and what they did.

The theme is a delivery vehicle. Underneath it is a conventional ingest → land → transform → serve
pipeline with documented handling of bad data and a real evaluation harness.

---

## Decision log

Every non-obvious technology choice, with what it displaced. Full rationale: `docs/01-architecture.md`.

| Chosen                                 | Over                                      | Why                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------------- | ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Kafka (Redpanda)                       | A managed cloud streaming service         | One container, no account, no expiry. Real sub-second delivery semantics rather than simulated ones: managed alternatives had minimum buffering windows in the tens of seconds. Kafka also appears in far more data-engineering job descriptions than any vendor-specific service.                                                                                                                                                                                                                    |
| DuckDB                                 | A cloud warehouse (Snowflake, BigQuery)   | Trial warehouses expire, which means the repository stops being runnable months after it's written. DuckDB reads the landed Parquet directly, needs no server, and produces identical SQL semantics for everything here.                                                                                                                                                                                                                                                                              |
| At-least-once, deduplicated downstream | Idempotent producing                      | Duplicates are made to actually occur (idempotent producing is deliberately disabled) so the deduplication logic is exercised against real duplicate rows, not asserted against a scenario that never happens.                                                                                                                                                                                                                                                                                        |
| One topic, four event kinds            | Separate topics per kind                  | A discriminated envelope keeps ordering guarantees intact across every event for a session, since they all share the `session_id` partition key. Separate topics would break per-session ordering across kinds: exactly what `mart_detection_correlation` depends on.                                                                                                                                                                                                                                 |
| MITRE ATT&CK technique IDs             | Invented technique names                  | The catalog gets authored either way, so real ATT&CK IDs cost nothing extra and turn the project from a game into a detection-engineering exercise. Every ID verified against attack.mitre.org.                                                                                                                                                                                                                                                                                                       |
| Observability tiers on techniques      | A flat accuracy number                    | An HTTP sensor cannot see every technique. Modeling that explicitly turns a bare accuracy claim into a detection coverage gap analysis: what a real security team would actually produce.                                                                                                                                                                                                                                                                                                             |
| Dagster                                | Airflow                                   | Native dbt integration gives asset-level lineage almost for free, and the resulting asset graph is far more legible to a reader than a DAG of opaque shell tasks. Airflow is planned for the optional cloud deployment (Track C, `k8s-data-platform/`, not yet built), so both would be represented rather than duplicated.                                                                                                                                                                           |
| Infrastructure as an optional layer    | Terraform/Kubernetes in the core pipeline | A single stateless service and a local broker don't justify a cluster, so the pipeline never needs one: it runs on a laptop with `make`. Terraform and Kubernetes are confined to `k8s-data-platform/`, a planned (not yet built) optional deployment of the same code to kind and GKE where infrastructure is the actual subject. Nothing in the pipeline depends on it. **Removing a technology from where it didn't earn its place is a stronger signal than including it because it looks good.** |

---

## Honest limitations

Stated before the numbers below, not after: a reader should know what the results can and can't
claim before seeing what they say.

- **Synthetic data.** Every villain, request, and outcome is simulated. Nothing here reflects a real
  intrusion, and the point is the pipeline and the evaluation methodology, not the realism of any
  individual attack.
- **Single-node broker.** Redpanda runs as one container with no replication: the durability and
  failover story a real production Kafka cluster provides isn't being demonstrated, only the
  producer/consumer/ordering semantics that run identically on top of it.
- **DuckDB's single-writer lock.** Only one process can hold a write connection to the warehouse at a
  time. Dagster and an open DuckDB CLI session can't write concurrently, and the orchestration layer's
  own concurrency pool exists specifically to keep the scheduler and the sensor from colliding with
  each other for the same reason.
- **Cookie-based sessionization hands the defender continuity a real attacker wouldn't give up.** An
  opaque, gap-enforced cookie lets a villain who rotates source IPs and user agents (Penguin's
  henchmen) stay correlated as one session for measurement purposes. A real attacker rotating
  identifiers specifically to evade correlation is unlikely to also carry a stable cookie that
  re-links their own requests: this is a deliberate simplification so the rotation features can
  exist and be measured at all, not a claim that session continuity survives real evasion.
- **Compressed-clock timing, with the compression factor recorded per run.** Most corpus generation
  runs with idle gaps between requests compressed for iteration speed, which measurably flattens
  `inter_request_stddev_ms` below roughly `time_scale` 0.1: the compressed gaps fall under the HTTP
  round-trip noise floor and the feature starts measuring network jitter instead of villain pacing.
  Every run records its real `timing_compression_factor` on `attack_runs`, so which numbers came from
  a faithful clock versus a compressed one is always answerable from the data itself, not from
  memory.
- **Low observability is one label covering two different detection postures, split 8-to-1.** Eight
  catalog techniques never produce an HTTP request at all: no event exists, so recall there is a
  hard ceiling, not a model failure. One (`valid_accounts`) does land a real request that's
  indistinguishable from legitimate use: camouflaged, not invisible, and recall is at least
  theoretically possible from session context.
- **`deploy_batbot`'s evidence is structurally unmeasurable in Track A specifically**, independent of
  sample size or model quality: its detection signature is `chat_turns_completed`, and Track A's
  headless simulator never produces a chat turn: the honeypot answers the endpoint it targets
  (`/api/v1/assistant`) with a 404.
  Track B's bat bot now exists and does produce chat turns, but only for a human playing through the
  console, so the headless corpus that the evaluation runs on still cannot show recall on this
  technique, and the exclusion stands (`docs/07`).
- **Three models across two providers have been run through this pipeline, and none of the three
  results should stand in for "what LLM triage does" in general.** The first chapter ran on Groq's
  free tier against `qwen/qwen3.8-27b` (a substitute for the originally planned model, which Groq
  removed from serving entirely); free-tier rate limits contributed to roughly a third of that
  chapter's parse failures. Groq was dropped afterward for an operational reason, not a quality one:
  it doesn't cooperate with the maintainer's VPN. `gemini-3.5-flash-lite` on Gemini is not rate-limited
  the same way and uses schema-constrained structured output instead of plain JSON mode. The current
  default, `gemini-3.1-flash-lite`, was a deliberate swap re-verified the same way every forced swap
  was: and turned out to be a genuine trade, not an upgrade: measurably better at villain attribution,
  measurably worse at technique reconstruction and detection coverage than 3.5. All three chapters
  measure genuinely different things; full comparison in `docs/04-llm-triage.md`.
- **The Killer Croc / Ra's al Ghul finding was qwen-specific and mostly did not replicate under
  either Gemini version.** Under qwen it was the project's most interesting result: real signal on
  two villains the baseline scored 0/3 on, at an n of 2 real responses each. Killer Croc stayed 0/3
  under both Gemini chapters: the same wrong villain (Bane) called all three times, under both
  versions. Ra's al Ghul stayed 0/3 under 3.5 but broke to 1/3 under 3.1: one genuine hit, not
  enough to call the signal reliably recoverable, but enough to soften "did not replicate" to "mostly
  did not replicate." Treat the original finding as a property of one model on a
  small sample, not a settled claim about LLM triage.
- **Calibrated uncertainty ("I don't know" instead of a confident wrong guess) was observed under
  qwen and is absent under both Gemini versions.** qwen answered `"unknown"` on 8 of 36 sessions;
  Gemini 3.5 and Gemini 3.1 both answered `"unknown"` on 0 of 36, at a flat ~0.83 mean confidence
  including on wrong answers, for both. This is the other half of a real trade: Gemini's
  schema-constrained output drove parse failures to 0.0% (from qwen's 27.8%), a genuine reliability
  win, but the model that never fails to produce valid JSON is also the one that never declines to
  answer: stable across both Gemini generations, not a one-version quirk. Neither property is free.

---

## The two evaluations

Ground truth: the villain, the techniques, the outcomes: is isolated in the data model and never
reaches the model. `assert_no_ground_truth_leakage` walks the dbt lineage graph and fails the build
if any model tagged `triage_input` has a `ground_truth` ancestor.

**Attribution:** which of twelve villains was this? Reported as exact match, top-3, and archetype.
Random baselines are 8.3%, 25%, and ~20%.

**Technique reconstruction:** which ATT&CK techniques were used? Reported as precision, recall, and
F1, plus tactic-level recall and hallucination rate.

Technique recall is reported **by observability tier**, because an HTTP sensor cannot see everything.
Of 23 techniques in the catalog, 7 leave a distinctive trace in web logs and 7 leave ambiguous
signal. The remaining 9 aren't one bucket: 8 never reach the honeypot at all: no HTTP request
happens, so recall there is a hard ceiling, not a model failure: and 1, T1078 Valid Accounts, does
land a real request that just looks like legitimate use, for the same reason it's one of the most
common real initial-access techniques: a successful login with legitimate credentials looks like a
successful login. Recall on that one is theoretically possible from session context; recall on the
other 8 isn't possible from the event log at all, because there is no event.

**A second limit, resolved in Phase 6 rather than stated as an open gap:** the simulator originally
picked techniques in strict catalog order rather than at random, so the last entries in a long
stage-4 list were never reached, leaving 4 of 23 techniques with zero attempts: recall for them was
undefined rather than zero, since an attacker can't fail to be caught doing something they never did.
Fixed by shuffling candidates per stage before selection (deterministic per seed, uniform over many).
Confirmed on the re-run corpus: **all 23 catalog techniques are reachable**, and every coverage figure
below is measured over the full 23, not a reduced denominator.

That turns a bare accuracy number into a detection coverage gap analysis, which is what a security
team would actually produce: including being explicit about what the corpus cannot measure.

Both tasks are also run by a rule-based baseline. If the LLM does not beat a regex on
high-observability techniques, the README says so.

### Results (real run, 36 sessions across all twelve villains, three model chapters)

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

_Generated from `mart_detection_coverage` by `docs/images/generate_coverage_chart.py`: hand-written
SVG, regenerates whenever the numbers do, no plotting dependency. Reflects whichever model most
recently ran (currently `gemini-3.1-flash-lite`): the underlying table holds one live `llm` row per
session, not a per-chapter history, so the chart is always a snapshot of the current default, not a
cross-model comparison. The table above it is the durable record of all three chapters._

_The baseline column was measured with centroids recomputed from the whole corpus, evaluated sessions
included. Since 2026-12-12 it uses a fixed reference with no evaluated session in it._

**Re-measured 2026-12-12** on 36 sessions, with that baseline and a corrected LLM input. This is a new
measurement on a partly different set of sessions, so compare its two columns with each other rather
than with the table above:

| | baseline | gemini-3.1-flash-lite |
|---|---|---|
| Attribution: exact / top-3 / archetype | 33.3% / 80.6% / 47.2% | 22.2% / 44.4% / 41.7% |
| Technique: precision / recall / F1 | 63.6% / 35.2% / 0.45 | 63.5% / 26.2% / 0.37 |
| Coverage: high / partial tier recall | 87.2% / 0.0% | 62.8% / 3.4% |

The LLM often drops a villain's numeric prefix (`bane` for `60-bane`, 7 of 36), which this table counts as
wrong. Resolving those names gives it 30.6% exact and 52.8% top-3, which is what `make eval` reports
for that run.
The baseline still leads on attribution and high-tier coverage. Details: `docs/04-llm-triage.md`.

¹ Not apples-to-apples with any LLM chapter: the baseline's archetype guess is a mechanical lookup
on its own villain guess (right villain ⇒ right archetype, for free), and 11 of its 15 archetype
matches are exactly that: only 4 are genuine wrong-villain-same-family hits. Every LLM's archetype
field is independently predicted, asked for separately from the villain guess, so qwen's 36.1%,
gemini-3.5's 30.6%, and gemini-3.1's 44.4% are all real family-level recognition. Full breakdown:
`docs/04-llm-triage.md`.

**Baseline still wins on pattern-matchable evidence, under all three LLM chapters.** Beyond that, this
is a trade, not a ranking, and the three chapters tell different stories:

- **qwen** found real signal on Killer Croc and Ra's al Ghul: two villains the baseline scored 0/3
  on: including a calibrated `"unknown"` on Ra's al Ghul (confidence dropping to 0.45) rather than a
  confident wrong guess. That result came at a real cost: a 27.8% parse-failure rate, partly caused by
  Groq's free-tier rate limits.
- **gemini-3.5-flash-lite** was dramatically more reliable: **0.0% parse failures** across all 36
  sessions, a real, mechanism-explained improvement from schema-constrained structured output rather
  than plain JSON mode: and improved technique reconstruction and high-tier coverage over qwen. But
  it did not reproduce the Killer Croc / Ra's al Ghul result (both 0/3 again), and it never answered
  `"unknown"`: 0 of 36, at a flat ~0.84 mean confidence including on wrong answers.
- **gemini-3.1-flash-lite (current)** is not a strict upgrade over 3.5: it's a different point on the
  same trade. Attribution improves across the board (exact nearly doubles, 13.9% → 27.8%), but
  technique reconstruction and high-tier coverage both fall (precision 71.4% → 60.9%, high-tier
  recall 66.0% → 55.7%). Killer Croc is still 0/3, same wrong villain (Bane) both Gemini versions;
  Ra's al Ghul breaks to 1/3, one genuine hit not seen under either prior chapter. Parse failures stay
  at 0.0%, and it still never answers `"unknown"`. The malformed-slug hallucination pattern (a real
  villain guess missing its numeric prefix) also got more frequent under this swap: 6 of 36 versus
  3.5's 2 of 36: worth a validation-layer fix sooner rather than later given the trend.

Which trade a deployment should want: an answer that's sometimes missing versus an answer that's
always present but sometimes confidently wrong, or technique-reconstruction precision versus villain-
attribution accuracy: is a real operational question this project measures rather than resolves.
Full results including the villain-slug hallucination pattern (recurring, worsening, same root cause
across all three models), the Two-Face/Killer-Croc confusion (a related but distinct data point, not
a confirmation), and a hand spot-check of every model's evidence fields: `docs/04-llm-triage.md`.

### One deliberate simplification, stated up front

Requests are grouped into sessions by an opaque cookie the honeypot sets, gap-enforced. That lets a
villain who rotates source IPs and user agents (Penguin's henchmen, high-intelligence evasion) stay
one session while the rotation still registers in the `distinct_source_ips` / `distinct_user_agents`
features. It also hands the defender continuity a real rotating attacker wouldn't give up: someone
rotating identifiers to evade correlation is unlikely to also carry a cookie that re-links their
requests. Real sessionization under adversarial rotation is probabilistic and hard; the cookie is a
deliberate simplification so the rotation features can exist and be measured, not a claim that
cookie continuity survives evasion. Called out here rather than left implied (details: `docs/02`).

---

## Data quality: ten deliberate pathologies

Most portfolio pipelines only ever run on clean data. This one injects ten failure modes into the
**observed** request stream: never into ground truth: at fixed rates (`services/simulator/pathologies.yml`),
so the consumer and the dbt layer have something real to handle. `make pathology-check` runs a
seeded corpus with every pathology enabled, consumes the topic back raw, and counts each one in real
data. Counts below are from a `runs=12`, `time_scale=0.02`, `seed=0` corpus: 144 sessions, 2,592
request events on the topic:

| #   | Pathology                | Injection                                               | Observed count | Handled in                          |
| --- | ------------------------ | ------------------------------------------------------- | -------------- | ----------------------------------- |
| 1   | Duplicate delivery       | ~2% re-sent with identical `event_id`                   | 40             | dedupe (Phase 5)                    |
| 2   | Out-of-order `client_ts` | shuffled within a 30s window                            | 137            | never order on `client_ts`          |
| 3   | Unkeyed messages         | ~1% with a null Kafka key                               | 24             | land normally; span partitions      |
| 4   | Late arrivals            | ~1% with `client_ts` 1–6h old                           | 36             | partition on `received_at`          |
| 5   | Malformed JSON bodies    | ~3% truncated/unbalanced                                | 21             | `body_is_valid_json = false`        |
| 6   | Undeserializable         | ~0.2% raw non-JSON bytes                                | 2              | quarantine (Phase 4 consumer)       |
| 7   | Missing required fields  | ~0.5% null `source_ip` / null `path`                    | 12 / 16        | null-ip kept, null-path quarantined |
| 8   | Schema drift             | mid-run bump to `schema_version=v2` + `tls_fingerprint` | 1,141          | staging tolerates the new column    |
| 9   | Clock skew               | future `received_at` / negative `response_time_ms`      | 20 / 24        | quarantine / clamp to null          |
| 10  | Burst                    | occasional 10x rate spike                               | 78             | consumer lag recovers, no loss      |

Two counts are split because the halves diverge downstream: missing fields (null `source_ip` is kept
and fed to a ratio, null `path` is quarantined) and clock skew (future `received_at` is quarantined,
negative `response_time_ms` is clamped to null and counted). Schema drift is high because the bump
persists for the rest of a run once it fires mid-session, so every later request in that run carries
the new column. Phase 3 verifies these are all **present and distinguishable in real consumed data**;
the consumer (Phase 4) and dbt (Phase 5) verify each is correctly handled. Two more coexisting cases
the checkpoint separates: Two-Face's deliberate duplicate _requests_ (distinct `event_id`) must
survive the dedupe that removes duplicate _delivery_ (identical `event_id`).

---

## Architecture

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

_Capture instructions: `make dagster`, open `http://127.0.0.1:3000`, go to Assets → view as graph,
select all, and screenshot the full lineage. The interesting shape to have on screen: `raw_events` on
the left, the dbt-model bands (`raw`/`staging`/`marts` group colors) in the middle, and the
`triage/raw_triage_predictions` node sitting between `mart_threat_scores` and
`fct_intervention_orders`: that's the Python step in the middle of the dbt graph, and it's the one
thing a static docs/01 diagram can't show as convincingly as the real tool can._

**Consumer lag during a burst, from Redpanda Console** (`docker compose up`, console on `:8080`):

![Redpanda Console showing attack.events consumer lag climbing during a burst of simulator traffic, then draining back to zero](docs/images/redpanda-lag.png)

_Capture instructions, verified for real before writing them down: with the stack up, open
`http://localhost:8080` → Topics → `attack.events` → Consumer Groups, start watching lag, then in
another terminal run `make attack-all TIME_SCALE=0.02` (the harness's fast default, not `1.0`) to
produce a real burst. **`TIME_SCALE=1` (faithful) does not work for this**: at real villain pacing,
requests trickle in well within the consumer's 30-second flush window and lag never leaves zero; only
a compressed time scale bunches all twelve villains' traffic tightly enough to outrun it. Verified: a
fresh `TIME_SCALE=0.02` run took `TOTAL-LAG` from 0 to a peak of 322 (`rpk group describe
attack-events-writer`) and back to 0 within the 30-second window, no manual tuning needed. Screenshot
while lag is visibly nonzero and climbing, ideally with enough history in view to also show it draining
back down: that drain is the more informative half, since it's the proof the consumer keeps up rather
than falls permanently behind._

---

## Quickstart

There is no separate install step: `make dev-up` builds the service images, and `uv run`, which the
Python targets use, creates the environment on first use.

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

See [Prerequisites](#prerequisites) above. `GEMINI_API_KEY` is optional: without it, triage runs the
rule-based baseline and every metric still reports.

**Track B, built through Phase 10: interactive console.** With the stack up (`make dev-up`),
`make console` runs a small FastAPI backend on `:8090` that lets a person play a villain through the
same `StageMachine` the headless simulator drives: same event envelope, same gating and probability
model, just a human choosing the technique instead of the autopilot. `make console-web` serves the
static frontend (`console/`, no framework, no build step) on `:8091`; open
`http://127.0.0.1:8091`. The backend accepts only that origin, so opening `index.html` from
disk does not work. A run now has three parts
beyond the four attack stages:

- **Bat bot.** A deliberately adversarial chat that appears helpful while probing the player. It
  opens only after a blocking consent notice that discloses the simulation and that typed text is
  retained locally. The model writes the dialogue; a small keyword extractor alone decides
  intent flags, refusal, and whether the conversation continues, inside a hard 3-5 turn cap. Without
  a `GEMINI_API_KEY` it falls back to a scripted bot. Raw `user_text` stays out of marts and out of
  the committed sample partition, which `assert_no_user_text_in_sample` checks directly.
- **Counterstrike finale.** After the run, the Batcomputer accuses a suspect taken from the triage
  model's own prediction, so a wrong prediction accuses the wrong villain. Console sessions are
  excluded from the eval-facing marts by `session_source`.
- **Batanalytics dashboard.** `make dashboard` serves a read-only Streamlit view of the marts on
  `:8501` (kill-chain funnel, technique efficacy, detection coverage, suspect ranking); run
  `make transform` first.

```bash
make console       # backend on :8090: needs make dev-up first
make console-web   # static frontend, in a second terminal; open http://127.0.0.1:8091
make dashboard     # Batanalytics on :8501: needs make transform first
```

---

## Configuration

All settings are environment variables. The CLI, console and dashboard processes do not load `.env`,
so export them in your shell; `docker compose` does read `.env` for the container settings.
`.env.example` lists the common ones.

| Variable                       | Default                                            | Used by                                   |
| ------------------------------ | -------------------------------------------------- | ----------------------------------------- |
| `GEMINI_API_KEY`               | empty                                              | LLM triage and the bat bot                |
| `TRIAGE_MODEL`                 | `gemini-3.1-flash-lite`                            | LLM triage and the bat bot                |
| `TRIAGE_TIMEOUT_S`             | `30`                                               | LLM triage and the bat bot                |
| `KAFKA_BOOTSTRAP_SERVERS`      | `127.0.0.1:9092`                                   | host processes; compose sets containers   |
| `KAFKA_TOPIC`                  | `attack.events`                                    | host processes; compose sets containers   |
| `HONEYPOT_BASE_URL`            | `http://127.0.0.1:8000`                            | simulator and console                     |
| `HONEYPOT_TRUST_FORWARDED_FOR` | off; `docker-compose.yml` turns it on              | honeypot                                  |
| `SESSION_GAP_SECONDS`          | `120`; `make console` uses `900`                   | honeypot container                        |
| `CONSUMER_FLUSH_MAX_MESSAGES`  | `5000`                                             | consumer container                        |
| `CONSUMER_FLUSH_INTERVAL_S`    | `30`; `make console` uses `3`                      | consumer container                        |
| `LOG_LEVEL`                    | `INFO`                                             | triage CLI and consumer                   |

---

## Running the tests

```bash
make transform                     # builds the warehouse the dbt tests run against
make test                          # pytest, then dbt test
make lint-sql                      # sqlfluff
uv run ruff check .
uv run ruff format --check .
```

None of these needs Docker or a `GEMINI_API_KEY`. `.github/workflows/batcave-ids.yml` runs lint,
tests and a dbt build in CI.

---

## Operational limits

- Every port is bound to `127.0.0.1`.
- `attack.events` has 3 partitions, replication factor 1 and 24-hour retention.
- The honeypot keeps the first 65,536 bytes of a request body and caps `X-Sim-Delay-Ms` at 5,000 ms.
  The simulator's HTTP client times out after 10 s.
- A run stops at 400 attempts.
- The consumer flushes at 5,000 messages or 30 s.
- `make triage` handles up to 60 sessions per call (`LIMIT=` changes it).
- The LLM sees at most 40 request paths and 5 request bodies of 200 characters per session. A call
  times out after 30 s and is retried once.
- The console holds 20 live sessions. Past that it frees a finished one, or, if none has finished,
  finishes the oldest idle session as `stalled` (publishing its `attack_run` without a finale) and
  retains its released state. A chat message is limited to 2,000 characters.
- The finale waits 45 s for the session to land, gives dbt 60 s and waits 120 s for the warehouse
  lock.
- The dashboard tries a locked warehouse 5 times, 0.5 s apart.

---

## Documentation

| Doc                                                                      | Contents                                                                           | Track |
| ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- | ----- |
| [`docs/01-architecture.md`](docs/01-architecture.md)                     | Components, data flow, decisions and rejected alternatives                         | All   |
| [`docs/02-data-model.md`](docs/02-data-model.md)                         | Event contracts, observed/truth boundary, dbt layers, tests                        | All   |
| [`docs/03-attack-simulation.md`](docs/03-attack-simulation.md)           | Villain behavior, signatures, ten data pathologies                                 | All   |
| [`docs/04-llm-triage.md`](docs/04-llm-triage.md)                         | Prompt contract, both evaluations, detection coverage                              | All   |
| [`docs/05-local-environment.md`](docs/05-local-environment.md)           | Docker, Kafka config, Dagster, Makefile, CI                                        | A     |
| [`docs/06-implementation-plan.md`](docs/06-implementation-plan.md)       | Phases and checkpoints across all three tracks                                     | All   |
| [`docs/07-attack-chain.md`](docs/07-attack-chain.md)                     | Stage machine, technique catalog, gating, probability model                        | A     |
| [`docs/08-interactive-experience.md`](docs/08-interactive-experience.md) | Console, bat bot, finale, dashboard                                                | B     |
| [`docs/ENGINEERING_LOG.md`](docs/ENGINEERING_LOG.md)                     | Bugs, diagnoses, and tuning decisions: what broke, how it was caught, what changed | All   |
| [`docs/exercises.md`](docs/exercises.md)                                 | One-off demonstrations against the live stack, with real output                    | A     |

**Tracks.** A is the headless pipeline and the shippable milestone. B adds the interactive console,
bat bot, finale, and dashboard, and is built through Phase 10. C is an optional cloud deployment: the
same code on a local kind cluster, then on an ephemeral GKE cluster funded by the GCP Free Trial. C is
**planned, not built**; `k8s-data-platform/` currently holds only its design handoff. Each track ends
somewhere complete.

Infrastructure work (Terraform, Kubernetes, Airflow on the KubernetesExecutor) is confined to
`k8s-data-platform/`, Track C's deployment layer. The pipeline itself doesn't need it and never
depends on it.

**The engineering log is worth a specific mention.** A rule-based classifier confused two villains on
the same feature twice, in two unrelated places, months apart: a dbt test and, independently, a
baseline model: before either was traced to the same underlying ambiguity. A verification run for
this very phase silently shifted a reported number by 2.4 points before the mismatch against an
already-published figure caught it. A JSON-body-validity check flagged 43 of 59 requests as invalid
in a corpus with zero malformed bodies, because it was answering the wrong question, not the wrong
answer. `docs/ENGINEERING_LOG.md` has the rest, organized by what broke and how it was actually
caught: most of them by a number that didn't add up, not by a test.

---

## Roster note

Twelve villains, verified present in the source dataset. Clayface and Mad Hatter are absent from it
under any name or alias. Man-Bat is present but excluded: his wings are not conducive to a
keyboard.

---

## Attribution

Villain metadata from [akabab/superhero-api](https://github.com/akabab/superhero-api) (MIT), a
static dataset of 563 characters. The twelve used here are vendored as
`transform/seeds/villains.csv`, so the pipeline has no runtime dependency on a third-party service.

Technique catalog mapped to [MITRE ATT&CK](https://attack.mitre.org/). ATT&CK is a registered
trademark of The MITRE Corporation.

Batman and related characters are trademarks of DC Comics. This is a non-commercial technical
demonstration.
