# Engineering log: Batcave IDS

Opened: 2026-12-14
SPEC version: 1.0
Lock: tier T2; situation existing; style unset
Standard: engineering-log-standard 2

This file replaces `docs/09-engineering-log.md` and `docs/Master_Engineering_Log.md`. Their text is
kept in the two history sections below (private details were removed on 2026-12-15), so an older reference to "docs/09" or to the
Master log means this file. Entries in the log standard's format start at L-001, after the history.

## History: phases and decisions (from Master_Engineering_Log.md)

Sep 27, 2026

### About this log

This log merges four source logs into one record of batcave-ids, from the first idea (before 2026-09-11) to the bat bot becoming the payload for every cleared run (2026-10-08). It is ordered by date where dates are known and by build phase where they are not.

| Tag | Source | Covers | Authoritative for |
| --- | --- | --- | --- |
| \[A\] | Planning Chat A | Concept, design, Phases 0–7 as reported, Groq→Gemini swap, Track B handoff, first GCP revision | Design rationale and decisions |
| \[CC1\] | Claude Code session, 09-17 → 09-21 | Phase 6, Phase 7, Groq→Gemini swap, close-out | Phase 6–7 commit hashes, exact output, test counts |
| \[C1\] | Track B review chat, ends 09-26 | Phases 8–10, gemini-3.1 swap, CI fixes, GCP checklist | Phase 8 detail and plan-review decisions |
| \[CC2\] | Claude Code session, 09-22 → 09-26, resumed 10-08 | Phase 9 close, Phase 10, latency fix, Track C re-plan, bat bot as payload | Phase 9–10 commit hashes, exact output, test counts |

- Where a chat and a Claude Code session describe the same event, the Claude Code log wins on numbers, hashes and command output.
- Git history was rewritten after the CC1 session. All hashes here are current hashes, mapped by commit subject.
- The early part of CC2 (Phase 9 build) came from a compacted summary, so its detail is secondhand. \[C1\] covers the same work first-hand.
- Places where sources disagree are listed in [Reconciliation notes](#reconciliation-notes) rather than silently resolved.

### Timeline at a glance

Track A (headless pipeline) closed at 102 commits by 09-21; Track B (interactive console) closed with Phase 10 on 09-23; Track C (cloud) is planned but not started.

| When | Track / phase | Outcome | Key commit |
| --- | --- | --- | --- |
| Before \~09-11 | Concept and design | Villain roster, kill chain, observed/truth boundary, local-only stack | — |
| \~09-11 | Handoff doc set | README, CLAUDE.md, docs/01–06 first written | — |
| \~09-11 → 09-17 | Track A, Phases 0–5 | Honeypot, streaming, landing, dbt layer; 137 tests by Phase 4 | — |
| 09-17 | Track A, Phase 6 | Threat scoring, rule baseline, LLM triage on Groq (qwen) | `7a3031b` |
| 09-17 → 09-21 | Track A, Phase 7 | Dagster, presentation, CI green via `ci-verify` branch | `1de4ef9` |
| 09-21 | Maintenance | Groq → `gemini-3.5-flash-lite`; eval re-run | `b0ce0e4` |
| \~09-21 → 09-22 | Track B, Phase 8 | Terminal console; `session_source` field; → `gemini-3.1-flash-lite` | `53be19a` area\* |
| 09-22 → 09-23 | Track B, Phase 9 | Bat bot; four dormant chat-feature bugs fixed | `48e7b04` |
| 09-23 | Track B, Phase 10 | Counterstrike finale, Batanalytics dashboard, orphan-row finding | `5fc91b1` |
| 09-25 | Track C planning | Re-plan to GCP + kind; handoff rewritten | `b439944` |
| 10-08 | Track B change | Bat bot becomes the payload for any cleared run; concurrent-finale collision found and fixed | uncommitted |

\*The Phase 8 + model-swap commit and the ST06 lint fix are not hashed in the sources; `53be19a` is the ST06-era commit named in the CI investigation.

### Part 1 — Concept, positioning and design (before \~09-11)

The project became a fully local data-engineering pipeline whose LLM infers the attacker from behavior alone and is scored against ground truth. \[A\]

#### Concept

- **Idea (the user):** pick a Batman villain, run a simulated attack against a honeypot, and have an LLM decide whether Batman intervenes.
- **Architecture correction:** the honeypot absorbs the attack and emits telemetry; the warehouse is an analytics sink, not a router.
- **Core evaluation idea:** never tell the LLM which villain attacked. Villain stats shape behavior; the model's guess is scored against ground truth. This became the evaluation harness.
- **Villain data:** akabab/superhero-api (static CDN JSON, MIT). superhero-api.com rejected as slow and unreliable.

#### Positioning

- **Real gap:** there was no data engineering portfolio project.
- **Consequences:** add dbt (staging → intermediate → marts), dbt tests as the quality layer, an orchestrator, and deliberate mess in the generator. The LLM is a downstream consumer, not the headline.

#### Stack decisions

| Decision | Rationale |
| --- | --- |
| Build locally first; no AWS account yet | Trial clocks start at signup |
| Snowflake dropped; DuckDB | Must keep running after any trial expires; Databricks covers the warehouse story elsewhere |
| Redpanda (Kafka API) instead of Firehose | Real sub-second streaming, at-least-once semantics, no account |
| Dagster instead of Airflow | Native dbt asset lineage; Airflow moves to the Kubernetes repo |
| Terraform + Kubernetes in a separate project (`k8s-data-platform`) | Keeps batcave-ids pure data engineering |

Cost research at the time: EKS control plane about $73/month, Kinesis about $11/month per shard, MWAA several hundred a month. A correction noted that GKE's $74.40/month credit covers only the management fee, not nodes. The missing-AWS gap was flagged, not resolved.

#### Design refinement

- **Roster:** 12 villains, checked against the live 563-character dataset. Clayface and Mad Hatter are absent; Man-Bat excluded (“wings aren't conducive for a keyboard”). All six stats used, since four stats left Riddler and Two-Face only 12.0 apart. Seed: `transform/seeds/villains.csv`.
- **Behavior model:** Layer 1 derives traffic shape from stats; Layer 2 adds one lore signature per villain (Riddler's riddle parameters, Two-Face's duplicates, Penguin's IP rotation, Poison Ivy's growing bodies). Five archetypes; tiered scoring exact / top-3 / archetype.
- **Kill chain:** Reconnaissance (narrated by Lex Luthor), Network Intrusion, Initial Exploit, Lateral Movement, Action, mapped to real MITRE ATT&CK IDs. Payload is a bat bot; the finale targets the villain's machine inside a persistent SIMULATION frame, never a real fullscreen takeover. A consent notice discloses that chat text is stored.
- **Technique catalog:** `transform/seeds/techniques.csv`, 23 techniques, weights summing to 1.0, observability 7 high / 7 partial / 9 low.
- **Observed/truth boundary:** features split into `int_session_features_observed` (`triage_input`) and `int_session_features_truth` (`ground_truth`). `assert_no_ground_truth_leakage` is a lineage test over the dbt manifest, since a column-name check is defeated by a rename. Recall is reported by observability tier, turning a weak number into a coverage-gap analysis.
- **Phasing:** local minimal UI → enhanced UI → optional cloud, which became Tracks A / B / C. `docs/07` (headless engine) split from `docs/08` (UI) so UI isn't built during Track A.
- **Claude Code setup:** `opusplan`; `/model opus` for the separability loop and the boundary split. Fable 5.1 skipped because its safeguards redirect cybersecurity-heavy content.

### Part 2 — Track A, Phases 0–5 (\~09-11 → 09-17)

Phases 0–5 built the headless pipeline end to end, finishing with a dbt layer that matched the Python harness exactly (`max_delta = 0`). Source: \[A\], as reported by Claude Code.

#### Phase 0 — Scaffolding

- Seven spec conflicts (A–G) resolved. The important one: the JiveRepo root `.gitignore` had an unanchored `data/` rule that silently ignored `Batcave_IDS/data/`. Fixed with a local override, verified with `git check-ignore -v`; the shared root file was left alone.
- Sample data uses a `sample-*` filename at a real `dt=`/`hour=` path (a `sample/` directory would break Hive partition inference). A placeholder is committed so the `.gitignore` negation is proven continuously.
- Running `dev-reset` showed it would delete the committed sample; fixed.
- CI path-scoped to `Batcave_IDS/**`. `pre-commit` added. Rule set by the user: no push until the local version works.

#### Phase 1 — Honeypot and event contract

- FastAPI + Uvicorn, sharing Pydantic with envelope validation; API docs disabled; Kafka producer created once at startup.
- Gap-based sessions (continue while the gap is under 120 s). Invented headers `X-Client-Ts`, `X-Sim-Delay-Ms`, and `X-Forwarded-For` (trusted only when `HONEYPOT_TRUST_FORWARDED_FOR` is on).
- `attempt_id` added as nullable from day one. Result: zero field-level corrections against `docs/02`; 23 tests.

#### Phase 2 — Technique catalog and stage machine

- All 23 ATT&CK IDs verified live. MITRE renamed TA0005 “Defense Evasion” to “Stealth” and added TA0112 “Defense Impairment”.
- Computed gates showed Killer Croc cannot pass stage 3 and Ra's al Ghul fails `privesc_exploit`'s power gate; the narrative changed, not the thresholds.
- New `produces_traffic` column: 8 low-tier techniques leave no HTTP evidence at all; `valid_accounts` leaves evidence that blends in.
- A missing healthcheck had hidden a crash-looping honeypot; the first healthcheck then polluted `attack.events`. Both fixed.

#### Phase 3 — Villain behavior, separability, pathologies

- Session continuity moved to a honeypot-minted cookie plus gap logic, since IP and UA rotation split sessions.
- Separability harness written as SQL over DuckDB (liftable into dbt), with N-run averaging and effect size as the headline.
- Calibration: observed success 0.234 vs computed 0.418, because `detected` consumed about 48% of attempts. Fixed; gap 0.006, intelligence ↔ detection r = −0.957.
- **Joker 405:** non-standard HTTP methods were rejected without an event; a silent-drop audit was added. (Part of this defect survived; see Phase 8.)
- Request budgets fixed so volume spans 5–46 attempts. Two-knob timing: request budgets plus a `time_scale` idle-gap compression factor.
- Pathologies corrupt the observed stream only. `attack_run` became a fifth event kind, linked by `X-Run-Id`. `runs = 12`; all ten pathologies present across 144 sessions and 2,592 request events.

#### Phase 4 — Consumer and landing

- Explicit pyarrow schemas (an all-null batch otherwise infers type `null`). Temp-file-then-rename writes; quarantine envelope; unknown drift fields landed as strings.
- Restart exercise: a 92-row batch with no committed offsets replayed to 184 rows, proving at-least-once.
- A stale LocalStack note the chat asked to remove never existed (confirmed by grep and `git log -S`). 137 tests.

#### Phase 5 — dbt transformation layer

- Typed empty `stg_botchat_turns` and `stg_counterstrike_events` built now so the triage input contract holds across tracks. This dormant chain later carried four bugs (Phase 9).
- The harness SQL was split at the observed/truth boundary; lifting it unchanged would have leaked attempt-derived features.
- Bugs found: `is_valid_json` rejected 43 of 59 valid bodies; traversal and injection matchers overlapped on `/etc/passwd`; calibration needed a 3-sigma binomial band (gap 0.0038).
- 4 of 23 techniques were never reached, because selection always took the first row. Fix committed to Phase 6.
- Results: harness ↔ dbt `max_delta = 0` across 17 features × 144 sessions; reconciliation exact; the leakage test was shown to fail when broken on purpose. `requests_per_min` sat at its 600 cap for 132 of 144 sessions.

### Part 3 — Phase 6: scoring, triage and evaluation (09-17)

Phase 6 delivered threat scoring, a rule-based baseline and LLM triage; the baseline beat the LLM on attribution, and the most useful LLM behavior was calibrated uncertainty. Sources: \[CC1\] §3.1–3.6, \[A\] #22.

#### Secrets first

- A live Groq key sat in plaintext in untracked, unignored `Batcave_IDS/api.txt`.
- `api.txt`, `*.key`, `*.pem`, `credentials*`, `secrets*`, `*token*` added to `.gitignore` (`79b9a0e`). History checked with `git log --all --full-history` and `git log -S`: never committed. Key moved to `.env`; rotation agreed.

#### Part A — debts paid

- Technique selection randomized with `rng.shuffle` at stage entry; a many-seed coverage test fails without it (`537bc73`). 23 of 23 techniques now attempted.
- Corpus regenerated at `time_scale = 0.2` (0.1 is exactly the noise floor). Cap saturation fell from 132/144 to 71/156 sessions.
- Three `separability.py` bugs (`ecfef68`): an undeserializable-message crash (fixed in a sibling harness in Phase 3, never propagated); `time_scale` never passed through, so every corpus recorded 1.0; and a self-introduced **264-session contamination** from 120 real plus 144 unrelated sessions. Caught by an implausible count, not a test.
- Two-Face dbt test scoped to traffic-producing sessions, plus `assert_twoface_test_is_not_vacuous` (28/33 qualify) (`4d51ebc`).
- New ablation shows 0/66 load-bearing pairs for both `error_ratio` and `wasted_request_ratio`, but it's confounded (selection and clock changed together). Both features weighted at face value (`0cdc7ae`).

#### Parts B–D — score, prompt, baseline, marts

- `mart_threat_scores` with eight weighted components (`f33f6a7`). Range 14.78–70.57; only 7 of 12 villains ever cross the threshold of 60 (Catwoman mean 33.2).
- sqlfluff's ST06 autofix moved columns away from their comments; handled with scoped `noqa`, never the autofix.
- Prompt v1 never exposes `observability` (`57022bb`). `request_body` added to `fct_attack_events` (`a501806`). Groq client with retry, fence stripping, one repair retry, and `parse_failed` instead of raising (`5fc9841`).
- Baseline: nearest-centroid in z-scored feature space plus hard discriminators (`d2091a8`). The Two-Face discriminator fired on 143 of 381 sessions (about 28 real), because Croc's retries look the same; dropped. Exact accuracy on the full corpus rose from 29.4% to 42.8%.
- 11 of the baseline's 15 archetype matches are automatic, since its archetype is looked up from its own villain guess.
- Evaluation marts `fct_intervention_orders`, `fct_triage_evaluations`, `fct_technique_evaluations`, `mart_detection_coverage` (`955104a`). Stratified sampling (`make triage-eval-sample`, 3 per villain) kept separate from the production threshold (`4c288a0`).

#### The Groq model saga

| Attempt | Model | Outcome |
| --- | --- | --- |
| 1 | `llama-3.3-70b-versatile` | 404; no longer served |
| 2 | `openai/gpt-oss-20b` | JSON-validate failures; reasoning tokens exhausted the 200k/day cap; 0/36 valid parses |
| 3 | `qwen/qwen3.8-27b` | Completed; hit the 1,000 output-tokens/minute cap repeatedly |

- qwen on 36 sessions: exact 16.7%, top-3 36.1%, parse failures 27.8% (4 rate-limit, 6 genuine). Full comparison in [Reference](#reference).
- **Strongest finding:** qwen was right on Killer Croc in both sessions that got a real response, and answered `unknown` at 0.45 confidence on Ra's al Ghul, naming the missing signatures. The baseline was 0/3 on both.
- Write-up committed unedited with the user's framing (`0f9f031`, `d0ce845`, `7a3031b`). One commit swept in more than its message described; left as is.

### Part 4 — Phase 7: orchestration, presentation and CI (09-17 → 09-21)

Phase 7 wired Dagster end to end with zero credentials, rewrote the README around decisions and limitations, and proved CI green through one authorized push. Sources: \[CC1\] §3.7–3.10, \[A\] #23–#24.

#### Starting state

- `orchestration/` was empty; four Makefile targets (`reconcile`, `coverage`, `docs`, dbt half of `test`) were stubs, including one the README Quickstart advertised. Un-stubbed and verified (`2144294`).
- CLAUDE.md's CURRENT POSITION still said Phase 5 and claimed “19 reachable” techniques.

#### Decisions

| Question | Decision |
| --- | --- |
| Where findings live | New `docs/09-engineering-log.md`, by finding; README points to it |
| Charts | Coverage chart as hand-written SVG; the user captures Dagster and Redpanda screenshots |
| CI | Push a temporary `ci-verify` branch, fix until green, delete it (the user overruled “verify locally”) |
| Asset names | Keep dbt model names; explain in docs/01 |

#### Dagster layer (`4d63f9f`)

- dbt graph split as `dbt_upstream` → Python triage asset (`AssetKey(["triage","raw_triage_predictions"])`) → `dbt_evaluation`; selections verified disjoint and complete (4 + 31 = 35 nodes).
- DuckDB single-writer lock handled three ways: in-process executor, a pool of 1, and a run coordinator allowing 1 run.
- Fixes along the way: removed `from __future__ import annotations` (broke context typing); moved run limits to `concurrency.runs`; used `dagster job execute -j batcave_pipeline` because Windows globbed `--select '*'`; added `dagster-webserver` 1.13.22 as a pinned runtime dependency; gitignored `DAGSTER_HOME` state except `dagster.yaml`.
- Zero-credential run succeeded with `.env` moved aside (73 upstream nodes → baseline-only triage → 4 downstream models).
- **Contamination #1:** that run added 4 sessions to the pinned 36-session eval set; the coverage chart showed 87.3% instead of 89.7%. Caught because the number disagreed with the docs. Sessions removed, marts rebuilt.

#### Presentation (`4b0fa0a`)

- Decision log and honest limitations placed before results; `generate_coverage_chart.py` + SVG; `docs/09` started with 11 findings; a second exercise in `docs/exercises.md`.
- The user's draft said two techniques were structurally unmeasurable; only `deploy_batbot` could be substantiated, and the user confirmed one.

#### CI — the one authorized push

- The workflow never ran `dbt test`; a `dbt build` against the committed sample was added and proven in a clean `git worktree`: 231 pytest, dbt 77/77, leakage test 11/11 (`05ded2b`).
- Run 1 failed at setup: `astral-sh/setup-uv@v10` isn't a real tag; pinned `v10.1.0` (`f55b48f`).
- A force-push triggered nothing, because the `paths:` filter ignores workflow-only changes; added `workflow_dispatch` (`f4e5306`).
- Run `35288537225`: all three jobs green. `ci-verify` deleted remotely and locally.

#### Screenshot prep (`1de4ef9`)

- The burst procedure was wrong: `TIME_SCALE=1` never outruns the 30 s flush. `TIME_SCALE=0.02` shows lag 0 → 322 → 0.
- docs/01's “evaluation” lineage band doesn't exist; real groups are `raw`, `staging`, `intermediate`, `marts` (18, including eval), `triage`, plus seed singletons.
- Track A closed at 102 commits.

#### Git housekeeping (09-17)

- `end-of-file-fixer` failed commits, once with a stash conflict; re-staged, and `--no-verify` used for whitespace-only commits.
- The steady VS Code “Git” output is background polling, not an error. `.github/workflows/` lives at the monorepo root.

### Part 5 — Groq → Gemini swap and close-out (09-21)

Groq was removed entirely for `gemini-3.5-flash-lite`; schema-constrained output cut parse failures from 27.8% to 0%, but the model stopped saying `unknown` (0 of 36). Recorded as a trade, not a win. Sources: \[CC1\] §3.11–3.12, \[A\] #25–#26. Committed by the user as `b0ce0e4`.

#### Why and how

- **Trigger (the user):** Groq fails behind a VPN, and its free-tier limits caused the earlier infra parse failures.
- **Decisions (the user):** remove Groq; re-run the same 36 sessions; keep qwen as labeled history; show numbers before any doc changes.
- Doc summaries described `client.interactions.create()`; the installed `google-genai` 2.24.0 has no such attribute. Real call is `client.models.generate_content(...)`. Caught by inspecting the package before writing code.
- `http_options.timeout` is milliseconds. Retries catch both `APIError` and raw `httpx` errors, since a VPN drop has no HTTP response.
- `TriageOutput` Pydantic schema passed as `response_schema`. Villain slug and `attack_id` left unconstrained so hallucination stays measurable.
- `gemini-2.5-flash-lite` returned 404 (“no longer available to new users”). `thinking_budget=0` returned an opaque 400 on 3.5, isolated by testing each parameter alone; omitting `thinking_config` already gives zero thinking tokens.

#### Findings

- Mean confidence 0.84 even on wrong answers; about 3,733 input / 423 output tokens and 1.8 s per call.
- The Croc / Ra's al Ghul result did not repeat: both 0/3, every Croc session called Bane.
- One Two-Face → Killer Croc miss, reasoned from auth failures rather than duplicate paths; recorded as related, not a third confirmation.
- Villain slugs missing their numeric prefix appeared under both models: a validation-layer property.
- `CLAUDE.md` turned out to be gitignored (with history from before that); edits stay local.

#### Close-out and contamination #2

- `make coverage`, `make eval` and `dagster definitions validate` run via the literal targets; no `GROQ` references left in compose or CI.
- A zero-credential `make triage` added the same 4 sessions to the eval set (72 → 76 rows). Restored; numbers back to 66.0 / 5.6 / 89.7.
- **Root cause:** both selectors are correct; `raw_triage_predictions` has no run or snapshot ID, so any selector extends whatever the table holds. Logged in docs/09 with a pointer at `_select_sessions()`. This later became Phase 12.

#### Track B handoff

- Start Track B in a new chat and Claude Code session; stay on `opusplan`, `/model sonnet` for straightforward assembly. Artifacts: `batcave-ids-track-a-handoff.md` and a kickoff prompt.

### Part 6 — Track B, Phase 8: terminal console and the gemini-3.1 swap (\~09-21 → 09-22)

Phase 8 added a human-driven console over the same stage machine, with events indistinguishable from headless runs and zero dbt model changes; the default model then moved to `gemini-3.1-flash-lite` for cost. Source: \[C1\] §1–3.

#### Conflicts resolved before planning

| Conflict | Decision |
| --- | --- |
| docs/08 wanted stage-0 recon rows; no stage-0 techniques exist | Luthor's bullets are narrative only, citing ATT&CK IDs in prose |
| `parameters` is `{}` everywhere and read by nothing | Console records player choices there; no effect on probability |
| 120 s session gap breaks under human reading time | Gap raised to 900 s for the console stack via `SESSION_GAP_SECONDS` |
| Free retry/pivot vs `failure_tolerance` stalls | Player chooses within the envelope; UI shows remaining tolerance |

- `detected` neither advances nor counts as failure, so repeated detection loops toward `MAX_ATTEMPTS` (400). Phase 8 only shows a detected tally and attempt counter; whether `detected` should count against tolerance is deferred.
- A browser can't reach Kafka or own the honeypot cookie, so a console backend is mandatory; docs say so.

#### `session_source` field

- New `AttackRunEvent.session_source` (`headless` | `console`), record-only, on the ground-truth side like `timing_compression_factor`. Separability consumers can exclude console runs while `int_session_features_observed` keeps them.
- Old sample rows read as `NULL` via `union_by_name=true`; staging coalesces to `headless`. No sample regeneration needed.

#### Architecture

- `services/simulator/machine.py`: a resumable `StageMachine`; the headless runner becomes an autopilot driver over it. One implementation, two drivers.
- The RNG draw order had to survive the extraction; a characterization test was green before refactoring. A 12-villain × 5-seed before/after diff found zero mismatches after fixing one misplaced draw.
- `services/console/` FastAPI backend on port 8090 (host, `make console`); `console/` static SPA on 8091 (`make console-web`). A persistent SIMULATION frame; no `requestFullscreen` anywhere, enforced by grep.
- Verified live: a 168.8 s idle survived; a 21-field diff between console and headless event shapes was empty (re-run on Ra's al Ghul).

#### Joker's absurd HTTP methods (pre-existing Track A bug)

- Joker draws from `BREW`, `PROPFIND`, `WHACK`, `MEOW`, `SMITE`. Uvicorn's parser rejects all but `PROPFIND` at the wire, before honeypot code runs.
- Impact: 82 of 416 expected request rows missing across 296 attempts (about 20%), present since Phase 3. Confirmed with a raw-socket test.
- Not fixed inline, and not filed as a known limitation. Scheduled as its own maintenance phase: verify replacements at the socket level, regenerate, keep before/after numbers.

#### Model swap to gemini-3.1-flash-lite

- Motivation: cost. Pinned to the original 36 session IDs. 3.1 accepts `thinking_budget=0`.
- A real trade: exact 13.9% → 27.8% and archetype 30.6% → 44.4%, but technique precision 71.4% → 60.9%, high-tier recall 66.0% → 55.7%, and malformed slugs 2 → 6. Ra's al Ghul 1/3 (first hit under any model); Croc still 0/3.
- A 3-session corpus change shifted the baseline's centroid reference; `classify_techniques` was byte-identical, so the comparison was not contaminated.
- **Contamination #3:** the missing snapshot ID bit again mid-verification, caught by row counts.
- docs/04 gained “Why gemini-3.1-flash-lite is the default”; docs/06 gained a Maintenance section with Phase 12 (snapshot identity). Committed with Phase 8 as one commit; the pre-commit hook fixed two missing trailing newlines first.

#### CI fix #1 — ST06 column order

- `sqlfluff` ST06 failed on `stg_attack_runs.sql`: the `session_source` coalesce sat among passthrough columns. Four-line reorder; dbt 79/79; distribution unchanged (console 2, headless 409). This reorder later caused the Phase 10 binder error.

### Part 7 — Track B, Phase 9: bat bot (09-22 → 09-23)

Phase 9 shipped the consented 3–5 turn bat bot, and its first real data exposed four dormant formula bugs in Phase 5 dbt code. Committed as `48e7b04` (2026-09-23 00:53). Sources: \[C1\] §4, \[CC2\] §1–2.

#### Decisions (three plan rounds)

| Topic | Decision |
| --- | --- |
| Event grain | Two `chat_turn` rows per round (`speaker` bot / user) sharing `turn_number`; nulls mean “not applicable” |
| Architecture | Console backend publishes `chat_turn`; honeypot untouched |
| Trigger | `deploy_batbot` is an ordinary stage-4 option with no hint; checkpoints drive it deliberately |
| Signals | One deterministic, versioned keyword module: `engaged = (not refused) and bool(flags)` |
| Turn count | Rapport → 1–3 probes → reveal; engagement-driven; floor 3, hard cap 5 enforced in code |
| Zero credentials | Only `bot_text` is scripted; signals still come from real input |
| Sample | Every field copied raw except `user_text`, nulled in the copy query |
| Test | `assert_no_user_text_in_sample.sql` upgraded in place to read the committed Parquet |

#### Build

- `services/console/batbot.py`, `prompts/v1/batbot_system.md`, 15 deterministic tests (cap on “always engaged”, floor on “always refused”, `engaged` truth table).
- `/batbot/start` and `/batbot/reply` endpoints; a `deploy_batbot` success now sets `batbot_pending` instead of ending the run. Non-dismissible consent panel and chat screen.
- `user_text` is selected in exactly one model, `stg_botchat_turns.sql`. It persists in the local, gitignored warehouse but never reaches a mart or the committed sample. docs/02 now states that scope precisely.

#### Bugs found on real data

| # | Bug | Fix / evidence |
| --- | --- | --- |
| 1 | Stale consumer image landed `chat_turn` as drift strings | `docker compose build consumer` |
| 2 | `chat_turns_completed` counted rows | `count(distinct turn_number)`: 7 → 4 |
| 3 | `probe_engagement_ratio`: NULL fell into the CASE `ELSE`, counting bot rows | Filter to user rows: 1.0 → 0.667 |
| 4 | `probe_engagement_ratio` ignored the `engaged` rule | SQL mirrors the Python predicate, with a cross-reference comment |
| 5 | `intent_flags_triggered` counted rows, right by coincidence | `sum(json_array_length(...))` |
| 6 | `choose_sessions()` ignored chat coverage | New highest-priority sort key |
| 7 | `stg_botchat_turns` had no dedup | Existing `row_number()` pattern plus tiebreak `(user_text is null) asc`; 21 → 14 rows |

- The dedup is a missing instance of the Phase 4/5 pattern, not a new one. `chat_turn` needs the third tiebreak because it's the first kind with an excluded column, so its sample copy isn't byte-identical.
- Adding `engaged` as a landed column was rejected as scope creep; the duplication is accepted and noted in docs/09.

#### `bot_text` echo risk

- `user_text` redaction is airtight, but `bot_text` can repeat what the player typed into the public sample.
- Mitigated three ways: a consent-notice sentence explaining why, a docs/02 scope note, and a hand-check of `bot_text` on every sample regeneration. A scrubber was ruled out.

#### Result

- 260 pytest, dbt 79/79 re-confirmed after the dedup fix; checks re-run: `user_text` on one model only; 0 non-null values in 7 sample rows. Verified on both the Gemini and zero-credential paths.
- Commit first failed `ruff-check` on import order in `test_consumer_schemas.py`; fixed and re-committed.

### Part 8 — Track B, Phase 10: counterstrike finale and Batanalytics dashboard (09-23)

Phase 10 closed Track B: a finale that accuses whoever the triage model names (verified with a real wrong accusation) and a seven-panel Streamlit dashboard. Committed as `5fc91b1` (2026-09-23 19:20). Sources: \[C1\] §5, \[CC2\] §3–12.

#### Top finding: orphaned triage predictions (contamination #4)

- `raw_triage_predictions` held 72 orders / 36 sessions; 16 orders (8 sessions) were orphans absent from `fct_attack_runs`, silently dropped by an inner join.
- **Published numbers were correct as measured:** predictions were written 09-22 13:40–13:41; the orphaning commit landed about 9 hours later. They are no longer reproducible: `make eval` now reports n=28.
- **Root cause (confirmed with `git log --diff-filter=D`):** `48e7b04` deleted the `dt=2026-09-16` sample files during regeneration, and the sample was the only surviving copy of those sessions. Phase 9's new sort key makes recurrence more likely.
- Landed now: a docs/09 entry, a docs/04 reproducibility note, and Phase 12 bumped to “due, not backlog”. Underlying fix still in Phase 12.

| Source | n | exact | top-3 | archetype |
| --- | --- | --- | --- | --- |
| baseline, published | 36 | 36.1% | 77.8% | 44.4% |
| baseline, today | 28 | 32.1% | 78.6% | 42.9% |
| llm 3.1, published | 36 | 27.8% | 50.0% | 44.4% |
| llm 3.1, today | 28 | 32.1% | 50.0% | 50.0% |

#### Decisions

| Topic | Decision |
| --- | --- |
| Finale data path | Async pre-warm with an in-fiction “analyzing” beat; bounded stages and a real failed state. In-process feature computation rejected as two sources of truth |
| Console predictions | Stored normally; `session_source = 'headless'` filter at the eval boundary, with printed total / excluded / dropped counts |
| Threshold | Console sessions (max score 50.16, threshold 60) get a single-session triage path; `triage_console_session` refuses headless sessions |
| Event grain | One counterstrike event per readout line; attribution on the SUSPECT line only (the user overrode the agent) |
| Remediation | `mitigations.csv` seed, 23 techniques only |
| Ground-truth panels | `retry_ratio` / `pivot_ratio` labeled “(ground truth)” in the UI itself |

#### Build

- `console_triage.py`, `counterstrike.py` (11-line script, 4-line degraded script; `T1561.002` wiper, `T1529` shutdown), and `finale.py` states pending → ingesting → transforming → scoring → attributing → ready | failed.
- Fixes during build: tests spawned real pipelines (new `finale_runner` seam); `read_parquet` raises on an empty glob (`glob()` first); status endpoint treated dicts as objects; `stg_counterstrike_events` dedup (no third tiebreak needed).
- Mitigation seed from each ATT&CK page; four techniques genuinely have none (T1056, T1113, T1123, T1125). `mart_remediation` tagged `ground_truth`. dbt 82/82.
- Dashboard: Streamlit 1.64.0, 7 panels, palette validated; `AppTest` ran clean; pytest 281.
- `counterstrike` was missing from `sample_partition.py`'s `EVENT_KINDS`; added with a sort key. Regenerated sample: 377 rows including 11 counterstrike; dedup 44 → 33.

#### DuckDB concurrency — an assumption disproved

- The docs said a read-only dashboard connection “briefly blocks” behind a writer. A cross-process test on Windows showed an immediate `IOException` instead.
- Decision (the user): bounded retry on that exception only (5 attempts, 0.5 s backoff), then “warehouse busy”. A lock file was rejected as disproportionate. Docs 01, 05 and 08 corrected.
- Verified both orderings: reads recovered in 1.27 s and 1.25 s; a 10 s writer produced a clean failure at 2.59 s.

#### Non-deterministic CI binder error

- `Binder Error: Column "session_source" ... cannot be referenced before it is defined` in CI, not reproducible locally.
- Identical SQL passed in a later run with identical versions (`dbt=1.12.4`, `duckdb=1.11.0`), so version drift is ruled out. The ST06 reorder had created the fragile forward-alias pattern.
- Structural fix: `session_source` computed in a `typed` CTE, passed through by the outer SELECT. dbt 82/82; distribution unchanged (console 13, headless 397); sqlfluff clean. Exact binder mechanism not pinned down.

#### Verification (re-run at the user's request, with fresh evidence)

- Real wrong accusation: Poison Ivy played, Ra's al Ghul accused at 0.9.
- Bare `make triage` selected exactly the 17 sessions above threshold, 0 console.
- Counterstrike field placement: four violation queries over 44 rows, all 0.
- Eval boundary printed `76 / 4 / 16`, matched by hand; excluded and orphaned sets disjoint.
- All 7 panels showed real content; charts checked by asserting on their exact queries, since `AppTest` can't read Altair data.
- Three failure paths forced live (no landing, broken dbt, missing key falls back to baseline); all degrade cleanly.

#### Latency and tooling

- Finale latency cut from about 40–50 s to 10.1 s. Measured first: the 30 s consumer flush dominated. `make console` now sets `CONSUMER_FLUSH_INTERVAL_S=3`; `finale.py` runs `dbt run` on a 17-model slice; polls cut to 1 s.
- `make dashboard` target added (port 8501).
- The user's manual pass: ports 8090 and 8501 were held by earlier verification instances (identified with `Get-CimInstance`), and the SPA is on 8091. A stage-4 clear without the bat bot is expected; only `deploy_batbot` delivers it.
- The frontend was verified through the HTTP API, not in a browser; the commit message says so.
- Commit hit `ruff-format` (8 files), reviewed and re-staged. A `git add -A` during that fix swept in changes from another project in the monorepo (see open items).

### Part 9 — Track C re-plan: GCP and kind (09-25)

Track C is now a single GCP path funded by the $300 / 90-day trial, integrated first on kind, living as a subfolder of `Batcave_IDS`. Committed as `b439944` (2026-09-25 20:25). Sources: \[CC2\] §13, \[C1\] §6, \[A\] #27.

#### How the plan evolved

1. **Original:** AWS (Lambda → Firehose → S3 → Glue → Athena), then Kubernetes moved to a separate `k8s-data-platform` repo with free-control-plane options (DigitalOcean, Vultr, Linode). \[A\]
2. **First GCP revision:** zonal Standard GKE, Spot VMs only for Airflow task pods, Workload Identity for logs, Gateway API instead of retired ingress-nginx, DNS-based control-plane endpoint (IP allow-lists break on VPN changes), `make verify-destroyed`, and an AWS equivalents table. \[A\]
3. **Final re-plan (09-25):** the decisions below. \[CC2\]

#### Decisions

| Topic | Decision |
| --- | --- |
| Cloud | GCP only; kind locally; trial treated as a hard ceiling |
| Orchestrator | Airflow, KubernetesExecutor, thin DAG of `KubernetesPodOperator` tasks running the batcave-ids image; Dagster stays local |
| Data plane | Same stack; storage in Cloud Storage via the FUSE CSI driver and Workload Identity; no Pub/Sub or BigQuery |
| Scope | Lean core; Gateway API with domain/TLS and removing Cloud NAT are stretches; UI via port-forward |
| Code home | Subfolder of `Batcave_IDS` (same code, no version skew); one-way dependency |
| Phasing (agent, flagged) | C0–C6, integration on kind (C2) before any spend; system pool e2-standard-4, to be measured on kind |

#### Verified trial facts (free-program page, updated 2026-09-24)

- $300 over 90 days, then resources stop, then a 30-day grace period. No quota increases, GPUs, Marketplace or Windows VMs.
- The credit can't pay for Gemini API usage in AI Studio.
- No fixed vCPU cap is listed any more; the region's CPUS quota binds. (This supersedes the “8-vCPU” figure in \[A\].)
- Always Free covers one zonal or Autopilot GKE cluster's management fee, 5 GB-months Cloud Storage, 0.5 GB Artifact Registry, 2,500 Cloud Build minutes, and more.
- The GKE pricing page couldn't be fetched, so the $0.10/hr fee and $74.40/month credit remain unverified.
- Corpus: `data/raw` 8.1 MB, `warehouse.duckdb` 118 MB, well inside the free allowance.

#### Gotchas handed to the next agent

1. The consumer's `.tmp` + `os.replace` write isn't atomic over Cloud Storage FUSE on a flat-namespace bucket.
2. Never open DuckDB read-write over FUSE.
3. `raw_triage_predictions` can't be rebuilt; persist it on a PVC and copy it to the bucket; run warehouse tasks sequentially.
4. `uv sync --no-dev` pulls in Dagster and Streamlit, bloating every image.
5. Keep the 30 s flush in the cloud; Class A operations are the allowance a workload can exhaust.

#### Changes made

- `k8s-data-platform/HANDOFF.md` rewritten: read order, decisions, reuse table, gotchas, architecture, FinOps Terraform defaults (zonal, 30 GB `pd-standard`, `deletion_protection = false`, managed Prometheus off, us-central1), teardown discipline, AWS mapping, verify-later list.
- `CLAUDE.md` wrongly said `k8s-data-platform/` had moved to the JiveRepo root; it lives at `Batcave_IDS/k8s-data-platform/`. Corrected.
- `.gitignore` narrowed from the whole folder to `HANDOFF.md` only, so deployment files will be tracked.
- docs/06 Track C rewritten (50–70 hours; all-track total 120–165); docs/01, 05, README and root `ARCHITECTURE.md` reframed as an optional layer.
- &#91;C1\] also produced a 7-step prerequisites checklist: create the project and link billing, enable APIs, install gcloud + kubectl + `gke-gcloud-auth-plugin`, hand-create a versioned GCS state bucket, a scoped Terraform service account (prefer Workload Identity Federation), a budget alert before the first apply, and record the trial expiry date somewhere durable.

### Part 10 — The bat bot becomes the payload for any cleared run (10-08)

Clearing stage 4 by any technique now delivers the bat bot, instead of ending on a bare “Run complete: CLEARED.” Verified live. A separate concurrency bug in the finale surfaced during the live run and was fixed the same day. Uncommitted as of this entry. Source: \[CC2\] (resumed 10-08).

#### Why

- **The user's request:** the bat bot should be the payload for a successful attack. “Cleared” on its own is a weak reward for clearing the kill chain.
- Until now, only a `deploy_batbot` success at stage 4 delivered it (Phase 9 decision 3; Part 8's manual pass noted this as expected). That limited it to villains whose intelligence clears the technique's gate (`min_intelligence` 40), and only when the player happened to pick it.

#### Decisions

| Topic | Decision |
| --- | --- |
| Trigger | Any stage-4 success sets `batbot_pending`. Consent, conversation, reveal and finale unchanged. A stalled run gets no payload. |
| `deploy_batbot` technique | Kept unchanged, as an ordinary stage-4 technique (T1071). The user first chose to remove it, then reversed once its reach was measured. |
| Workflow | Plan stated before any code change, at the user's request. |

**Why removal was rejected:** it's one of the 23 catalog techniques. The corpus holds 426 attempts of it across 67 runs (76 successes, 19 rows in the committed sample), and `stg_attack_attempts`' `relationships` test to `stg_techniques` would fail on every one. Removing it would also mean regenerating the corpus, invalidating the published docs/04 numbers, and changing every “23” in the docs.

#### Build

- One branch in `services/console/app.py`'s `/attempt`: the `technique_id == "deploy_batbot"` check removed, so any stage-4 success sets `batbot_pending`.
- Comments in `app.py`, `state.py`, `batbot.py` and `console/app.js` no longer name `deploy_batbot` as the trigger. `docs/08` describes the bat bot as the payload for a cleared run and says why `deploy_batbot` stays. `docs/09` has entries for both this change and the concurrency finding below.
- Tests: the stage-4 helper clears stage 4 with any technique **except** `deploy_batbot`, so `test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing` proves the new route rather than the old one. The bat bot tests passed 10 out of 10 repeated runs against the unseeded RNG. pytest 281.

#### Live verification

1. **First run hit stale code.** A Ra's al Ghul session cleared stage 4 with `exfil_over_c2` and finished as “cleared” with no bat bot: the old behavior. Port 8090 was held by a console backend started during the 09-23 verification (PID 36440), still serving pre-change code. Restarting Docker doesn't touch it, since the console runs on the host. Stopped and restarted on current code.
2. **The payload worked; the finale failed.** Poison Ivy cleared stage 4 with `screen_capture`; the bat bot appeared and ran five turns to reveal. The finale then failed with `dbt run failed (exit 2):` and an empty reason, rendering the degraded “ATTRIBUTION INCONCLUSIVE” readout. A second run (`audio_capture`) failed identically.
3. **Clean run.** With finales serialized by the test script, Ra's al Ghul cleared stage 4 with `input_capture`; bat bot through reveal; finale ready in 11.0 s (ingesting 5.0 s). **The baseline accused Scarecrow at 0.9**: another real wrong accusation.

#### Concurrent finales collide (found during live verification)

- **Symptom:** `dbt run` exit 2 from the finale, while the identical command succeeded from a shell and from a `uv run python` process launched the same way as the console. Neither failing run appeared in `transform/logs/dbt.log`.
- **Diagnosis:** every finished session starts its own finale, stalled ones included. In both failing runs, a stalled session finished seconds earlier. Its finale reached **ready**; the cleared session's finale, started while the first was still in its dbt run, **failed**. With finales serialized, the cleared session's finale succeeded. Two `dbt` processes on the single-writer DuckDB file (and, likely, the same `dbt.log` on Windows) can't run at once.
- **Not caused by the payload change.** It's latent in Phase 10's design: finale pipelines aren't serialized across sessions. Phase 10's verification ran sessions minutes apart, so it never overlapped. A human who stalls and immediately plays again within about 10 s would hit it.
- **Second gap:** `finale.py` keeps only stderr in the failure reason, but dbt writes its errors to stdout, so the reason was empty and the real error was lost.
#### Fix (10-08, at the user's go-ahead)

- **Lock:** a process-wide `threading.Lock` in `finale.py` around the warehouse phases (dbt run, scoring, triage write). Finales are threads in one console process, so an in-process lock is enough. A queued finale shows TRANSFORMING... while it waits; the wait is bounded at 120 s, then it fails as “warehouse busy”.
- **Landing check off the warehouse:** it uses an in-memory DuckDB connection. It only reads raw Parquet, and opening the warehouse read-write every second was a second collision path.
- **Failure reason:** includes dbt's stdout, with ANSI color codes stripped.
- **Tests:** three new tests in `tests/test_console_finale.py`: maximum concurrency of 1 across two finales, a bounded wait, and stdout in the reason. With the lock swapped for a no-op, the concurrency test fails (`assert 2 == 1`), so it isn't vacuous. pytest 284.
- **Live, harsher than the original failure:** four sessions finished within 1.2 s (two stalled, two cleared through the bat bot), and all four finales hit the transform step together. All four reached **ready**, serialized at 13.1, 19.4, 25.5 and 32.0 s.
- **Not covered:** another *process* holding the warehouse when a finale's dbt run starts, such as the dashboard mid-query or a hand-run `make transform`. The window is short, and the failure would now carry dbt's real error.
- **Tooling note:** escape sequences in ad-hoc patch scripts were mangled by the shell layer. A regex escape was written as a raw ESC byte, and a test string's newline escape became a real line break. Both were caught and fixed, now by building those characters from byte values instead.

### Part 11 — Code-vs-docs audit and its first fixes (12-08 → 12-13)

A read-only audit (`docs/KICKOFF/SPEC.audit.md`) compared the code with the docs: 75 requirements, 27
discrepancies, 18 open questions. Five decisions are implemented, with full accounts in docs/09:

- The baseline uses a fixed, committed reference instead of centroids that included the scored session.
- Raw `headers` are out of staging, and the `attempt_id` guard finds models by tag.
- Negative `response_time_ms` is clamped to null, flagged, and still counted.
- `invalid_body_ratio` is removed; it was 1.0 for every session.
- Compose ports are loopback-only, unknown event kinds are quarantined, and the simulated delay is capped.
- The console backend, its static page server and the dashboard also bind to loopback only.
- The evaluation sample takes headless sessions only.

Re-measured the same day on 36 sessions: baseline 33.3% exact, 80.6% top-3; gemini-3.1-flash-lite 22.2%
and 44.4%. The published tables stand as measured; the new run is its own section in docs/04.
Resolving names that lost their numeric prefix then moved the LLM to 30.6% and 52.8% on the same answers.
Committed as `07fbc38` and `467312f`.

The other eleven questions and 13 remaining bugs were decided the same day. The work is planned in
`docs/KICKOFF/PLAN.audit-decisions.md`, steps 0-11, starting with Phase 12 snapshot identity. Also decided:
- the four promised metrics get built
- prompt v2 gets villain notes that match the simulator
- console consent is checked in the backend
- CORS is locked to the SPA
- the consumer's crash paths quarantine instead of crashing

No code has changed yet. Full account in docs/09.

Step 0 (12-12): all 18 answers are recorded in the audit's new `<decisions>` block.

Step 1 (12-12): each triage run writes its own snapshot and evaluation reads exactly one. `make eval`
fails on orphaned orders instead of reporting a smaller n. This closes Phase 12.

Step 2 (12-12): docs/04's triage trigger now matches the code (60 per run, re-triage allowed).

Step 3 (12-12): the four promised metrics are built, from stored answers. Stage reconstruction is
reported against both cleared and attempted stage, because the prompt never said which it meant:
30.6% exact against 66.7%. The LLM's confidence is uninformative (+0.021).

Honeypot parser (12-13): four of Joker's five absurd methods were never logged, as Phase 8 had
recorded. The container now runs uvicorn with `--http h11`, replacing the planned method swap.
The corpus has not been regenerated.

Step 4 (12-13): prompt v2 states only what the simulator produces; most v1 villain notes and the
powerstat table were wrong. v1 still renders byte for byte. v2 is unmeasured.

Step 5 (12-13): docs/07 gets the code's detection formula in place of the Phase 2 one. Docs only.

v2 input (12-13): the model is given HTTP method counts, and v2 defines "stage reached" as the
highest stage attempted. Still unmeasured.

Step 6 (12-13): the console backend refuses to open the bat bot without consent. Pathologies stay on in
console sessions, now written down and tested.

Step 7 (12-13): the unused `dagster-duckdb` dependency and the schema-registry port are gone. Verified
on a second, isolated compose stack.

Step 8 (12-13): Dagster's schedule and sensor are explicitly off, and stale statements about the
akabab data, Makefile stubs and test locations are corrected.

Step 9 (12-13): a bad field or empty message is quarantined instead of crashing the consumer, and the
chat-features guard can no longer pass before its table exists.

Step 10 (12-13): the console accepts only the SPA, survives a Gemini failure and frees finished
sessions; bodies and replies are capped; the simulator and finale report their failures. `chat_turn`
gains a `fallback` field.

Step 11 (12-13): `make freshness` and a future-timestamp test now exist. The clock-skew pathology
moves `received_at`, not `client_ts` as the plan said, so both leave the quarantined rows out.

Plan finished (12-13): all twelve steps committed; pytest 403, `dbt build` 98/98. Prompt v2 is
unmeasured. What is left open is listed in docs/09's closing entry.

### Reference

#### LLM results history (same 36 pinned sessions, as published)

| Metric | Baseline | qwen3.8-27b (Groq) | gemini-3.5-flash-lite | gemini-3.1-flash-lite (default) |
| --- | --- | --- | --- | --- |
| Exact | 30.6% → 36.1%\* | 16.7% | 13.9% | 27.8% |
| Top-3 | 77.8% | 36.1% | 41.7% | 50.0% |
| Archetype | 41.7% → 44.4%\* | 36.1% | 30.6% | 44.4% |
| Parse failures | 0.0% | 27.8% | 0.0% | — |
| Technique precision / recall / F1 | 65.4 / 39.7 / 0.49 | 57.0 / 20.5 / 0.30 | 71.4 / 29.7 / 0.42 | 60.9 / — / — |
| High-tier recall | 89.7% | 44.3% | 66.0% | 55.7% |
| `unknown` answers | n/a | 8/36 | 0/36 | — |
| Malformed slugs | n/a | 1 | 2 | 6 |

\*Baseline moved between the 3.5 and 3.1 measurements because 3 new sessions shifted its centroid reference. Partial-tier recall is 0% for every source. Since Phase 10, `make eval` reports n=28 against the current warehouse.

#### Commit map (current hashes)

| Hash | Date | Subject |
| --- | --- | --- |
| `b439944` | 09-25 | Docs: Track C moved from AWS to GCP and kind |
| `5fc91b1` | 09-23 | Phase 10: counterstrike, dashboard, orphan-row finding |
| `48e7b04` | 09-23 | Phase 9: bat bot and dormant-model fixes |
| `53be19a` | \~09-22 | Claimed dbt compatibility fix; ST06-era `stg_attack_runs` |
| `b0ce0e4` | 09-21 | Model change qwen → gemini-3.5-flash-lite |
| `1de4ef9` | 09-21 | Correct burst instructions and lineage group claim |
| `f4e5306` | 09-21 | CI: `workflow_dispatch`; CLAUDE.md Phase 7 progress |
| `f55b48f` | 09-21 | CI: pin `setup-uv` to `v10.1.0` |
| `05ded2b` | 09-21 | CI: `dbt build` against the sample partition |
| `4b0fa0a` | 09-17+ | README presentation, results chart, engineering log |
| `4d63f9f` | 09-17+ | Dagster orchestration, zero-credential verified |
| `2144294` | 09-17+ | Un-stub four Makefile targets |
| `7a3031b` | 09-17 | Phase 6 checkpoint: LLM vs baseline results |
| `d0ce845` | 09-17 | Two-Face / Killer Croc recurring confusion |
| `0f9f031` | 09-17 | Pin working Groq model |
| `4c288a0` | 09-17 | Stratified sampling for evaluation |
| `955104a` | 09-17 | Evaluation pipeline and marts |
| `d2091a8` | 09-17 | Rule-based baseline |
| `5fc9841` | 09-17 | Groq client, parsing, repair retry |
| `a501806` | 09-17 | Session context assembly |
| `57022bb` | 09-17 | Prompt v1 |
| `f33f6a7` | 09-17 | `mart_threat_scores` |
| `0cdc7ae` | 09-17 | Audit follow-ons |
| `4d51ebc` | 09-17 | Scope Two-Face duplicates test |
| `ecfef68` | 09-17 | Fix `separability.py` |
| `537bc73` | 09-17 | Randomize technique selection |
| `79b9a0e` | 09-17 | Cover `api.txt` and secret shapes in `.gitignore` |

Hashes for Phases 0–5, the Phase 8 + 3.1 swap commit, and the ST06 reorder are not recorded in the sources. `8038757` (later docs/09 touch) is mentioned without detail.

#### Test and build counts

| Point | pytest | dbt build |
| --- | --- | --- |
| Phase 1 | 23 | — |
| Phase 4 | 137 | — |
| Phase 7 CI | 231 | 77/77 |
| Phase 9 | 260 | 79/79 |
| Phase 10 | 281 | 82/82 |
| 10-08 changes | 284 | not re-run; no model changed (the finale's 13-model slice ran clean live) |
| 12-12 changes | 313 | 83/83 (scratch copy and simulated clean clone) |

#### Final stack

| Layer | Technology |
| --- | --- |
| Honeypot | FastAPI + Uvicorn |
| Streaming | Redpanda `v26.2.2` (Kafka API), confluent-kafka |
| Landing | pyarrow Parquet, Hive partitions, at-least-once |
| Warehouse | DuckDB |
| Transform | dbt-core 1.12.4 + dbt-duckdb, sqlfluff-templater-dbt |
| Orchestration | Dagster 1.13.22 + dagster-dbt + dagster-webserver |
| LLM | google-genai, `gemini-3.1-flash-lite` |
| Console / UI | FastAPI backend (8090), vanilla JS SPA (8091), Streamlit 1.64.0 + Altair dashboard (8501) |
| Tooling | uv, ruff, pytest (+ `AppTest`), pre-commit, GitHub Actions |
| Reference data | akabab/superhero-api (12 villains), MITRE ATT&CK (23 techniques, mitigations seed) |
| Planned (Track C) | Terraform, Helm, kind, GKE Standard (zonal), Airflow, Cloud Storage FUSE, Workload Identity, Artifact Registry |

#### Recurring patterns

- **Implausible numbers caught what tests missed:** 264 sessions, 43/59 “invalid” JSON bodies, 11/15 automatic archetype matches, an 87.3% chart value, `intent_flags_triggered` reading 6 instead of 3.
- **Fixes that didn't reach parallel code:** undeserializable handling (Phase 3 → Phase 6); dedup missing on each new staging model (`stg_botchat_turns`, then `stg_counterstrike_events`); each new event kind missing from `sample_partition.py`.
- **No snapshot identity on `raw_triage_predictions`:** four bites (Dagster check, `make triage`, 3.1 verification, sample-regeneration orphans). Now Phase 12, due.
- **Two-Face / Killer Croc confusion:** dbt test scoping, the baseline discriminator, a partial LLM case under qwen, and again under Gemini.
- **Docs and prose wrong until measured:** gating narrative, Ra's pivot claim, Croc volume, “two” unmeasurable techniques, the burst procedure, the lineage band, DuckDB “briefly blocks”, the `interactions` API.
- **Dormant code breaks on first real data:** four chat-feature bugs in Phase 5 models, first exercised in Phase 9.
- **Stale long-running processes served old code:** ports 8090 and 8501 held by verification instances in Part 8's manual pass, and again on 10-08, when a 15-day-old console backend made a live run show pre-change behavior.
- **Concurrency assumptions fail on the single-writer warehouse:** the dashboard “briefly blocks” claim (Part 8), then two finales running `dbt` at once (Part 10).

### Reconciliation notes

Eight places where the four sources disagree, with how this log treats each.

| Topic | What the sources say | Treatment here |
| --- | --- | --- |
| Dashboard `make` target | \[C1\] lists it as missing and open; \[CC2\] §11 adds `make dashboard` before the Phase 10 commit | Closed |
| gpt-oss “0/72” | \[A\], docs/04 and README say 0 of 72; \[CC1\] §8 says run 1 was the llama 404 and gpt-oss had one run of 36 | Corrected to 0/36; docs/04 and README still need the fix |
| Baseline published numbers | \[A\]/\[CC1\] give 30.6 / 77.8 / 41.7; \[C1\]/\[CC2\] cite 36.1 / 77.8 / 44.4 | Both kept; the second reflects a centroid shift from 3 added sessions |
| Trial vCPU limit | \[A\] says commonly 8 vCPU; \[CC2\] verified no fixed cap, regional CPUS quota binds | \[CC2\] supersedes |
| `k8s-data-platform` location | \[A\] says moved to a sibling location; `CLAUDE.md` said JiveRepo root; \[CC2\] found it at `Batcave_IDS/k8s-data-platform/` | Now a `Batcave_IDS` subfolder by decision |
| `CLAUDE.md` in git | \[A\] advised against ignoring it (09-17); \[CC1\] found it gitignored (09-21) | Open: confirm intended state |
| Count of contamination events | \[A\] says three; \[C1\] says the 3.1 swap was the third and the orphan finding the fourth | Four, as listed in Recurring patterns; the 264-session separability bug is a separate class |
| `53be19a` purpose | Its message claims a deprecated-syntax dbt fix; \[C1\] found the actual error was a forward-alias binder issue | Treated as not addressing the root cause; the CTE split did |

### Open items as of 2026-10-08

The most urgent items are the possible cross-project commit and Phase 12; everything else is scheduled or watch-only.

#### Do soon

- [ ] **Cross-project commit:** a `git add -A` during the Phase 10 ruff-format fix swept another project's changes into the commit. Check `git show --stat 5fc91b1`; if unpushed, `git reset --mixed HEAD~1` and re-stage only `Batcave_IDS/`; if pushed, `git revert`.
- [x] **Phase 12 — `raw_triage_predictions` snapshot identity:** done 12-12, step 1 of `docs/KICKOFF/PLAN.audit-decisions.md`.
- [ ] **Browser check of the finale:** watch the SIMULATION frame hold and the readout render in a real browser; not yet confirmed.
- [x] **Serialize finale pipelines (10-08):** fixed the same day with a process-wide lock, an in-memory landing check, and dbt stdout in the failure reason; verified live with four overlapping finales.
- [x] **Commit the 10-08 changes** (done, `d719616`)**:** the bat bot payload change (`services/console/{app,state,batbot}.py`, `console/app.js`, `tests/test_console_api.py`) and the finale fix (`services/console/finale.py`, `tests/test_console_finale.py`), plus docs/08, docs/09 and this log.

#### Scheduled or small

- [ ] **Joker corpus regeneration:** the honeypot accepts all five methods since 12-13 (`--http h11`, instead of swapping methods). Rebuild the container, regenerate the corpus, keep before/after numbers in docs/09.
- [ ] Fix the “0/72” wording in docs/04 and README to 0/36 for gpt-oss-20b.
- [ ] Confirm whether `CLAUDE.md` should be tracked or gitignored.
- [x] Slug names without their numeric prefix are resolved before scoring and counted (12-12).
- [ ] Slim images with uv dependency groups so Dagster and Streamlit stay out of pipeline images.

#### Watch or decide later

- [ ] Calibrated uncertainty under Gemini: is its loss due to constrained decoding, the model, or the prompt?
- [ ] Whether `detected` outcomes should count against `failure_tolerance`.
- [ ] Python `extract()` vs its SQL mirror in `int_session_features_observed.sql`; act only if they diverge.
- [ ] The AWS gap is covered only by the GCP → AWS equivalents table.

#### Track C

- [ ] Not started; handed off through `k8s-data-platform/HANDOFF.md`.
- [ ] Verify before spending: GKE fee and $74.40 credit, FUSE rename semantics and whether hierarchical-namespace buckets qualify for the free tier, GKE and provider defaults, Airflow 3 chart details, the trial's CPUS quota.
- [ ] Decide whether the cloud deployment stays live or is a one-time documented run, and record the trial expiry date.

## History: findings (from 09-engineering-log.md)

Findings from building this pipeline — bugs, diagnoses, and tuning decisions that changed how a
model or a measurement worked. Organized by finding, not by phase: each entry is what broke, how it
was caught, and what changed. The middle part is usually the more interesting one. Several of these
were caught by an implausible number rather than by a failing test, which is worth reading as its own
pattern — a test only fails when someone thought to write it; a number that doesn't add up will flag
things nobody anticipated.

Full detail and the real output live in the commit each entry cites; this page is the index a reader
would actually want.

---

### The request budget was silently capped at 7-12 attempts regardless of villain stats

**What broke:** `request_count` didn't track speed at all. Mister Freeze and Riddler, both speed 12,
produced 12.5 vs 4.7 requests/min — because the run loop terminated on stage *resolution* (a handful
of attempts), never on a duration. Speed only changed the sleep between requests, never how many
requests got made. The entire feature set was being computed over 7-12 requests no matter what a
villain's stats said.

**How it was caught:** two same-speed villains producing wildly different request counts, which
shouldn't be possible if speed drives volume — a direct contradiction of docs/03's own model, not a
crash or a failed assertion.

**What changed:** implemented docs/03's actual model — a request budget of
`requests_per_min × session_duration_s / 60`. Once the stage machine resolves, a villain that hasn't
spent its budget keeps generating traffic from where it stopped (Croc keeps grinding his stall point,
Freeze keeps holding at the objective); clean operators (Ra's al Ghul, Catwoman) stop early by design,
which became a signature property rather than something derivable from stats alone. Volume went from
7-12 attempts (1.5x spread) to 5-44 (~9x, matching the real 4x speed×durability spread) — and this
also fixed Croc's "highest raw request count" claim in docs/03, which had been false under the capped
loop and became true once the computation was correct. Small-sample spread had also been inflating
every effect-size denominator in the separability harness, so this unblocked that measurement too.
(`2cf615d`)

---

### `is_valid_json` marked 43 of 59 legitimately-invalid-body requests as invalid — and also 43 of 59 *valid* ones

**What broke:** a bare `json_valid()` check judged every request body, including ones from techniques
that were never supposed to send JSON at all (a raw form post, an empty body). It marked 43 of 59
requests invalid in a corpus with **zero actually-malformed bodies** — the check wasn't wrong about
syntax, it was answering the wrong question.

**How it was caught:** cross-checking the invalid-body count against the corpus's known pathology
rate (docs/03 says roughly 2% of bodies should be malformed) and finding the real number an order of
magnitude higher than the pathology alone could explain.

**What changed:** the check now judges only JSON-*shaped* bodies — content that was supposed to be
JSON and failed to parse — rather than flagging every non-JSON body as a data-quality problem. A
request whose technique never sends JSON isn't invalid; it's just not JSON.

---

### The traversal and injection technique matchers overlapped on one payload

**What broke:** the technique-evidence matchers in `transform/` are pinned to the literal payloads
`services/simulator/traffic.py` emits and tested against them by import rather than by copied string
(so drift between the simulator and the test is structurally impossible). That test caught a real
overlap: `/etc/passwd` appeared in the injection-technique payload set, so a pure path-traversal
session also matched the injection matcher — which would have fed Phase 6 injection evidence for a
session that only ever performed traversal.

**How it was caught:** a test built to prevent drift between simulator and matcher, not a test built
to catch this specific bug — it caught the overlap as a side effect of testing something else
entirely.

**What changed:** removed sensitive file targets (`/etc/passwd` and its siblings) from the injection
payload set. Sensitive file targets are traversal *targets*, not injection *syntax* — the two
technique's evidence should never have shared a token in the first place. (`d7d7f6a`)

---

### A corpus mixing bug produced six-figure-millisecond timing values that would have read as real findings

**What broke:** while re-running the separability harness for Phase 6, fixing an unrelated crash (a
tolerant-parse fix for the undeserializable pathology) required deriving villain identity from
`attack_run` ground-truth events on the Kafka topic instead of an in-memory mapping. The first version
of that fix matched **every** `attack_run` event on the topic with no filter. Result: 264 sessions
from what should have been a 120-session run. It had silently merged in an unrelated 144-session
pathology corpus sitting on the same retained topic (120 + 144 = 264, exactly) — and that corpus's
clock-skew and out-of-order pathologies produced six-figure-millisecond `inter_request_stddev_ms`
values that would have been written up as genuine findings about villain pacing.

**How it was caught:** the session count was implausible — 264 where 120 was expected — not a test
failure. Nothing about the query itself was wrong; the *scope* of what it read was.

**What changed:** the mapping now requires `pathologies_enabled == []` (this harness never injects
pathologies itself) and, when timing-scoped, a matching `timing_compression_factor`. Two regression
tests cover the exact 264-session scenario and the individual filters, using synthetic `attack_run`
dicts so no broker is needed to prove it. The same investigation also found a second, older bug in the
same file: `timing_compression_factor` had been recorded as `1.0` on every separability-generated
`attack_run` since Phase 3, regardless of the real `--time-scale` used — a self-describing-corpus field
that had never actually described itself for this one producer. Neither bug corrupted a historical
number (the real per-request pacing was always correct; only the *label* on one producer's ground
truth was wrong), but both are exactly the kind of drift a recorded-but-unverified field invites.
See also `docs/05-local-environment.md`'s Timing model section for the full trace. (`918070d`)

---

### Two-Face and Killer Croc are confusable on the same feature, twice, in two unrelated places

**What broke:** `exact_duplicate_path_pairs` — Two-Face's documented signature (he issues every
request exactly twice) — can't distinguish deliberate doubling from Killer Croc's retry-driven
grinding. Their real-corpus means differ by a few hundredths (2.21 vs 2.12). First surfaced as a
flaky-looking dbt test (`assert_twoface_duplicates_survive`, which needed scoping to sessions with
actual traffic once technique selection stopped guaranteeing it); resurfaced independently in Phase 6
as the rule-based baseline's Two-Face hard discriminator firing on 143 of 381 real sessions when only
~28 are actually his.

**How it was caught:** the dbt test instance surfaced through an unexpectedly low pass rate once
random technique selection replaced deterministic ordering; the baseline instance surfaced through
inspecting the classifier's raw prediction distribution and noticing one villain absorbing far more
guesses than any real base rate could explain.

**What changed:** the dbt test was scoped to sessions with a traffic-producing attempt, with a
second assertion guarding against the scoping making it vacuous. The baseline's Two-Face hard
discriminator was dropped entirely after three narrower single-feature fixes all failed to separate
the two villains — he's now classified by nearest-centroid only, weighing the feature alongside the
other twelve rather than trusting it alone. Documented in `docs/02` and `docs/03` as a property of the
*pair*, not two unrelated bugs: any future feature meant to separate them needs to encode *why* the
paths repeat, not just that they do.

---

### Docker's own healthcheck was polluting the ground-truth event stream

**What broke:** the honeypot's catch-all route logs and publishes every request it receives, including
Docker's healthcheck hitting `GET /` every 5 seconds. Ten `Python-urllib` healthcheck requests turned
up indistinguishable from real attacker traffic when cross-checking attempt-to-request correlation
during the Phase 2 checkpoint.

**How it was caught:** the topic's message count kept growing with no simulator run active — a live
number moving with no known cause.

**What changed:** a dedicated `/healthz` route, registered before the catch-all so Starlette matches
it first, that returns 200 without touching the session tracker or the event producer. An
infrastructure probe isn't attacker-facing traffic; logging it would silently contaminate ground truth
with synthetic noise. Verified: a fresh topic stayed at 0 messages through 20 seconds and 4 healthcheck
cycles, and the container still reported healthy. (`88d90b5`)

---

### `dev-reset`'s own spec would have deleted the committed sample partition

**What broke:** docs/05's original spec for `make dev-reset` was `rm -rf data/raw` — which, run as
written, destroys the committed sample partition (`data/raw/*/dt=*/hour=*/sample-*`) along with the
generated corpus it's meant to clear.

**How it was caught:** running `dev-reset` for real rather than trusting the Makefile as documented —
the placeholder file it clobbered was recovered from git, which is itself the signal that the
"spec-as-written" version was wrong.

**What changed:** a targeted delete that spares `sample-*` files specifically, verified end to end:
`dev-up` brings up a genuinely fresh environment, `dev-down` tears down cleanly, and `dev-reset`
removes generated data and the warehouse while leaving the sample partition untouched. (`6293a38`)

---

### The Layer 2 detection formula made noise level irrelevant to whether an attempt got caught

**What broke:** the Phase 2 detection formula (`noise_generated / 10`) detected roughly 48% of all
attempts across *every* villain regardless of intelligence or evasion — so loud that the noise and
evasion features it was supposed to be driven by were statistically meaningless.

**How it was caught:** a 300-run-per-villain Monte Carlo showed near-identical detection rates for
villains with wildly different stat profiles, which shouldn't happen if intelligence and evasion mean
anything in the model.

**What changed:** recalibrated to roughly 5% base detection per unit of noise, suppressed up to 70%
by a high-intelligence villain's evasion stat, capped at 85%. Overall detection dropped to 7-13% for
most villains and 27% for Killer Croc (the loud, low-intelligence outlier by design), and intelligence
vs. detection rate now correlates at r = -0.957 — "the most capable villain is the hardest to detect"
became true in the data rather than only true in the narrative. (`a2bf0f4`)

---

### Flushing before committing offsets — the order that loses nothing, verified by inverting it

**What broke:** nothing, this one is a design decision proven by testing its own failure mode. The
consumer commits Kafka offsets only after every Parquet and quarantine file in a batch is durably on
disk. Reversing that order — commit, then flush — passes every existing unit test, since none of them
simulate a crash between the two steps.

**How it was caught:** not a bug found in production; a property asserted directly (via an operation
log proving flush precedes commit) specifically because unit tests alone can't distinguish the two
orderings. The real proof is the kill-mid-batch restart exercise (`docs/exercises.md`).

**What changed:** nothing about the implementation — the finding is that this class of ordering bug
is invisible to conventional unit testing and needs a structural assertion plus a real kill-and-restart
exercise to actually prove. Getting the order backwards means a crash between commit and flush loses
a batch permanently; the correct order's failure mode is a duplicate, which deduplication already
handles. (`ea0d7a0`)

---

### Two dbt tests were wrong on first run, and the data was right both times

**What broke:** `assert_stage_monotonic` failed on all 144 sessions, requiring stage 0 cleared before
stage 1 — but stage 0 (Reconnaissance) is performed offstage by Lex Luthor and produces no attempts at
all, so every real session legitimately starts at stage 1. Separately, `assert_probability_calibration`
used a flat 0.10 gap tolerance and flagged `remote_services` (gap 0.162, n=41) as miscalibrated — which
is z ≈ 2.08, ordinary sampling noise at that sample size, not a real drift.

**How it was caught:** both by reading the failure output closely enough to notice the *shape* of the
problem rather than accepting "test failed, fix the code." A flat gap over 11 techniques with wildly
different sample sizes was always going to misfire in both directions — too strict at low n, too loose
at high n.

**What changed:** the monotonicity check now starts at stage 2, matching what the stage machine
actually produces. The calibration check uses a band of 3 binomial standard errors, which tightens as
`n` grows instead of staying fixed — and scoping it to *non-detected* attempts only turned out to be a
real correctness fix in its own right: `detected` overwrites success/failure in the outcome enum and
fires on roughly 48% of attempts, so an unscoped calibration rate was comparing a `computed_probability`
that only ever predicted clean outcomes against a population half-contaminated by detection events.
Overall calibration gap once correctly scoped: 0.0038, confirming Phase 3's independently-measured
0.006. (`be377dd`)

---

### Verifying the zero-credential orchestration path silently mutated the reported evaluation dataset

**What broke:** Phase 7's Dagster checkpoint requires proving the whole asset graph materializes with
no Groq key present. That verification run correctly exercised the triage asset's zero-credential
path — but it also wrote 4 new baseline-only orders (the production threshold selector's own session
set, distinct from the 36-session stratified sample Phase 6's evaluation was measured against) into
the same `raw_triage_predictions` table the reported numbers were computed from. The next thing built
on top of that table — a detection-coverage chart meant to reproduce Phase 6's already-published
figures — came out different: 87.3% high-tier baseline recall instead of the reported 89.7%.

**How it was caught:** regenerating a chart from "the same data" and getting a different number than
what was already committed to docs/04 and the README. The mismatch was the signal, not any error or
test failure — both runs completed successfully; they just weren't measuring the same population
anymore.

**What changed:** identified the 4 extra sessions precisely (present in `raw_triage_predictions` but
missing an `llm`-source counterpart, since the verification run had no key), deleted them, and rebuilt
the four downstream evaluation marts. The regenerated chart matched the committed numbers exactly
afterward. The general lesson: a verification step that writes to shared state needs to be checked
against what it might disturb, not just against what it was designed to prove — a green checkpoint and
a silently shifted dataset can coexist.

---

### A live doc-fetch on Gemini's API described a method that doesn't exist in the installed SDK

**What broke:** nothing in the codebase — this is a finding from *before* any code was written, while
researching the Groq→Gemini provider swap. Two independent fetches of Google's official quickstart and
structured-output documentation both described `client.interactions.create(...)` as the current method
for structured JSON output on the `google-genai` SDK. That method does not exist on the installed
package (`google-genai==2.24.0`) — `dir(genai)` has no `interactions` attribute at all. The real,
working method is `client.models.generate_content(...)`, a plainer and more familiar shape.

**How it was caught:** by rule, not by accident — this project's standing practice (established
repeatedly: the dagster-dbt API surface, the Groq model catalog, the sqlfluff autofix behavior) is to
verify a fetched or remembered API against the actually-installed package before writing code against
it, specifically because a documentation summary can embellish plausible-sounding details when a page
is sparse or JS-rendered. Two independent fetches agreeing with each other was *not* treated as
sufficient corroboration on its own; `dir()` and `inspect.signature()` against the real installed
package were checked before any implementation code was written. A live 404 error later, while
smoke-testing the model choice, independently corroborated the doc content wasn't entirely fabricated:
Gemini's own API error message for a deprecated model said *"We recommend you to use the Interactions
API"* — so an Interactions API most likely exists somewhere, just not as a public method on this SDK
version's `Client` object. The doc summary wasn't pure hallucination; it described something real that
isn't reachable the way it claimed.

**What changed:** nothing had to be undone, because the verification step happened before the
first line of `_call()` was written — the entire point of doing it in this order. Two further API
details were only discoverable by testing against the live service, not documentation, and both
surfaced during the same swap:
- `gemini-2.5-flash-lite`, the more mature and conservative model choice, returned a live `404`:
  *"This model models/gemini-2.5-flash-lite is no longer available to new users."* Nothing in Google's
  docs at the time of fetching flagged this — it was a real, current account-facing state, not
  something a training-data-bound model could have known in advance regardless of cutoff date.
- `thinking_config=ThinkingConfig(thinking_budget=0)`, added specifically to avoid repeating the
  `openai/gpt-oss-20b` reasoning-token failure from Phase 6, was **rejected** by `gemini-3.5-flash-lite`
  with an opaque `400 INVALID_ARGUMENT` carrying no field-level detail. Isolated by testing each config
  parameter individually against the live API (`temperature`, `response_mime_type`, `thinking_config`,
  `http_options`, `system_instruction`, one at a time) until the single failing one was found. Omitting
  the field entirely turned out to already produce zero thinking tokens on this model by default — the
  fix was simpler than the diagnosis.

Same shape, three times over in one investigation: a documentation source (fetched, remembered, or
scraped) is a lead, not ground truth, and the only source of truth for "does this API call actually
work" is calling it.

---

### Schema-constrained output fixed parse failures completely, and quietly removed calibrated uncertainty

**What broke:** nothing, exactly — this is a trade discovered by re-running the same 36-session
evaluation against a different provider, not a bug. Groq's free tier didn't cooperate with the
maintainer's VPN, so the triage LLM moved from Groq (`qwen/qwen3.8-27b`, plain
`response_format: json_object`) to Gemini (`gemini-3.5-flash-lite`, schema-constrained
`response_schema=TriageOutput`). Parse failures went from 27.8% (10/36, Phase 6) to **0.0% (0/36)** —
every one of 36 real API calls returned schema-conformant JSON on the first attempt. That's the
reliability win the schema constraint was expected to produce, and it fully delivered.

What wasn't expected: qwen had answered `suspected_villain: "unknown"` on 8 of 36 sessions, including
a well-calibrated non-answer on 2 of Ra's al Ghul's 3 sessions (confidence dropping to 0.45, reasoning
that named the specific signatures it couldn't find). Gemini answered `"unknown"` **zero times across
all 36 sessions**, at a flat ~0.84 mean confidence *including on sessions it got wrong* — one Killer
Croc misattribution came back at 0.90 confidence with grounded, specific, entirely wrong reasoning. The
Killer Croc / Ra's al Ghul result that had been the project's strongest LLM finding under qwen (2/2
real attempts correct on Croc, a calibrated non-answer on Ra's al Ghul) did not replicate under Gemini
at all — both villains went back to 0/3, same as the baseline.

**How it was caught:** by re-running the full evaluation rather than assuming a "better," more reliable
model would just be strictly better. The parse-failure improvement was expected and confirmed. The
missing calibrated-uncertainty behavior was not something being looked for — it fell out of comparing
the two chapters' confusion matrices and `confidence` distributions side by side, the same as any other
result in this project: reported because it was measured, not because it was anticipated.

**What changed:** docs/04's Results section keeps both chapters side by side rather than replacing the
qwen numbers, and states plainly that the qwen-era "the model can express calibrated uncertainty"
finding does not hold for the current default — it was a property of one model on one sample, not a
property of "LLM triage." Nothing in the pipeline changed to chase this; it's reported as a real,
measured trade a reader evaluating this pattern for their own use should weigh: schema-constrained
output buys structural reliability and appears to cost the model's willingness to decline an answer.
Whether that's inherent to constrained decoding, specific to this model, or an artifact of the prompt
not asking for it explicitly enough is an open question this project didn't have grounds to answer from
one comparison — worth a note for whoever picks this pattern up next, not a conclusion.

---

### `raw_triage_predictions` has no snapshot identity, and it's bitten the same evaluation twice

**What broke, the first time:** documented above ("Verifying the zero-credential orchestration path
silently mutated the reported evaluation dataset") — the Phase 7 Dagster zero-credential check ran
`run_triage()` with its production threshold selector, added 4 sessions outside the pinned 36-session
evaluation sample, and silently shifted `mart_detection_coverage`'s reported baseline recall.

**What broke, the second time, same shape:** while closing out the Gemini provider swap, re-verifying
that the literal `make triage` target (not just the underlying module call) still worked post-swap did
the same thing again — 72 rows in `raw_triage_predictions` became 76, 36 distinct sessions became 40,
same 4 session IDs both times. Caught immediately by the same before/after row-count check, not by any
test failing, and fixed the same way: identify the sessions with no `llm`-source counterpart, delete
them, rebuild the four evaluation marts.

**This is one pattern under two trigger paths, not two unrelated incidents.** `_select_sessions()`
(bare `make triage`, the production trigger — "sessions at or above the triage threshold") and
`_select_stratified_sessions()` (`make triage-eval-sample`, evaluation breadth — "top N sessions per
villain regardless of threshold") are both working exactly as designed; neither is missing a guard,
and adding one to either would be the wrong fix. `mart_threat_scores` and `dim_villains` mean
different things to a threshold cutoff versus a per-villain ranking, so the two selectors legitimately
pick different, overlapping-but-not-identical session sets from the same warehouse — that's correct
behavior for their two different purposes (docs/02's Catwoman calibration note is exactly why both
need to exist). The actual gap is structural: `raw_triage_predictions` is one shared, mutable table
keyed only by `(session_id, source)`, with no concept of "these rows belong to evaluation run X."
**Any** selector run against a warehouse whose current `raw_triage_predictions` content backs a
specific reported evaluation will silently extend it — this is a property of testing against shared
warehouse state with multiple independently-correct selection modes, not a bug in either mode. It's an
operational footgun for local iteration on a warehouse that already holds a pinned evaluation snapshot,
not a code defect to patch. A one-line pointer to this entry is left at the point in the code where a
future run is most likely to trigger it again; a real fix, if one is ever wanted, would mean giving
evaluation snapshots their own identity (a `run_id` or a separate table) rather than sharing the one
live table production writes to — worth doing if this bites a third time, not before.

---

### Extracting `StageMachine` reordered two `rng` calls for six of twelve villains

**What broke:** Phase 8 pulled the Phase 2/3 stage machine out of one blocking function
(`run_scripted_session`) into a resumable `StageMachine` so the console could pause where a human
decides something instead of reimplementing the stage machine. The extraction was meant to be pure
code motion — same statements, same order — because every seeded number this project has measured
(separability effect sizes, the detection-probability calibration, the pathology counts) depends on
the exact sequence `rng` is called in. It wasn't quite pure: the request budget and the per-run
pathology draws (`burst_window`, `schema_drift_at`) landed in `StageMachine.__init__`, which runs
*before* the warm-up HTTP call — but the original computed them *after* the warm-up, inside its
`try:` block. `RunIdentity.headers()` draws its own `rng` call during that warm-up for any villain
whose intelligence rotates its user agent (`>= 80` — six of the twelve), so the two orderings only
disagree for exactly that half of the roster.

**How it was caught:** a characterization test (`tests/test_simulator_machine.py`) written and pinned
*before* the refactor touched anything — a SHA-256 digest of the full seeded attempt sequence
(stage, technique, decision, `computed_probability`, `roll`, `outcome`, `noise_generated`) across all
twelve villains at five fixed seeds, with the pathology injector sharing the session's own `rng`
exactly as `make attack` does. The digest changed after the extraction. A call-site–tagged `Random`
subclass (wrapping `random()`/`randint()`/`choice()`/`shuffle()` to log every draw with its caller's
`file:line`) diffed against the pre-refactor code found the exact divergence: call index 5 was
`identity.headers()` in the original, `StageMachine.__init__`'s burst-window `randint` in the new
code.

**What changed:** moved the request-budget/burst-window/schema-drift computation out of `__init__`
and into `start()`, immediately after the warm-up call — the same relative position the original had
them in. Re-running the same digest afterward matched *without needing to regenerate it* — the
strongest form of "this refactor changed nothing observable." Confirmed independently on real
consumed data too: a fresh `make attack` run landed and compared field-for-field against the
pre-extraction behavior with zero mismatches. The lesson generalizes past this one bug: a resumable
class boundary drawn around a function that used to run start-to-finish will, by default, put
"setup work" in `__init__` — and any of that setup which draws from a shared `rng` has to go exactly
where the original computed it, not wherever construction happens to occur.

---

### A new ground-truth column landing on an already-populated corpus doesn't just read back `NULL` — it doesn't exist at all

**What broke:** Phase 8 added `session_source` (`headless` | `console`) to the `attack_run` event so
a reader could tell a human-paced console session from a corpus-grade headless one — the same
precedent as `timing_compression_factor`. The plan's assumption, by analogy with the schema-drift
pathology's `tls_fingerprint` column, was that `union_by_name = true` would read old rows back with
the new column `NULL`. Running `dbt build` against the real, already-landed corpus instead failed to
compile at all: `Binder Error: Column "session_source" referenced that exists in the SELECT clause -
but this column cannot be referenced before it is defined`.

**How it was caught:** running the actual build against real landed Parquet rather than trusting the
analogy — the project's own working principle ("verify against real output before building the next
layer") catching exactly the case it exists for.

**What changed the understanding, not the code:** the `tls_fingerprint` precedent and this one aren't
the same situation. Schema drift's pathology guarantees at least one landed batch *within the same
corpus* carries the new column, so `union_by_name` has something to project the others against as
null. A column added to the *code* has no such guarantee — every file landed before the change simply
lacks it, and if *none* of them have it yet, `read_parquet`'s unioned relation doesn't expose the
column at all, so `coalesce(session_source, 'headless') as session_source` fails to resolve rather
than evaluating to `'headless'`. The fix wasn't a SQL change: running one real `make attack` (a normal
`services.simulator` invocation, nothing special) landed the first row carrying the column, at which
point `union_by_name` behaved exactly as expected — 408 pre-existing rows read back `NULL` and
`coalesce`d to `'headless'`, the one new row read back `'console'`/`'headless'` as written, zero
`NULL`s in the built mart. Worth remembering for the next additive ground-truth field: the transition
corpus needs at least one real row with the new column before a coalesce over it will even compile,
not just before it will read correctly.

---

### Swapping to `gemini-3.1-flash-lite`: a deliberate change, verified with the same rigor as every
### forced one — and `raw_triage_predictions`'s missing snapshot identity bit a third time, self-inflicted

**The swap itself.** Every prior model change in this project (Llama → `gpt-oss-20b` → qwen → Gemini
3.5) was forced by an operational failure - a model pulled from serving, a reasoning-token budget
blowout, a rate limit, a 404. This one wasn't: `gemini-3.1-flash-lite` was a deliberate choice, made
before starting the Phase 8 commit. `services/triage/llm.py`'s own docstring already said what to do
about that: *"If the model changes, re-verify: this is a real, tested API quirk, not documented
behavior taken on faith."* Followed literally, in two parts.

**Part 1 — the `thinking_config` quirk did not carry over, in the good direction.** The isolated
per-parameter test that found `gemini-3.5-flash-lite` rejecting `thinking_budget=0` with an opaque
`400 INVALID_ARGUMENT` was re-run verbatim against `gemini-3.1-flash-lite`. This time it was
**accepted**, producing zero thinking tokens - the same result omitting the field already gives on
this model, so the two are equivalent and the field still isn't set. `thinking_budget=-1` (306
tokens) and `thinking_level="low"` (120 tokens) both still induce real thinking, closer to 3.5's own
132/67 than the *rejection* was - the one behavior that changed is that an explicit zero stopped
being a hard error. A model swap that goes smoothly can still hide a real behavioral difference if
nobody re-tests the exact thing the docstring flagged as environment-specific; this one happened to
land on the safe side, but that was found out, not assumed.

**Part 2 — the accuracy re-verification, and `raw_triage_predictions`'s snapshot-identity gap biting a
third time.** This entry names it because the entry that first found it said exactly when the fix
would become worth doing: *"a real fix ... worth doing if this bites a third time, not before"*
(see "`raw_triage_predictions` has no snapshot identity" above). It just did, during the very
verification meant to be careful about this.

Sequence: (1) confirmed the live `gemini-3.5-flash-lite` numbers matched the published ones exactly
(13.9%/41.7%/30.6% attribution, 71.4%/29.7%/0.42 technique) before touching anything, and separately
snapshotted the 36 `llm`-source rows to Parquet as a manual backup - the table itself carries no such
guarantee. (2) Ran `--stratified-per-villain 3` with the new model. **Without `GEMINI_API_KEY`
actually exported into the shell** (nothing in this project's Python path loads `.env` - only
docker-compose's own built-in support does, and that only reaches containers, never a bare host CLI
invocation), the run silently fell back to the zero-credential baseline-only path and printed a
plausible-looking "wrote orders for 36 sessions" - the eval that followed was unknowingly reading 36
untouched, stale `gemini-3.5-flash-lite` rows and matched the old numbers to the decimal place,
which is what made it noticeable rather than just quietly wrong. (3) Re-ran with the key genuinely
exported - real API calls this time - and the stratified selector, run against a corpus that had
grown by three sessions since the original evaluation (this same Phase 8 verification landed two
console sessions and one headless run earlier), picked 36 sessions that weren't quite the same 36:
34 shared, 2 different. `write_llm_order`/`write_baseline_order` key on `(session_id, source)` alone,
so the two dropped-then-reselected-elsewhere sessions left stale rows sitting in the table alongside
the 36 fresh ones - `baseline` read `n=38`, `llm` read `n=36`, and the two counts not even matching
each other was the tell. (4) Deleted the orphans, confirmed both sources back to a clean 36, re-ran
eval - and the numbers were **still** a controlled comparison against a moving target, because a
fresh stratified sample answers "36 sessions from today's corpus," not "the same 36 sessions as
before." **Fixed by pinning to the exact 36 `session_id`s from the step-1 snapshot** and re-triaging
baseline + LLM against exactly those - the only way to hold the sample constant while only the model
changes.

**Even the pinned comparison surfaced a real, disclosed confound, not a clean result.** Baseline's own
numbers on the identical 36 sessions moved (30.6% → 36.1% exact) between the two measurements, because
`classify_villain`'s nearest-centroid reference profiles are computed fresh over *every labeled
session currently in the warehouse* - by design, and correct - and this project's own Phase 8 testing
grew that warehouse by three sessions in between. Confirmed as corpus drift and not a scoring change
by a control that was already available: `classify_techniques` (technique reconstruction) takes only
a session's own features, no corpus-wide reference, and its baseline numbers were byte-identical
across both measurements. Recorded as a disclosed confound in docs/04 rather than hidden or re-run
against a frozen historical snapshot - freezing the corpus for one comparison would have meant
un-counting real data that's about to be committed, which is a worse distortion than stating the
confound plainly.

**The result, once clean: a genuine trade, not an upgrade.** `gemini-3.1-flash-lite` improves villain
attribution across every metric (exact 13.9%→27.8%, top_3 41.7%→50.0%, archetype 30.6%→44.4%) and
regresses on every technique-reconstruction metric and high-tier detection coverage (precision
71.4%→60.9%, recall 29.7%→25.6%, high-tier recall 66.0%→55.7%). Ra's al Ghul broke from 0/3 to 1/3
across all three LLM chapters combined - the first hit on that villain under any model - while Killer
Croc stayed 0/3 under both Gemini versions, same wrong villain (Bane) both times. The malformed-slug
hallucination (a real villain guess missing its numeric prefix, first seen under qwen and 3.5) also
got more frequent under this swap: 6 of 36 versus 3.5's 2 of 36. Full numbers: docs/04, README.

**The snapshot-identity gap is now a confirmed three-for-three, not a hypothetical.** All three bites
share the same shape - a selector or a manual pin runs against a `raw_triage_predictions` table that
has no idea which rows back which previously-reported evaluation, and something silently extends,
overwrites, or contaminates it. The two Dagster/CI incidents were caught by a row-count check; this
one was caught by the same discipline applied deliberately rather than by accident. Still not fixing
the underlying gap now - that's unrelated to a model swap and deserves its own scoping - but the
"worth doing if this bites a third time" condition from the original entry is now satisfied, and
whoever picks it up next doesn't need to go looking for justification.

---

### Three chat features, dormant since Phase 5, were all wrong the first time real data touched them

**What broke.** `int_session_features_observed`'s `chat` CTE (`chat_turns_completed`,
`probe_engagement_ratio`, `intent_flags_triggered`) was written in Phase 5, before any `chat_turn`
event had ever existed, against an assumed one-row-per-turn shape. Phase 9's actual event grain is two
rows per round (docs/02) - a `speaker='bot'` row and a `speaker='user'` row sharing one `turn_number`
- and the dormant SQL was never updated to match, because nothing had ever run through it to notice.
The first real bat bot conversation (four rounds - `538-ras-al-ghul`, `deploy_batbot`, engaged on
turns 1-2, disengaged on turn 3) found three independent bugs and a fourth definitional gap, all on
the same seven landed rows, none related to each other except by unlucky proximity in one small CTE:

- **`chat_turns_completed`: 7, not 4.** `count(*)` over the two-rows-per-round grain counts raw event
  rows, silently doubling docs/08's own vocabulary ("3-5 turns"). Fixed to `count(distinct
  turn_number)`.
- **`probe_engagement_ratio`: a real SQL NULL-in-CASE trap.** The original formula was `avg(case when
  refused then 0.0 else 1.0 end)` with no scope. `refused` is structurally null on every bot row (it's
  never populated there), and `case when null then ... else ...` silently takes the `else` branch -
  so every bot row counted as a non-refusal for free. Worth naming as its own pattern: this is a
  correctness bug that produces no error, no warning, and a plausible-looking number (a ratio between
  0 and 1) - the kind a reviewer skims past. Fixed by filtering the `avg()` to `speaker = 'user'` rows
  only.
- **`intent_flags_triggered`: coincidentally right, structurally wrong.** `count(extracted_intent_flags)`
  counts non-null values, which for user rows is just "how many user turns happened" - even a reply
  with zero flags lands as a non-null `'[]'`. Against this specific conversation (flag counts 2, 1, 0
  across the three user turns) the row-count (3) and the true total (2+1+0=3) happened to match -
  reconciliation would have passed by accident. Fixed to `sum(json_array_length(extracted_intent_flags))`.
- **`probe_engagement_ratio`, second pass: right formula, wrong signal.** Even scoped correctly (fix
  above), a `refused`-only formula measures a narrower thing than "engagement" means everywhere else
  in this phase. `services/console/batbot.py`'s `extract_signals()` already defines `engaged = (not
  refused) and bool(extracted_intent_flags)` as the one deterministic rule the turn-continuation
  decision itself reads. Confirmed directly on the real data: turn 3's reply ("Actually I'd rather not
  get into that over chat, sorry") wasn't caught by the refusal keyword list (`refused=false`) but
  correctly produced `engaged=false` in Python (zero flags) - which is exactly why the conversation
  moved to reveal at turn 4 instead of continuing to a fifth. A `refused`-only SQL formula cannot
  reproduce that. Reformulated to mirror `engaged`'s exact rule over the two columns SQL already has
  (`refused`, `extracted_intent_flags`) - a duplicated rule, not a shared one (`engaged` itself is
  never a landed field), commented in place so the two don't silently drift apart.

**Real numbers, before and after, same conversation:**

| Feature | Before (buggy) | After (fixed) | Ground truth |
|---|---|---|---|
| `chat_turns_completed` | 7 | 4 | 4 rounds actually played |
| `probe_engagement_ratio` | 1.0 | 0.667 | 2 of 3 user turns engaged |
| `intent_flags_triggered` | 3 | 3 | 2+1+0=3 (unchanged; this one was coincidentally already right) |

**Why this wasn't a Track A / Joker-bug situation, and got fixed in place rather than scheduled.**
Unlike the Joker absurd-method finding (a real bug in an already-shipped, already-measured Track A
corpus, deliberately left unfixed and scheduled separately), this model had never been exercised
against real data before this exact checkpoint - there was no published number anywhere depending on
the buggy formula, and reconciling "the real numbers match the real conversation" against corrected
formulas *is* what Phase 9's own checkpoint 6 exists to do. Fixing dormant, never-verified code the
first time real data reaches it is squarely in scope for the phase that produces that data, not a
detour from it.

---

### The same checkpoint, a fifth bug: `stg_botchat_turns` had no deduplication, and the committed sample was the thing that finally exercised it

**What broke.** Immediately after fixing the four bugs above, `make sample-partition` was re-run to
pull the real bat bot conversation into the committed sample (docs/06 Phase 9 checkpoint 7) - and
picked the *wrong* Ra's al Ghul session at first: `choose_sessions()`'s scoring only tracks whether
*some* session covers a rare high-observability technique, with no idea whether that session also
carries a real chat_turn conversation. A single afternoon of manual testing had produced 40 sessions
with a real `deploy_batbot` success, so the existing tiebreak picked among all 40 with no signal
telling it only one of them (`f5e822bc...`) had an actual conversation attached. Fixed by adding a
higher-priority sort key to `services/consumer/sample_partition.py`'s `choose_sessions()`:
`session_id in (sessions with chat_turn rows)` wins its villain's slot outright, ahead of the
existing rarity/pathology/row-count tiebreak - harmless for the other eleven villains (no chat_turn
data exists for any of their candidates, so the new key never differentiates among them), decisive
for the one villain where a real conversation exists.

**Once that was fixed, a second and more serious bug surfaced immediately.** `sample_partition.py`'s
raw-copy philosophy (`services/consumer/sample_partition.py`'s own module docstring) copies a chosen
session's rows verbatim into the *same* `dt=/hour=/` directory the real corpus file already lives in
- same `event_id`, same `received_at`, same `kafka_offset`, redacting only `user_text`. Every other
staging model that reads landed Parquet this way (`stg_attack_events_typed.sql`, `stg_attack_runs.sql`)
already deduplicates on `event_id` for exactly this reason - Phase 4/5 built that pattern knowing the
sample would eventually coexist with real corpus data in one committed session. `stg_botchat_turns.sql`
never got that treatment, because until this exact checkpoint no chat_turn sample had ever existed
to expose the gap. The moment it did: `stg_botchat_turns` returned 14 rows for 7 distinct `event_id`s,
and `intent_flags_triggered` (a `sum()`, sensitive to duplicate rows) silently doubled to 6 - while
`chat_turns_completed` (`count(distinct turn_number)`) and `probe_engagement_ratio` (an `avg()`) stayed
correct by accident of their own arithmetic, not because anything caught the duplication. **A test
that reconciles against real numbers only catches what it happens to check; the duplication was real
whether or not a given aggregate's shape made it visible.**

**Is this a new pattern, or a gap in an existing one?** The latter. `stg_attack_events_typed.sql` and
`stg_attack_runs.sql` already run `row_number() over (partition by event_id order by received_at asc,
kafka_offset asc) = 1` for exactly this coexistence - Phase 4/5 built it knowing the sample would
eventually sit in the same `dt=/hour=/` directory as the real corpus file. `stg_botchat_turns.sql` was
missing the pattern outright, not running a different version of it. But the two-column form is only
*sufficient* for those two models because request/attempt/attack_run's sample copies have no
`_EXCLUDED_COLUMNS` entry (`services/consumer/sample_partition.py`) - the sample row is a byte-for-byte
duplicate of the real one, so `received_at`/`kafka_offset` tying and picking either copy is invisible;
the two rows are identical. `chat_turn` is the *first* kind with a column exclusion, which is exactly
why it's the first kind where a plain two-column tiebreak isn't enough: the real row and its sample
twin are identical on `received_at` and `kafka_offset` (confirmed directly - the sample copy preserves
both verbatim) but differ on the one column that was deliberately redacted, so an arbitrary tie-break
would arbitrarily decide whether `stg_botchat_turns` shows real `user_text` or `NULL` for a sampled
session. So the fix is the existing three-model-old pattern, extended by exactly one column, for the
first kind where the existing two columns can't distinguish the copies.

Fixed with `row_number() over (partition by event_id order by received_at asc, kafka_offset asc,
(user_text is null) asc) = 1` - full ordering, three keys: `received_at asc`, `kafka_offset asc` (the
existing two, both ties on this data - not a hedge, an observed fact, not "landing timestamp" or
another simpler column would have worked, because `landed_at` is when *that physical file* was
written to disk, which differs between the original landing and the later `make sample-partition`
run for reasons that carry no meaning about which copy is "real" - it would break the tie, but
arbitrarily, the same problem in a different column), then `(user_text is null) asc` as the
deciding key - the one column whose difference between the two copies is the actual, documented
fact that matters (docs/02: `stg_botchat_turns` is the one place `user_text` deliberately survives),
so the row that has it wins deterministically rather than by which copy happened to land or get
globbed first.

**Verified against the built warehouse, not assumed from re-reading the SQL.** Querying
`data/warehouse.duckdb` directly, post-fix: the raw `chat_turn` glob (every landed file plus the
committed sample) currently holds 21 rows; grouping by `event_id` finds exactly 7 ids with 2 rows each
- the 7 rows the committed sample carries, each paired with its real-corpus twin - and 14 distinct
`event_id`s overall (7 duplicated + 7 that only ever landed once, from conversations not chosen for the
sample). `stg_botchat_turns` holds exactly 14 rows post-dedup - one per distinct `event_id`, zero left
duplicated - and for all 3 of the duplicated pairs where `user_text` actually differs between copies
(the `speaker='user'` rows; the duplicated `speaker='bot'` pairs are null on both copies, so the tie
never mattered for them), the surviving row in `stg_botchat_turns` is confirmed to be the one with
`user_text is not null` - the tiebreak picked the real copy every time, not by luck. (Earlier in this
same checkpoint, right after the fix, a smaller single-conversation snapshot verified the same thing at
smaller scale: 7 rows for 7 event_ids, all three features back to 4 / 0.667 / 3. The corpus has grown
since then from further live verification; the fix's correctness doesn't depend on which snapshot it's
checked against, so both are recorded rather than treating the earlier number as stale.)

Checkpoints 6a and 8 were re-run against this exact post-fix state as part of closing out the review:
`information_schema.columns` shows `user_text` on `stg_botchat_turns` only, no other relation in the
warehouse; the committed `sample-*.parquet` files hold 7 rows total, zero with a non-null `user_text`.

**The pattern across all five bugs in this one checkpoint, worth naming once:** every one of them was
dormant code - written once, correct-looking, never run against real data until Phase 9 produced the
first real chat_turn events and the first real committed sample containing one. None would have been
caught by a schema test or a type check; all five needed an actual conversation, actually landed,
actually sampled, actually reconciled by hand against what was actually typed and clicked.

---

### `raw_triage_predictions`'s snapshot-identity gap bit a fourth time, and this time it made a published table unreproducible

**What was found, at the start of Phase 10.** Querying the built warehouse directly:
`raw_triage_predictions` holds 72 orders across 36 sessions, but 16 of those orders (8 distinct
`session_id`s) are orphans - their `run_id` and `session_id` are absent from `fct_attack_runs` and
`mart_threat_scores` entirely. `fct_triage_evaluations` inner-joins `fct_intervention_orders`
against truth, which drops all 16 silently - no row, no warning, no changed row count anywhere the
pipeline itself surfaces.

**Is a published number wrong? No - checked directly, not assumed.** The model-swap comparison's
own eval query is `_print_attribution_table` (`services/triage/__main__.py:194-208`):
`from fct_triage_evaluations e inner join fct_intervention_orders o` - the exact vulnerable path,
not a query against the pinned 36 session_ids directly. But the timing clears it: the predictions
behind docs/04's numbers were written 2026-09-22 13:40-13:41 (`issued_at`, queried straight from
the table); the orphaning happened at Phase 9's checkpoint-7 sample-partition regeneration,
committed as `48e7b04` at 2026-09-23 00:53 - nine hours later. At measurement time all 36 sessions
still joined, so the eval printed n=36, which is exactly what docs/04 records. Corroborating
evidence: the entry above ("has bitten twice") shows this project already reads that same `n` value
closely enough to have caught a 38-vs-36 mismatch by eye; nothing like that was flagged for the
gemini-3.1-flash-lite chapter.

**What is broken: reproducibility, not correctness.** Running the identical published query against
today's warehouse:

| source | n | exact | top_3 | archetype |
|---|---|---|---|---|
| baseline (today) | 28 | 32.1% | 78.6% | 42.9% |
| baseline (docs/04, published) | 36 | 36.1% | 77.8% | 44.4% |
| llm (today) | 28 | 32.1% | 50.0% | 50.0% |
| llm 3.1 (docs/04, published) | 36 | 27.8% | 50.0% | 44.4% |

`make eval` today silently reports n=28 and materially different rates, with no error and no
indication anything changed. A reader following docs/04 and re-running `make triage && make eval`
today would not reproduce the published table, with nothing in the tool's own output explaining why.

**Root cause - confirmed by `git log`, not hypothesised.** `git log --diff-filter=D` on
`data/raw/*/dt=2026-09-16/*` names exactly one commit: `48e7b04`, Phase 9's own. `dt=2026-09-16` no
longer exists locally for any event kind - not even the gitignored `part-*.parquet` landing files.
For those 8 sessions, the committed sample partition was the *only* surviving copy of their raw
data anywhere; Phase 9's sample regeneration (choosing a different set of sessions to sample, per
that phase's own `choose_sessions()` fix) removed them from the corpus entirely, taking their
`stg_attack_runs`/`mart_threat_scores` rows with them while leaving their now-orphaned
`raw_triage_predictions` rows behind untouched.

**This will recur, and Phase 9 made it more likely, not less.** The condition is structural: any
session whose only surviving raw data lives in the committed sample, plus any later
`make sample-partition` run that selects a different session for that slot. `choose_sessions()`
gained a new highest-priority sort key in Phase 9 specifically to prefer sessions with chat_turn
coverage - a deliberate, correct change for Phase 9's own purpose, which also means future sample
regenerations are now *more* likely to swap out whichever session previously held a villain's slot.

**Disposition.** This is the same snapshot-identity gap already tracked as Phase 12 - a fourth
instance of one structural cause, not a new class of bug - and is not fixed here. What changed as a
result: docs/04 gained a reproducibility note beside the Results tables (the published numbers were
correct as measured; a fresh `make eval` today reports n=28 and why), and docs/06's Phase 12 entry
was bumped from "worth doing if this bites a third time, not before" to reflect that it has now
bitten a fourth time, through a new and confirmed-recurring trigger (sample-partition regeneration,
not just a triage re-run), with no code change required to reproduce it again.

---

### `sample_partition.py`'s coverage gap, found again for a new kind the same way it was for chat_turn

**What happened.** After building Phase 10's counterstrike pipeline, `make sample-partition` was
re-run to regenerate the committed sample with a real counterstrike sequence attached - and copied
zero counterstrike rows, despite real counterstrike data already sitting in the corpus from live
finale-pipeline verification. `choose_sessions()`'s scoring had a preference for chat_turn coverage
(Phase 9's own fix, for exactly this reason) but no idea whether a chosen session also carried a
counterstrike sequence - "some session finished" said nothing about which one, if any, actually had
one attached, the identical shape as chat_turn's original gap.

**This wasn't scoped in the approved Phase 10 plan** - the architecture and work-breakdown sections
never listed `sample_partition.py` as a file Phase 10 would touch, and the checkpoint list assumed
counterstrike would already coexist with real landed data in the sample without saying how. Closing
it was a small, mechanical fix, consistent with the project's own stated purpose for a committed
sample ("a reader can inspect actual output" - docs/01) - a kind the project produces that could
never appear in that sample would defeat that purpose for good, not just until the next phase - so
it was fixed rather than left as a known gap the checkpoint list couldn't actually be run against.

**The fix**: `EVENT_KINDS` gained `"counterstrike"` (no `_EXCLUDED_COLUMNS` entry needed - unlike
`chat_turn`, nothing about a counterstrike row is sensitive), and `choose_sessions()`'s score tuple
gained a second tiebreak, one priority level below chat_turn coverage: `sessions_with_counterstrike`,
read from `stg_counterstrike_events` the same way `sessions_with_chat_turns` already reads from
`stg_botchat_turns`. Two fresh console sessions were played through `deploy_batbot` to a real bat bot
conversation and a real completed finale (Ras al Ghul, Poison Ivy) specifically so at least one
villain's sample slot would have both a real conversation and a real counterstrike sequence to show,
not just one or the other.

**Verified against the rebuilt warehouse, the same way chat_turn's dedup was in Phase 9**: the raw
`counterstrike` glob (real + committed sample) holds 44 rows; `stg_counterstrike_events` returns
exactly 33 - one per distinct `event_id`, the 11-row sample's duplicate copies of an already-landed
sequence correctly collapsed. `assert_no_user_text_in_sample` and the eval-boundary counts
(`services/triage eval`) were both re-run after this regeneration and are unaffected - the published
n=28 headless numbers stayed exactly as they were before this fix.

---

### `stg_attack_runs.sql`'s ST06 reorder left a same-list forward-reference trap, and it fired non-deterministically in CI

**What happened.** A prior commit (`53be19a`, "Fix dbt error during CI/CD pipeline execution...",
made outside this session) moved `coalesce(session_source, 'headless') as session_source` from its
original position to the end of the model's SELECT list, to satisfy sqlfluff's ST06 rule (calculated
columns must follow simple passthrough ones). Locally, this compiled and ran clean - confirmed
directly: `dbt build` against the unmodified committed file, 82/82, no error, and the file has no
second expression anywhere that references `session_source` as an alias. Diagnosing this by reading
the file alone found nothing wrong with it.

**Reported independently: the identical committed SQL, unchanged since that commit (confirmed via
`git log`), produced a hard `Binder Error: Column "session_source" referenced that exists in the
SELECT clause - but this column cannot be referenced before it is defined` on one CI run, and built
cleanly on a later CI run of the same commit.** dbt/duckdb versions were checked and matched exactly
across both runs (`dbt=1.12.4`/`duckdb=1.11.0`), ruling out version drift as the cause. That leaves
the failure as genuinely non-deterministic against one fixed, unchanged file - worse than a plain
bug, since it means the same commit could pass or fail Phase 10's own CI with no code change
involved, and no root cause was ever fully pinned down beyond "the ST06 reorder created a shape
DuckDB's binder is not reliably consistent about."

**Fixed structurally, not by reordering again.** Reordering the coalesce back would only reintroduce
the ST06 violation the prior commit was fixing in the first place - the same trap, one move away.
Instead, `session_source`'s definition was split into its own CTE (`typed`): the inner SELECT
computes `coalesce(session_source, 'headless') as session_source` (satisfying ST06 by keeping it last
in *that* list), and the outer SELECT consumes `session_source` as an ordinary passthrough column
from `typed`, never as a same-list forward alias reference. This removes the ambiguous pattern
entirely rather than depending on the binder being lenient about it, whatever caused that leniency to
vary between the two CI runs - and it means any future column that needs to reference
`session_source` can be placed anywhere in the outer SELECT without reintroducing this fragility for
someone else to hit later.

**Verified, not assumed clean:** `dbt build` (82/82, no errors); `session_source` distribution
byte-identical before and after (`console: 13, headless: 397`, 410 total rows, queried directly
against the rebuilt `stg_attack_runs` both times) - confirming this is a pure structural change with
zero semantic effect; `sqlfluff lint` clean on the model and the full `models/` tree, confirming the
CTE split doesn't reintroduce ST06 or trip any other rule; full pytest suite (281) green throughout.

---

### The bat bot became the payload for any cleared run, reversing a Phase 9 decision

**What changed.** Phase 9 delivered the bat bot only when the `deploy_batbot` technique succeeded at
stage 4 (Phase 9 plan, decision 3: "an ordinary stage-4 option, no UI hint that it leads anywhere").
Every other stage-4 success ended the run on "Run complete: CLEARED." In practice that made the
reward for clearing the kill chain a status line, and made the bat bot reachable only by the
villains whose intelligence clears `deploy_batbot`'s gate (`min_intelligence` 40), and only when the
player happened to pick it. Now clearing stage 4 by any technique delivers the bat bot as the
payload. The consent notice, conversation, reveal, and counterstrike finale that follow are
unchanged. A stalled run still gets no payload.

**What was considered and not done.** Removing `deploy_batbot` from the catalog once it no longer
triggers anything. It was rejected for its reach: it's one of the 23 catalog techniques, the
existing corpus holds 426 attempts of it across 67 runs (76 successes, 19 rows in the committed
sample), and `stg_attack_attempts`' `relationships` test to `stg_techniques` would fail on all of them.
Removing it would mean regenerating the corpus and making the published docs/04 numbers incomparable.
So it stays an ordinary stage-4 technique: one route to clearing stage 4, no longer the only route
to the bat bot.

**The change.** One branch in `services/console/app.py`'s `/attempt`: a stage-4 success sets
`batbot_pending` regardless of technique, where it used to check
`technique_id == "deploy_batbot"`. The comments in `app.py`, `state.py`, `batbot.py`, and
`console/app.js` that named `deploy_batbot` as the trigger were updated. Headless runs are
unaffected, because the bat bot exists only in the console.

**Effect on data.** Every cleared console run now produces `chat_turn` rows, so the three chat
features in `int_session_features_observed` are non-zero for more console sessions. Console sessions
are excluded from the published evaluation by the `session_source` filter (Phase 10), so the
published numbers don't move.

**Verified.** The tests' stage-4 helper now clears stage 4 with any technique **except**
`deploy_batbot`, so the main test, `test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing`,
proves the new route rather than the old one. The Bat Bot tests passed 10 out of 10 repeated runs
against the unseeded RNG. Full pytest 281.

**Verified live (2026-10-08).** Ra's al Ghul cleared stage 4 with `input_capture`. The bat bot
appeared as the payload and ran five turns to reveal, then the finale was ready in 11.0 s, with the
baseline accusing Scarecrow at 0.9 (another real wrong accusation). Two things got in the way first,
and both are worth knowing:
- The first live run showed the *old* behavior, because port 8090 was held by a console backend
  left running since the 2026-09-23 verification, still serving pre-change code. Restarting Docker
  doesn't restart it, since the console runs on the host.
- The next two runs delivered the bat bot correctly, but their finales failed. That was a separate,
  pre-existing bug, logged in the next entry.

---

### Two finished sessions close together collide in the finale, and the error message was being thrown away

**What happened.** During the live check of the bat-bot-as-payload change (2026-10-08), the bat bot
worked, but the finale that follows it failed twice with `dbt run failed (exit 2):` and an empty
reason. Both rendered the degraded "ATTRIBUTION INCONCLUSIVE" readout.

**How it was narrowed down, without changing code.**
- The identical `dbt run --select …` succeeded when run from a shell, and again from a `uv run python`
  process launched the same way as the console. So it wasn't the command or the environment.
- Neither failed run appeared in `transform/logs/dbt.log`.
- Every finished session starts its own finale, stalled ones included. In both failed runs, a stalled
  session had finished a few seconds earlier, and its finale reached **ready**. The cleared session's
  finale, started while the stalled session's `dbt run` was still in progress, **failed**.
- Rerun with the test script waiting for each finale to finish before starting the next session, the
  cleared session's finale succeeded (ready in 11.0 s).

The cause is two `dbt` subprocesses running at once against the single-writer DuckDB warehouse, and
very likely the same `dbt.log` on Windows. The exact failing call isn't pinned down, because of the
second problem below.

**Not caused by the payload change.** It's latent in Phase 10's design: finale pipelines aren't
serialized across sessions. Phase 10's own verification ran its sessions minutes apart, so two finales
never overlapped. A player who stalls and immediately plays again within about 10 s would hit it.

**Second problem: the failure reason was empty.** `services/console/finale.py`'s `_run_dbt_build()`
puts only `stderr[-2000:]` into the reason, but dbt writes its errors to stdout. So the failure
surfaced with no message, and the real error was lost.

**Fixed (2026-10-08), in `services/console/finale.py`:**
- **A process-wide lock** (`_warehouse_lock`) around the warehouse phases: dbt run, scoring check, and
  triage write. Every finale runs as a thread inside the one console process, so a `threading.Lock` is
  enough. A queued finale shows "transforming" while it waits. The wait is bounded by
  `WAREHOUSE_LOCK_TIMEOUT_S` (120 s), after which the finale fails as "warehouse busy", so it's still
  never an infinite poll.
- **The landing check no longer opens the warehouse at all.** It only reads raw Parquet, so it uses an
  in-memory DuckDB connection. Before, it opened the warehouse read-write every second, which was a
  second collision path: a finale still waiting for landing would fail the moment another finale's dbt
  run held the file.
- **The failure reason now includes dbt's stdout**, with ANSI color codes stripped, so a dbt error is
  no longer lost.

**Verified.**
- Three new tests in `tests/test_console_finale.py`:
  - two concurrent finales never run the warehouse phases at once (maximum concurrency 1);
  - a finale that waits too long fails as busy;
  - dbt's stdout reaches the failure reason.
- The concurrency test is not vacuous: with the lock swapped for a no-op, it fails (`assert 2 == 1`).
- pytest 284.
- **Live, on a harsher case than the original failure:** four sessions finished within 1.2 s of each
  other (two stalled, two cleared through the bat bot), and all four finales reached "transforming" at
  the same moment. All four reached **ready**, one at a time, at 13.1, 19.4, 25.5, and 32.0 s. That's
  one dbt run, about 6 s, each. Before the fix, two overlapping finales were enough to fail.

**What this doesn't cover.** The lock serializes finales within the console process. A separate
process holding the warehouse while a finale's dbt run starts can still fail that run: for example, the
dashboard mid-query, or a `make transform` run by hand. The dashboard opens and closes a read-only
connection per query, so its window is short. The failure would now come back with dbt's real error
text rather than an empty reason.

---

### The baseline was grading itself on sessions it had learned from

**How it was found.** A read-only audit of the code against the docs (2026-12-08,
`docs/KICKOFF/SPEC.audit.md`). `baseline.py`'s docstring said its villain profiles never touch the
session being scored. They did: the centroids were rebuilt on every run from every labeled session in
the warehouse, the scored one and human-paced console ones included.

**How much it mattered.** Less than the audit first claimed. It was rated high severity as inflating the
published baseline; measuring it brought that down to medium. On the 31 evaluated baseline sessions
still in the warehouse:

| Reference | Exact | Top-3 | Archetype |
|---|---|---|---|
| Every labeled session (before) | 25.8% | 83.9% | 41.9% |
| Fixed, no evaluated or console session (now) | 25.8% | 80.6% | 38.7% |
| Leave-one-out, no console session | 25.8% | 67.7% | 38.7% |

Exact match doesn't move because hard rules decide 71% of these sessions before any centroid is used.

**Fixed (2026-12-12).** The profiles are now a committed file, `services/triage/reference_profiles.json`
(341 headless sessions, 21 to 31 per villain), built by `make baseline-reference`. It leaves out console
sessions, every session with a prediction, and the committed sample. `make triage` skips the sessions it
was built from, so the two stay disjoint. Baseline rows now say `rule-based-v2`.

**Considered and not done.** Leave-one-out: a clean clone has one session per villain, so leaving it out
removes that villain's only centroid. The fixed file also ends the drift docs/04 reports, where the
baseline moved from 30.6% to 36.1% because the corpus had grown.

**Not re-measured.** The published tables are unchanged, with a note beside them in docs/04 and the
README. This does not fix Phase 12: `raw_triage_predictions` still has no snapshot identity.

---

### The attempt_id guard checked a column name while the id sat inside `headers`

**What was wrong.** `attempt_id` is stripped from every model the triage side may read, but
`stg_attack_events` also selected the raw request headers as JSON, and 5,783 of its 5,787 rows had
`x-attempt-id` in there. The same JSON held `x-sim-delay-ms`, which only Mister Freeze's requests carry.
**Nothing leaked into a result**: no model, service or dashboard read the column, and `context.py` sends
an explicit list of columns to the LLM. It was one `select` away from leaking.

**Why the guard missed it.** Three separate reasons in `assert_no_attempt_id_in_triage_input`:
- it looked only for a column named `attempt_id`;
- its comment said it covered new models automatically, but it listed five tables by hand, and
  `mart_threat_scores` was never added;
- it referenced no models, so dbt was free to run it before they were built. On CI's empty warehouse,
  that passes without checking anything.

**Fixed (2026-12-12).** `headers` is no longer selected in staging; the landed Parquet keeps it. The guard
now finds models by their `triage_input` tag and rejects `headers` as well as `attempt_id`. dbt needs a
test's dependencies written out, so the list is still there, but a tagged model missing from it now
fails the test.

**Verified by breaking it** in a scratch copy: restoring `headers`, adding a tagged model without listing
it, and adding `attempt_id` to `mart_threat_scores` each failed the test, and it passed once restored.

**Same flaw, not fixed.** `assert_chat_features_excluded_from_threat_score` also references no models, so
it can run too early in the same way.

**`run_id` stays.** docs/04 listed it as excluded from the triage input, but the tables carry it and
selection and scoring join on it. It's a random id, one per session, so docs/04 was corrected instead.

---

### Negative response times were "clamped and counted" only in the docs

docs/03 and `mart_reconciliation`'s own note both said the clock-skew pathology's negative
`response_time_ms` values are clamped to null. No model did it: 17 negative rows reached
`fct_attack_events` and shifted `mean_response_time_ms` on 15 sessions, by up to 43 ms.

**Fixed (2026-12-12)** in `stg_attack_events_typed`. Clamping alone would have dropped the after-dedupe
count in `mart_reconciliation` to zero, so staging also sets `response_time_was_negative` and the mart
counts that. `assert_no_negative_durations` now checks the clamp.

**Verified, for this entry and the two above.** pytest 289, ruff and sqlfluff clean. `dbt build` 82/82 on
a scratch copy of the warehouse, and again on a simulated clean clone with only the committed sample.
Zero negative values left and 17 still counted. `feature-crosscheck` still agrees on every feature. The
real warehouse was not rebuilt; that needs `make transform`.

The audit's other two findings, `invalid_body_ratio` and the exposed ports, are the next two entries.

---

### `invalid_body_ratio` was 1.0 for every session, so it was removed

**What was wrong.** The feature averaged `case when body_is_valid_json then 0.0 else 1.0 end`. The macro
returns null for a request with no JSON body, on purpose, so those requests would be left out. A null
falls through to `else`, so they all counted as invalid instead. No body in the corpus is valid JSON, so
every session read 1.0, and the LLM was told every session was entirely malformed.

**Why removal and not a fix (2026-12-12).** With nulls skipped it would be 1.0 for the 22 sessions that
happen to contain a malformed body and empty for the other 419. Malformed bodies are injected at random,
at the same rate for every villain, so even the corrected feature says nothing about who attacked.
`mart_reconciliation` already counts them, which is where a data-quality defect belongs.

It was never a threat-score component or a baseline feature, so neither changes. The LLM's input does
change, and its published results have not been re-run.

---

### The compose ports were open to the network, and closing them slowed every connection

**What was wrong.** All five published ports were bound to every host interface. docs/01 said the honeypot
was reachable only inside compose, but the simulator runs on the host, so it never was. Kafka mattered
most: there is no authentication, so anyone who could reach port 9092 could publish events, ground truth
included. Two further gaps made that worse:
- the consumer used `event_kind` from the message as a directory name, so a value like `../../x` could
  write outside `data/raw`;
- `X-Sim-Delay-Ms` had no upper limit, so a caller could hold honeypot connections open indefinitely.

**Fixed (2026-12-12).**
- All five ports are bound to 127.0.0.1, and a test fails if one isn't.
- An event whose kind is not one of the five known kinds is quarantined with the reason, and the consumer
  carries on. **A new kind must now be declared in `services/consumer/schemas.py` before it can land**;
  before, it landed with its fields as strings.
- The delay is capped at 5,000 ms. Mister Freeze, the only villain that uses it, sends 250.

**The side effect, caught by running it.** Windows tries `localhost` over IPv6 first. With the ports bound
to IPv4 only, each new connection stalled about 2 s and Kafka printed connection failures. Everything still
worked, so no test would have shown it. The clients and the broker's advertised address now use
`127.0.0.1`: first request 2.14 s before, 0.08 s after.

**Considered and not done.** Publishing no ports and running everything inside compose is stricter, but the
console runs dbt against the host's warehouse, so it would have to be containerized too. Other processes on
the same machine can still send fake traffic. That's accepted for a local demo and stated in docs/01.

**Verified** in a throwaway compose project with its own volume and data folder: all five ports open on
loopback and refused on every other host address; a forged `../../escaped` event quarantined and nothing
written outside `data/raw`; a 60 s delay request answered in 5.0 s; a full simulator run landed, with
`landing-check` passing. pytest 300, ruff and sqlfluff clean, `dbt build` 82/82 on the scratch warehouse.

**The same gap outside compose, closed the same day.** Three servers run directly on the host and also
listened on every interface: the console backend (`:8090`, no authentication), its static page server
(`:8091`) and the dashboard (`:8501`, which shows ground truth). All three now bind to 127.0.0.1, with a
test. Checked by starting each one: it answers on loopback and is refused on the machine's other
addresses. `make dagster` and `make docs` already bind to loopback by default.

---

### The evaluation sample was spending slots on sessions it would never score

**What was wrong.** `make triage-eval-sample` takes the top three sessions per villain by threat score,
but didn't check where they came from. Console sessions are dropped by the evaluation marts, so one that
was picked used up a villain's slot and an LLM call for nothing. Found by dry-running the selection before
a re-run: it would have picked 36 sessions, 3 of them console, and scored 33.

**Fixed (2026-12-12).** The stratified selector takes headless sessions only, with a test. `make triage`
is unchanged.

**A trap met on the same run.** Setting `UV_ENV_FILE=.env` to load the Gemini key breaks the second half
of `make triage` and `make triage-eval-sample`. Both change into `transform/` to run dbt, where `uv` looks
for `.env` again, doesn't find it and exits. The predictions are written but the marts keep the previous
results, so `make eval` then prints old numbers with no error of its own. Use an absolute path.

---

### Re-measuring after the fixes: the baseline still leads

**What was run (2026-12-12).** `make triage-eval-sample` on 36 headless sessions, three per villain, after
the fixes logged above. Old predictions were cleared first, so `make eval` reports 36 for both sources,
with none orphaned. The previous warehouse is kept locally as `data/warehouse-before-rerun.duckdb`.

**Result.** The baseline scores 33.3% exact and 80.6% top-3; gemini-3.1-flash-lite scores 22.2% and 44.4%.
The baseline also leads on high-tier recall, 87.2% to 62.8%. Technique precision is level, and the LLM
leads only on the partial tier, 3.4% to 0%. Full table: docs/04.

**What it settles.** The baseline's lead did not come from being scored on sessions it was built from.

**What it doesn't.** The LLM's exact match is lower than the published 27.8%: 8 sessions instead of 10, on
a partly different set and with a changed input, so this run can't say why. Seven of its 36 answers were
malformed slugs, and three of those named the right villain. Validating the slug format is still open.

---

### Right villain, missing number: the LLM's malformed names are resolved before scoring

**What was wrong.** Every model this project has run sometimes drops a slug's numeric prefix: `bane` for
`60-bane`. It was first noted as a hallucination and left to be measured. In the 2026-12-12 run it was 7 of
36 suspects and 14 of 72 alternates, and every one was a real villain. Scoring them as wrong measured the
model's formatting, not its attribution.

**Fixed (2026-12-12).** `fct_intervention_orders` resolves a name that exactly matches one villain, for the
suspect and the alternates. Only a missing prefix is restored: a wrong prefix or an unknown name is left
alone and still counted as a hallucination.
- **The evidence is kept.** `raw_triage_predictions` holds what the model wrote, the mart carries it as
  `suspected_villain_raw`, and `make eval` prints the malformed rate as `bad_slug`.
- **The console finale applies the same rule** in Python (`resolve_villain_slug`), because it reads the
  LLM's answer before the mart runs. It would otherwise have accused "bane" instead of "Bane".

**Effect, on the same 36 answers with no new Gemini calls:** exact 22.2% to 30.6% (8 to 11 sessions) and
top-3 44.4% to 52.8% (16 to 19). Archetype and the baseline are unchanged, and the baseline still leads on
all three. The published tables predate this and count malformed names as wrong.

**Considered and not done.** Constraining the LLM's output to the twelve valid slugs. That would end the
problem, but the schema is deliberately open so that invented villains can be measured (docs/04).

**Verified.** pytest 313, ruff and sqlfluff clean, `dbt build` 83/83 on a scratch copy of the warehouse. A new
dbt test fails if two villains ever share a name, since resolving would then be a guess.

---

### The audit's last eleven questions are decided, and the remaining work is a written plan

**What happened (2026-12-12).** The audit's fixes so far landed as `07fbc38` (the fixed baseline
reference) and `467312f` (the decisions above and the name fix). Seven of the audit's 18 questions had
been decided. The other eleven are now decided too, and so are the 13 bugs still in the code.
Nothing in this entry changes code. The work is written as a step-by-step plan,
`docs/KICKOFF/PLAN.audit-decisions.md`, so it can be carried out in a later session.

**Decided:**
- **Predictions get a snapshot identity (docs/06 Phase 12).** A `snapshot_id` column on each row, one id
  per triage run. Evaluation reads one snapshot, the latest or a named one. Orphaned predictions, the
  reason `make eval` shows n=28 instead of 36, will stop `make eval` with an error instead of passing.
- **The triage trigger stays as coded.** docs/04 will be corrected to match. Once re-runs no longer
  overwrite, re-triage is harmless.
- **The four metrics docs/04 promises get built:** calibration, tactic-level recall, stage
  reconstruction, and techniques named but never attempted. They come from stored answers, so they need
  no new Gemini calls. The figure `make eval` prints as `hallucination_rate` is renamed, because it
  counts IDs outside the catalog.
- **The prompt's villain notes get rewritten, not the simulator.** Three notes describe behavior the
  simulator never produces: Joker's abandoned paths, Two-Face's coin flip, Catwoman's single tier-4
  touch. Implementing them would have regenerated the corpus and every number. Prompt v2 will say only
  what the code and the data show, and v1 stays reproducible. v2 is unmeasured until a Gemini re-run
  is approved.
- **The code's detection formula is the authoritative one.** docs/07 still shows the Phase 2 formula
  this log already records replacing.
- **Console consent moves into the backend, and pathologies stay on in console sessions.** Both are
  Track B changes, approved here.
- **Dagster's schedule and sensor stay manual.** A scheduled run can spend up to 60 Gemini calls every
  15 minutes.
- **`dagster-duckdb` and the schema-registry port go,** because nothing uses them.
- **The akabab dataset stays a 12-row seed,** and the docs will say so.
- **Track C is out of scope for this spec.** Its spec is `k8s-data-platform/HANDOFF.md`.

**Bugs accepted for fixing:**
- Medium:
  - one bad field crashes the consumer, which replays the same batch and crashes again
  - a Gemini failure in the bat bot gives a 500
  - the chat-features guard test can run before its table exists and pass without checking anything
- Low:
  - an empty Kafka message crashes the consumer
  - no limit on honeypot body size
  - no limit on bat bot reply length
  - finished console sessions are never freed
  - the Dagster sensor's fingerprint changes between processes
  - undelivered messages are ignored at shutdown
  - the finale keeps no stack trace

The missing freshness checks and `assert_no_future_timestamps.sql`, which docs/02 promises, will be
built.

**The CORS question, in detail.** Binding the console API to 127.0.0.1 stops other machines from
reaching it. It does not stop a web page from anywhere on the internet, open in the local browser, from
calling the API: that page's script runs on the same machine. With CORS open to every origin, the
browser also lets that page read the replies. Nothing on the API is secret, and the worst outcome is
fake events in a local simulation, so the risk is low. It is being fixed anyway, because the fix is
about ten lines:
- only the SPA's own address is allowed, and the `null` origin is not
- a Host-header check blocks DNS rebinding

The cost: the SPA must be served by `make console-web` and can no longer be opened from disk.

**Accepted as they are, no code change.** The finale's lock covers one process only, so a manual
`make transform` can still collide with a finale. That will be documented. Some SQL is built with
f-strings, but only from internal values.

**Order.** Steps 0-8 carry out the decisions, with snapshot identity first because the trigger and the
new metrics depend on it. Steps 9-11 are the bug fixes and can run in any order after step 0.

**Not done yet.** No code has changed for any of this. Two of the fixes may need a new event field: a
fallback flag on bat bot turns and a truncation flag on request bodies. The plan says to ask before
changing an event contract.

---

### Plan step 0: the answers are recorded next to the questions

**What changed (2026-12-12).** `docs/KICKOFF/SPEC.audit.md` has a new `<decisions>` block after its open
questions: one entry for each of the 18, naming the option chosen and the commit or plan step that
implements it. The questions are left as written. It also records that the f-string SQL stays as it is.
The entry above had already listed the new decisions, so they aren't repeated here. Docs only.

---

### Every triage run now has its own snapshot

**What was wrong.** `raw_triage_predictions` was keyed on session and source, with no record of which
run wrote a row. A later run overwrote some rows and added others, and `eval` read whatever was left.
It bit four times (docs/06 Phase 12), the last time turning a published n=36 into n=28 with no error.

**Fixed (2026-12-12), plan step 1.**
- Each row has a `snapshot_id`, one per triage run, and it is part of `order_id`. The console finale
  writes `console`. Rows from before are `legacy`.
- `ensure_table` migrates an existing warehouse with `add column if not exists` and a backfill. DuckDB
  1.5.5 accepts that despite the primary key, so no table swap was needed. Checked first on a copy,
  including reopening it with the change still in the write-ahead log.
- Inserts name their columns. They were positional, and one added column would have shifted values.
- `int_eval_snapshot` picks the one snapshot the evaluation marts score: the `eval_snapshot` var, or
  the latest run that isn't the console's. `make eval SNAPSHOT=<id>` sets it.
- `make eval` prints the snapshot and its n first, and fails on orders with no attack run.
  `--allow-orphans` makes that a warning.

**Settled along the way**, where the plan didn't say:
- `eval --snapshot` naming a snapshot the tables weren't built for is an error, not a rebuild.
- The one-row dbt test applies only when there are non-console predictions. A warehouse holding only
  console ones has nothing to score.
- There was no Dagster test to lean on, so the asset graph was checked once by hand.

**Behavior to know about.** The latest run wins. A `make triage` or a Dagster run after
`make triage-eval-sample` becomes what `make eval` and the dashboard show, until the sample's snapshot
is named.

**Verified** on copies of the warehouse. The migrated `legacy` snapshot gives the same figures as the
12-12 re-measurement with resolved names (baseline 33.3% exact and 80.6% top-3, LLM 30.6% and 52.8%).
A new baseline run landed beside it, and switching between the two worked. `make eval SNAPSHOT=` was run
from Git Bash and PowerShell. The Dagster job resolves, and the triage asset and `dbt_evaluation` materialize. A clean-clone
build from the committed sample passes, 85/85. No Gemini calls. pytest 327, ruff and sqlfluff clean.

---

### docs/04 described a triage trigger that was never built

**Doc correction (2026-12-12), plan step 2.** The "Trigger" section named an asset
`intervention_orders` that skipped sessions already triaged and stopped at 10. The asset is
`triage/raw_triage_predictions`, it takes up to 60, and it triages a session again. The section now
says that, and describes `make triage-eval-sample`'s per-villain selection beside it.

The code is what was kept (audit FR-047). Re-triage is safe now that each run writes its own
snapshot. Docs only.

---

### The four metrics docs/04 promised, and a stage number with two answers

**What was missing.** docs/04 listed calibration, tactic-level recall, stage reconstruction and
techniques named but never attempted. None was computed. The column `make eval` called
`hallucination_rate` counted IDs outside the catalog, which is a different thing and is always 0.00.

**Built (2026-12-12), plan step 3**, from stored answers, with no Gemini calls. `make eval` has a new
"Reconstruction" block, `fct_tactic_evaluations` is new, `fct_triage_evaluations` carries the stage
comparison, and the old column is `unknown_ids_per_order`. Definitions and figures are in docs/04.

**The finding.** The plan compared the model's `reconstructed_stage_reached` with
`fct_attack_runs.max_stage_reached`, the highest stage cleared. `int_session_features_truth` has a
column of the same name meaning the highest stage attempted, and the prompt asks for the stage
"reached" without saying which. The same 36 answers score 30.6% exact against one and 66.7% against
the other (83.3% and 94.4% within one). **Both are reported.** Choosing after seeing the scores would
have been choosing the result. A later prompt version should define the word.

**Also measured.** The LLM's confidence is 0.823 when right and 0.802 when wrong, which is
uninformative. Both sources name a technique that was never attempted about 36% of the time.

**Verified.** pytest 334, ruff and sqlfluff clean, `dbt build` 97/97 on a warehouse copy and on the
committed sample alone. The Dagster job still resolves and materializes with the new tests downstream.
The new figures reconcile with existing ones: never-attempted is 1 - precision for both sources.

---

### The honeypot now logs all five of Joker's absurd methods

**What was wrong (2026-12-13, found while measuring for plan step 4).** The container ran uvicorn
with its default parser, `httptools`, which answers a method it does not know with a 400 before the
app runs. `BREW`, `WHACK`, `MEOW` and `SMITE` were never logged; only `PROPFIND` got through. In the
2026-09-17 headless runs Joker sent 392 requests and 316 landed. The routing test passed throughout
because `TestClient` never touches the parser.

This was already on file: the Phase 8 session found it and scheduled a phase that would swap the four
methods for ones the parser accepts. The audit and its plan did not pick it up.

**Fix.** The Dockerfile's CMD now passes `--http h11`, which replaces the method swap. Joker keeps
all five, and an unfamiliar method from a real client is logged too.
`tests/test_honeypot_wire.py` starts uvicorn on loopback with the parser the Dockerfile names and
sends each method from `signatures.py`; it failed on four of the five before the change.

**Verified** on the host and in the rebuilt image: in a temporary container with Kafka disabled, all
five methods returned `/admin`'s 401. A honeypot container that is already running keeps the old
image until `docker compose up -d honeypot` recreates it.

**Not done.** The landed corpus and the committed sample still carry `PROPFIND` alone, and every
published figure was measured that way. Regenerating the corpus, with before and after numbers, stays
open.

---

### Prompt v2: villain notes that match the simulator

**What was wrong.** The audit named three notes describing behavior the simulator never had. Checking
every claim against the code and the landed sessions (2026-12-13, plan step 4) found it in most of
the twelve, and in the prompt's powerstat table too.

**Method.** Code paths, then headless sessions on a copy of the warehouse: 34 per villain (35 for
Bane), at mixed timing compression. Timing comparisons use only the ten faithful-timing runs each.
Values are medians unless marked.

| v1 claim | Code | Measured | v2 |
|---|---|---|---|
| Joker abandons a path before it succeeds | none | | dropped |
| Joker sends a nonsense payload about every 8th request | none; bodies are runs of `x` | | dropped |
| Joker uses absurd methods | `signatures._Joker`, 25% | `PROPFIND` only, 14 of 322 requests (the parser bug) | kept, marked as not in the input |
| Riddler sends `riddle=` | `signatures._Riddler` | no other villain has one | kept |
| Riddler and Two-Face stop on the first error | tolerance 1 stops the advance; `session.py` then grinds | 3 more attempts after the first failure | reworded |
| Two-Face sends everything twice | `signatures._TwoFace` | 2 distinct paths | kept |
| Two-Face splits paths 50/50 | none | | dropped |
| Bane goes straight to the top tier | none | 6% of sessions touch tier 4 | dropped |
| Bane hammers one endpoint | `signatures._Bane`, per attempt | top request is 56% of the session, below three others | reworded |
| Bane sends large bodies | strength 38 | max body 4,864 bytes, second to Croc's 14,191 | kept |
| Bane uses no evasion | user agent rotates at intelligence 80+ | rotates in 97% | dropped |
| Catwoman makes few requests and exits cleanly | `clean_operator` | 4 requests, the fewest | kept |
| Catwoman touches tier 4 exactly once | none | 6% touch it | dropped |
| Catwoman has essentially no errors | none | 82% of sessions have one; mean ratio 0.22 | dropped |
| Poison Ivy drips slowly over a long session | none | 9 requests in 3.1 s | dropped |
| Poison Ivy's bodies grow | power 100 | `body_bytes_trend` 0.22 where bodies exist, near the bottom | reworded |
| Poison Ivy has almost no errors | none | mean ratio 0.28 | dropped |
| Scarecrow seeks errors | `signatures._Scarecrow` | half its requests are `/admin/NNNN` | kept |
| Penguin rotates source IP | `rotate_ip` | every Penguin session, no other | kept |
| Harley's spacing is the irregular one | jitter capped at 1.0, as Joker's is | gap std/mean 0.58 against Joker's 0.87 | dropped |
| Harley has high volume | budget from speed and durability | 10 requests (17.5 faithful) | reworded |
| Harley repeats Joker's paths | none | | dropped |
| Freeze holds connections | 250 ms delay | 231 ms; next highest 39 ms | kept |
| Freeze touches very few paths | none | 6 distinct, among the most | dropped |
| Freeze has the longest sessions | | faithful run 21.6 s against Croc's 23.8 s | reworded |
| Freeze barely escalates | none | 82% reach tier 3 | dropped |
| Croc has no timing jitter | jitter 0.19 | gap std/mean 0.24, the lowest | reworded |
| Croc enumerates sequentially | none | | dropped |
| Croc is not about raw count | | 46 requests; next is 18 | reversed |
| Croc concentrates on few stages | gating: `port_sweep`, `brute_force` | 3 paths, never above tier 1 | kept |
| Ra's wastes almost no requests | none | `wasted_request_ratio` 0.23, among the highest | dropped |
| Ra's reaches the top tier and exits | `clean_operator` | 26% touch tier 4, 85% reach tier 3 | reworded |

**The powerstat table** claimed header stripping, exotic encodings, oversized headers, targeting of
high-tier paths and combat-driven tier climbing. No code does any of them, and
`BehaviorProfile.tier_aggression` is read by nothing. v2 and docs/03 Layer 1 state what `behavior.py`,
`machine.py` and the technique gates do.

**Built.** v1's notes moved verbatim to `prompts/v1/signature_notes.json`. A test renders v1 from the
seeds and compares it byte for byte with a render taken before the move. `PROMPT_VERSION` is `v2`.
docs/03 Layers 1 and 2 are rewritten, and `machine.py` no longer says Ra's al Ghul leads
`pivot_ratio` (audit X-25). The simulator did not change.

**Left as is.** v2 has not been measured. Joker's marker is invisible to the model because
`context.py` passes no HTTP methods. v2 still does not say whether "stage reached" means cleared or
attempted. Comments in `signatures.py`, `behavior.py` and `baseline.py` still repeat some of the old
claims.

**Verified.** pytest 344, ruff clean. No SQL changed. No Gemini calls.

---

### docs/07 still showed the Phase 2 detection formula

**What was wrong.** Phase 3 replaced `noise_generated / 10` with an intelligence-aware formula, and
this log said so, but docs/07 kept the old one (audit FR-012). The code is authoritative.

**Found by searching docs/03, docs/07 and the README** (2026-12-13, plan step 5) for the formula and
its 0.9 cap:

| Where | Statement | Action |
|---|---|---|
| docs/07, "What makes an attempt `detected`?" | `clamp(noise_generated / 10, 0, 0.9)` | now `min(0.85, 0.05 × noise_generated × (1 − 0.7 × intelligence / 100))` |
| docs/07, the paragraph under it | uses only the static `noise_level`, not villain intelligence | rewritten |
| docs/03 and the README | nothing derived from the old formula | none |

The 0.9 in docs/04 is the baseline's confidence on a hard rule, which is unrelated.

**Outside the searched files, left as is.** docs/06's Phase 3 list still names the old noise formula
as a recalibration item, which records what was open then. The comment in
`transform/tests/assert_probability_calibration.sql` still says `detected` fires on roughly 48% of
attempts.

Docs only.

---

### v2 is given HTTP methods, and "stage reached" means attempted

Two gaps v2 had on its first writing, both settled on 2026-12-13 before anything was measured.

**Methods.** The model's input listed paths, status codes, user agents and bodies, never the method, so
Joker's `BREW /admin` looked like any `GET /admin`. `build_session_context` now adds
`http_method_distribution`. v1 is not given it, so v1's input is what it was measured on. The
rule-based baseline does not read it. Sessions landed before the honeypot fix show only `PROPFIND` as
unusual.

**Stage.** v2's template says `reconstructed_stage_reached` is the highest stage attempted, whether or
not it succeeded. `make eval` still reports both cleared and attempted, because v1's answers predate
the definition. For v2, the attempted figure is the one the model was asked for.

**Verified.** pytest 347, ruff clean. No SQL model changed. No Gemini calls.

---

### Consent is checked by the console backend

**What was wrong.** docs/06 Phase 9 required that the chat endpoint not allow entry without consent.
Only the SPA enforced it: any caller could `POST /batbot/start` and open a conversation that stores
what is typed (audit FR-075).

**Fix (2026-12-13, plan step 6).** `/batbot/start` requires `{"acknowledged": true}` and otherwise
returns 400 without creating a conversation. The flag must be a JSON boolean; `"yes"` is rejected.
The time is recorded as `consent_acknowledged_at` on the in-memory console session. No event field was
added, so it is not in the warehouse and does not survive a restart.

**Pathologies.** The audit also asked whether console sessions should have them on (FR-056). They stay
on by decision: they corrupt only the observed stream, and console sessions are excluded from
evaluation and from the baseline reference. A comment at `SessionRegistry.create`, docs/08 and a test
now say so.

**Verified.** pytest 352, ruff clean, `node --check` on the SPA script. The consent tests failed
against the old endpoint. The browser flow was not clicked through. No SQL changed.

---

### Two unused things removed: dagster-duckdb and the schema-registry port

**What was unused (2026-12-13, plan step 7).** Nothing imported `dagster_duckdb`, and nothing used a
schema registry, though compose configured one and published it on `:18081`.

**Changes.**
- `pyproject.toml` drops `dagster-duckdb`. The `uv.lock` diff is that one package and nothing else.
- `docker-compose.yml` drops `--schema-registry-addr` and the `18081` port. The test that counts
  published loopback ports now expects four instead of five.
- docs/05's Dagster section said a DuckDB resource was configured. There never was one: the only
  resource is dbt, and the triage asset opens the warehouse itself.

**Verified.** pytest 352 under the new lock, ruff clean, no SQL changed. A second compose project,
derived from the edited file with its own names, ports and data folder, built both images from the
new lock. One `370-joker` attack ran through it and `landing_check` passed: 7 requests sent, 8 landed
(the eighth is the session bootstrap, which `requests_sent` does not count), 13 attempts, and topic
matching disk. One of the 8 was a `WHACK`, so the `h11` parser also holds in the built image.

**Still listening inside.** Redpanda's `dev-container` mode starts a registry on `:8081` in the
container regardless, and it answers there. It is no longer published; docs/05 says so.

**Not done.** The everyday stack was left running on the old configuration. The next `make dev-up`
recreates the broker container (its data volume stays) and rebuilds both images.

---

### Dagster stays manual, and three stale statements

**Schedule and sensor (2026-12-13, plan step 8).** Both now say `STOPPED` explicitly. That was
already Dagster's default, so nothing behaves differently; the code now records that it is a choice,
and why: with a key, one run can make up to 60 Gemini calls every 15 minutes, and the sensor's
`hash()` fingerprint changes between processes. The second reason goes away with plan step 10.9. A
schedule or sensor already switched on in the UI stays on.

**Corrected.**
- The README, CLAUDE.md and docs/05 said the akabab dataset was vendored under `data/villains/`.
  That folder holds only `.gitkeep`; the twelve rows in `transform/seeds/villains.csv` are the subset.
- The Makefile listed working targets under "Stubs — not yet implemented" (audit X-26).
- docs/02 placed the two `relationships` tests on the fact tables. They are on
  `stg_attack_attempts` and `stg_attack_runs` (X-27).

Track C was already recorded as out of scope in step 0.

**Left as is.** `.pre-commit-config.yaml` still says to add a sqlfluff hook in Phase 5 (X-26). It is a
comment only, and `pre-commit` blocks every commit in JiveRepo while that file has unstaged changes.

**Verified.** pytest 352, ruff clean, the definitions load with both reporting `STOPPED`. No SQL
changed. `dagster dev` was not started.

---

### One bad message no longer stops the consumer

**What was wrong (audit bugs 1, 3 and 4).** One value that didn't fit its column, such as a
non-integer `path_tier`, raised out of the flush. Nothing was committed, so a restart replayed the
same batch and failed again. An empty message (a Kafka tombstone) crashed it too. Separately, the
dbt test that keeps chat features out of the threat score had no dependency on the table it reads, so
it could run first and pass without checking anything.

**Fixed (2026-12-13, plan step 9).**
- When a batch fails to convert, it is retried row by row. Rows that fit land; the rest go to
  `data/quarantine/invalid_fields/`, and the offsets commit. A failure that no single row explains
  still stops the commit.
- A null message is quarantined as `undeserializable`.
- `landing_check` counts both categories. It now parses topic messages with the consumer's own
  `parse_event`: its separate copy would have crashed on a tombstone or a bare JSON number.
- The chat test declares `depends_on` and fails when `mart_threat_scores` is missing.

**Found while probing the fix**, both covered by the same decision to quarantine (FR-022):
- A `received_at` near year 1 or 9999 with a UTC offset parsed, then overflowed during partitioning.
- Deeply nested JSON raised `RecursionError`, which the parse step did not catch.

**Left as is.** Some wrong values still convert without complaint: `1.5` lands in an integer column
as `1`, a string in `pathologies_enabled` is split into characters, and an unparseable timestamp
becomes null. The honeypot validates what it publishes, so only another producer on the broker can
send these.

**Verified.** pytest 373; the new behavior tests fail against the previous code. ruff clean, sqlfluff
clean on the changed test, `dbt build` 97/97 from the committed sample in a scratch warehouse, and
the guard fails on a warehouse without the table. `landing_check --no-topic` passes on the local
corpus. No broker was involved: the running consumer keeps the old code until it is rebuilt.

---

### The console, honeypot and simulator stop trusting their surroundings

**What was wrong (audit bugs 2, 5-8 and 10-12).** A failed Gemini call turned a bat bot turn into
a 500 and stranded the run. The honeypot read a request body of any size, and one over the broker's
limit was lost. `user_text` had no limit. Any web page open in the local browser could call the
console API. Finished console sessions were never freed. The simulator exited 0 when messages had not
been delivered. A failed finale logged nothing. The Dagster sensor's fingerprint used `hash()`, which
differs between processes.

**Fixed (2026-12-13, plan step 10).** Changes to Track B code: bugs 2, 6, 7, 8 and 12.
- A Gemini failure or an empty reply uses the scripted line and logs why. The bot row is marked by a
  new nullable `fallback` field on `chat_turn` (event, landed schema, staging, fact), added with
  approval because nothing else in the row tells a stand-in from a keyless run.
- The honeypot keeps the first 65,536 bytes of a body, reading in chunks; `body_bytes` is the full
  size. No new field: a `body_bytes` above the limit is how a cut body shows.
- `user_text` is at most 2,000 characters, in the API and in the input box.
- CORS allows only the SPA's two origins, and only a loopback `Host` is served. The SPA now calls
  `127.0.0.1:8090` and has to be served by `make console-web`; opened from disk it no longer works.
- A session is freed when its finale ends, keeping the answers `/state` and `/finale/status` need.
  At most 20 are live, finished ones going first, then the longest idle.
- The simulator counts messages still queued after the flush plus delivery errors, and exits nonzero.
- The finale's catch-all logs the traceback with the session id.
- The sensor's digest is SHA-256, in `orchestration/fingerprint.py` so it can be tested without a
  compiled dbt project.

**Accepted without code.** The finale lock is per process, so docs/05 now says not to run
`make transform` or the dashboard during a finale. The f-string SQL was already settled in
SPEC.audit's decisions.

**Verified.** pytest 396; the new behavior tests fail against the previous code. ruff clean, sqlfluff
clean on the changed models, `node --check` on the SPA script. `dbt build` 97/97 from the committed
sample in a scratch warehouse, and again with a `chat_turn` file that has `fallback` beside the sample
files that don't. No Docker, no Gemini calls, and the SPA was not clicked through in a browser.

---

### The freshness and future-timestamp checks docs/02 promised

**What was wrong (audit doc gap 14).** docs/02 listed source freshness and
`assert_no_future_timestamps`. Neither existed.

**The plan had the pathology backwards.** It said to check `received_at` and not `client_ts`, "which
the clock-skew pathology makes deliberately future". The honeypot moves `received_at`: an hour ahead
on about 1% of requests (23 of 6,159 rows landed locally). A test on every row would have failed
`make transform` for most of the hour after an attack. Decided with the user: skip quarantined rows.

**Fixed (2026-12-13, plan step 11).**
- `assert_no_future_timestamps` covers all five event kinds, without quarantined request rows.
- `make freshness` runs `dbt source freshness` over `request`, `attempt` and `attack_run`. Those
  sources are declared only for this; models still read through `raw_events`. Skewed rows are
  filtered out, or one would hide up to an hour of staleness.

**Verified.** pytest 403, ruff and sqlfluff clean, `dbt build` 98/98 from the committed sample in a
scratch warehouse, and again on a copy re-stamped to now with one row an hour ahead. Freshness passed
just-landed data, warned at 1.5 hours and errored at 6.5.

---

### The audit plan is finished

All twelve steps of `docs/KICKOFF/PLAN.audit-decisions.md` are committed (2026-12-12 and 13). pytest
went from 313 to 403, and `dbt build` from 83 to 98 nodes. No step called Gemini.

| Step | Commit | Result | Where it differed from the plan |
|---|---|---|---|
| 0, record the decisions | `4cdb17f` | done | |
| 1, snapshot per triage run | `a9eebcd` | Phase 12 closed | no Dagster test existed, so the asset graph was checked by hand |
| 2, triage trigger | `7fc6b45` | docs match the code | |
| 3, four missing metrics | `38b69ce` | built from stored answers | stage is scored against both cleared and attempted |
| 4, prompt v2 | `f93ef2c` | unmeasured | most v1 notes and the powerstat table were wrong, not only the three named |
| 5, detection formula | `abfdcbb` | docs match the code | |
| 6, consent in the backend | `1c53b24` | done | |
| 7, unused dependencies | `df92879` | verified on a separate compose stack | |
| 8, Dagster manual | `ad5e467` | done | the stale pre-commit comment stays; editing that file blocks commits |
| 9, nothing dropped | `6551b40` | done | two more crash paths found and fixed |
| 10, hardening | `068af3c` | done | `chat_turn` gained `fallback`; a cut body has no flag of its own |
| 11, freshness | `6ea65c0` | done | the clock-skew pathology moves `received_at`, not `client_ts` |

Two changes were not in the plan: the honeypot's HTTP parser, which had been dropping four of Joker's
methods (`5d51d4c`), and giving v2 the method counts and a definition of "stage reached" (`c85fc7c`).

**Left open, none of it fixed here.**
- Prompt v2 has not been measured.
- The landed corpus and committed sample hold only `PROPFIND` from Joker. Regenerating needs Docker.
- Comments that still state old behavior: the docstring in `signatures.py` (Harley's bursts),
  `behavior.py` (combat drives escalation, though `tier_aggression` is read by nothing), `baseline.py`
  (Two-Face's coin flip) and `assert_probability_calibration.sql` (48% detected).
- `make triage` can select a console session above the threshold. It is never scored, but costs a
  call.
- docs/03's checkpoint items 5 and 6 don't hold on the landed corpus, as its dated note says.
- Some wrong values still convert without complaint in the consumer: `1.5` becomes `1`, a string
  becomes a list of characters, an unparseable timestamp becomes null.
- The consent flow and the SPA changes from step 10 have not been tried in a browser.

## L-001 Approved trim set

Date: 2026-12-14
Stage: trim
Type: DECISION
What: Approved: T-001 to T-011, TT-001 to TT-023, TC-001 and TC-003 to TC-009, the doc drift in TRIM-REPORT section 4, and U-001 to U-005 as recommended. Declined: TT-024 and TC-002.
Why: docs/trim/TRIM-REPORT.md records the findings but not which ones were approved.
Basis: ACTUAL
Evidence: User instructions of 2026-12-14.
Traces: R-079
Status: active

## L-002 One commit per batch

Date: 2026-12-14
Stage: trim
Type: DECISION
What: Each trim commit covers one batch of findings and names every ID in its subject; each finding still gets its own CHANGE entry.
Why: The user set batches of three or four findings, in place of one commit per finding.
Basis: ACTUAL
Evidence: User instruction of 2026-12-14.
Traces: L-001
Status: active

## L-003 One engineering log

Date: 2026-12-14
Stage: trim
Type: DECISION
What: The two narrative logs are merged into docs/ENGINEERING_LOG.md, which new entries go into.
Why: The project had two narrative logs and none in the log standard.
Basis: ACTUAL
Evidence: User instruction of 2026-12-14.
Traces: L-001
Status: active

## L-004 Finish evicted sessions as stalled

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Build R-076: evicting an unfinished console session finishes it as stalled and publishes its attack_run.
Why: It adds behavior or tests, which a trim run does not do; it is built in a separate session after the trim.
Basis: ACTUAL
Evidence: `execution_directives.to_build` in docs/KICKOFF/SPEC.md lists R-076.
Traces: R-076
Status: accepted

## L-005 End-to-end smoke target

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Build R-077: `make e2e` plus its manual browser checklist.
Why: It adds behavior or tests, which a trim run does not do; it is built in a separate session after the trim.
Basis: ACTUAL
Evidence: `execution_directives.to_build` in docs/KICKOFF/SPEC.md lists R-077.
Traces: R-077
Status: accepted

## L-006 README images

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Capture docs/images/dagster-lineage.png and redpanda-lag.png from a live run (R-078).
Why: It adds behavior or tests, which a trim run does not do; it is built in a separate session after the trim.
Basis: ACTUAL
Evidence: `execution_directives.to_build` in docs/KICKOFF/SPEC.md lists R-078.
Traces: R-078, R-077
Status: accepted

## L-007 Missing requirement tests

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Write the tests that R-005, R-043, R-044 and R-063 call for.
Why: It adds behavior or tests, which a trim run does not do; it is built in a separate session after the trim.
Basis: ACTUAL
Evidence: `execution_directives.to_build` in docs/KICKOFF/SPEC.md lists R-005, R-043, R-044 and R-063.
Traces: R-005, R-043, R-044, R-063
Status: accepted

## L-008 Counterstrike line 9 wording

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Reword readout line 9 so the T1529 line describes a shutdown (R-061).
Why: It adds behavior or tests, which a trim run does not do; it is built in a separate session after the trim.
Basis: ACTUAL
Evidence: `execution_directives.to_build` in docs/KICKOFF/SPEC.md lists R-061.
Traces: R-061
Status: accepted

## L-009 T-001 unread triage fields removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Removed REQUIRED_FIELDS, TriageResult.warnings and raw_response, and the parsed value validate() returned; TT-002 and TT-003 went with them.
Why: Nothing stored, printed or read them.
Basis: ACTUAL
Evidence: Commit d0a4720, llm.py net -31 lines; the suite then passed 401, with dbt build 98/98.
Traces: R-052, R-053
Status: active

## L-010 T-002 session.py re-exports removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The four importers of machine.py names through session.py now import from machine.
Why: The re-export layer only forwarded names.
Basis: ACTUAL
Evidence: Commit d0a4720, net -12 source lines; the suite then passed 401, with dbt build 98/98.
Traces: R-013
Status: active

## L-011 T-003 drive_honeypot deleted

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Deleted the wrapper; its test (TT-001) now calls send_requests, and SPEC.md's R-018 evidence names the renamed test.
Why: Only a test used it.
Basis: ACTUAL
Evidence: Commit d0a4720, traffic.py -12 lines; the suite then passed 401, with dbt build 98/98.
Traces: R-018
Status: active

## L-012 T-005 one-value dbt vars inlined

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The calibration and Two-Face thresholds moved from dbt_project.yml into the two singular tests, with the same values.
Why: Each var had one value and one reader.
Basis: ACTUAL
Evidence: Commit da3eeca; both tests compile to the same SQL as before, and the suite then passed 401, with dbt build 98/98.
Traces: R-041
Status: active

## L-013 T-006 autopilot_choice inlined

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: run_scripted_session takes candidates[0] itself, and StageMachine.autopilot_choice is gone.
Why: It had one caller.
Basis: ACTUAL
Evidence: Commit da3eeca, net -5 source lines with T-005; the suite then passed 401, with dbt build 98/98.
Traces: R-013
Status: active

## L-014 One unlisted test line edited for T-004

Date: 2026-12-14
Stage: trim
Type: DECISION
What: test_no_column_is_null_typed loops over KIND_FIELDS alone, without the made-up kind.
Why: The made-up kind only exercised the fallback T-004 removes, and the report did not list that test.
Basis: ACTUAL
Evidence: With T-004 applied that test failed with KeyError; user instruction of 2026-12-14.
Traces: R-026, L-001
Status: active

## L-015 T-004 unknown-kind schema fallback removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: landed_schema and known_field_names index KIND_FIELDS directly; TT-004 went with the fallback.
Why: The consumer quarantines an undeclared kind before either function is called.
Basis: ACTUAL
Evidence: Commit 7a7ab58, schemas.py net -7 lines; the suite then passed 400, with dbt build 98/98.
Traces: R-024, R-026, L-014
Status: active

## L-016 T-007 schema_drift_active deleted

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Deleted the PathologyInjector property; TT-010 dropped the two asserts that read it.
Why: Only a test read it.
Basis: ACTUAL
Evidence: Commit 0207335, pathologies.py -4 lines; the suite then passed 400, with dbt build 98/98.
Traces: R-020
Status: active

## L-017 T-008 SIMULATOR_TOKENS deleted

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Deleted the constant and its comment.
Why: Nothing referenced it.
Basis: ACTUAL
Evidence: Commit 0207335, pathologies.py -2 lines; the suite then passed 400, with dbt build 98/98.
Traces: R-020
Status: active

## L-018 T-009 eviction multiple made a constant

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: SessionTracker no longer takes eviction_multiple; EVICTION_GAP_MULTIPLE = 4.0 replaces it.
Why: Production never passed the parameter.
Basis: ACTUAL
Evidence: Commit 0207335, honeypot/session.py net +1 line; the suite then passed 400, with dbt build 98/98.
Traces: R-003
Status: active

## L-019 T-010 unused connection parameter removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: landing_check._read no longer takes a DuckDB connection.
Why: It never used the argument.
Basis: ACTUAL
Evidence: Commit db781bc; the suite then passed 400, with dbt build 98/98.
Traces: R-067
Status: active

## L-020 T-011 six placeholders removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Deleted the .gitkeep files under orchestration/ and five transform/ directories.
Why: Each directory already holds tracked files; data/villains/.gitkeep stays for R-074.
Basis: ACTUAL
Evidence: Commit db781bc; the suite then passed 400, with dbt build 98/98.
Traces: R-074
Status: active

## L-021 TT-005 parse helper tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Seven tests of the private fence and parse helpers became one table through triage_session.
Why: They tested internals.
Basis: ACTUAL
Evidence: Commit 6546cc2, test_triage_llm.py net -22 lines; the suite then passed 396, with dbt build 98/98.
Traces: R-052
Status: active

## L-022 TT-006 attempt id asserted on the event

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: attempt_id is now asserted on the published event, and SPEC.md's R-006 evidence drops the removed header-parser test.
Why: The old tests called a private function.
Basis: ACTUAL
Evidence: Commit 6546cc2, test_honeypot_routing.py net -8 lines; the suite then passed 396, with dbt build 98/98.
Traces: R-006
Status: active

## L-023 TT-007 extraction version test dropped

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Dropped the test that EXTRACTION_VERSION exists.
Why: It asserted an internal constant.
Basis: ACTUAL
Evidence: Commit 6546cc2, -8 lines; the suite then passed 396, with dbt build 98/98.
Traces: R-058
Status: active

## L-024 TT-008 debug delay default test dropped

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Dropped the test that the debug pre-commit delay defaults to zero.
Why: It asserted an attribute's default.
Basis: ACTUAL
Evidence: Commit 6546cc2, -7 lines; the suite then passed 396, with dbt build 98/98.
Traces: R-022
Status: active

## L-025 TT-009 constant-subset test dropped

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Dropped the check that CENTROID_FEATURES is a subset of FEATURE_COLUMNS.
Why: load_reference_profiles already raises on a feature mismatch.
Basis: ACTUAL
Evidence: Commit bba7538, -7 lines; the suite then passed 387, with dbt build 98/98.
Traces: R-049
Status: active

## L-026 TT-011 session tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The honeypot session tests are three tables, which now pin the exact gap and 4x eviction boundaries.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit bba7538, net -27 lines; the suite then passed 387, with dbt build 98/98.
Traces: R-003
Status: active

## L-027 TT-012 probability tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The probability and detection tests are one test or table per rule.
Why: They were variations of two rules.
Basis: ACTUAL
Evidence: Commit bba7538, net -31 lines; the suite then passed 387, with dbt build 98/98.
Traces: R-011, R-012
Status: active

## L-028 TT-013 matcher tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The matcher tests are one payload table and the catalog sweep.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit bba7538, net -63 lines; the suite then passed 387, with dbt build 98/98.
Traces: R-035
Status: active

## L-029 TT-014 baseline rule tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The hard discriminator and technique rule tests are one table each.
Why: They were variations of two rules.
Basis: ACTUAL
Evidence: Commit 23f1c8f, net -23 lines; the suite then passed 397, with dbt build 98/98.
Traces: R-049, R-050
Status: active

## L-030 TT-015 lineage checker tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The synthetic manifest cases are one table of lineage to expected leaks.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 23f1c8f, net -9 lines; the suite then passed 397, with dbt build 98/98.
Traces: R-039
Status: active

## L-031 TT-016 quarantine tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The undeserializable message tests are one table, including the repeated unparseable-message test.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 23f1c8f, net -18 lines; the suite then passed 397, with dbt build 98/98.
Traces: R-024
Status: active

## L-032 TT-017 signature tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The villain signature tests are one table.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 23f1c8f, net -32 lines; the suite then passed 397, with dbt build 98/98.
Traces: R-016
Status: active

## L-033 TT-018 counterstrike tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The readout script tests are one table plus the degraded-script test.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 8e9b002, net -35 lines; the suite then passed 394, with dbt build 98/98.
Traces: R-061
Status: active

## L-034 TT-019 behavior profile tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The behavior profile tests are one stat-to-property table.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 8e9b002, net -23 lines; the suite then passed 394, with dbt build 98/98.
Traces: R-015
Status: active

## L-035 TT-020 identity tests table-driven

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The identity rotation tests are one table.
Why: They were variations of one rule.
Basis: ACTUAL
Evidence: Commit 8e9b002, net -2 lines; the suite then passed 394, with dbt build 98/98.
Traces: R-017
Status: active

## L-036 TT-021 repeated Croc stall tests dropped

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: Dropped two of the three Killer Croc stall tests, keeping the exact gated-technique case.
Why: They asserted one fact three times; the seeded-sequence test still pins the run's stall.
Basis: ACTUAL
Evidence: Commit 8e9b002, net -24 lines; the suite then passed 394, with dbt build 98/98.
Traces: R-010
Status: active

## L-037 TT-022 repeated writer test removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: test_an_already_string_value_is_not_double_encoded is gone.
Why: Another writer test already covers it.
Basis: ACTUAL
Evidence: Commit 538424d, test_consumer_writer.py -21 lines together with TT-023; the suite then passed 392, with dbt build 98/98.
Traces: R-023
Status: active

## L-038 TT-023 per-kind landing test removed

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: test_attack_run_events_land_the_same_way is gone, although the report's stated cover (a landed chat_turn row) is wrong: the named test writes an attack_run row.
Why: The writer has no branch per event kind, and the schema parity tests cover chat_turn.
Basis: ACTUAL
Evidence: Commit 538424d, same file; the suite then passed 392, with dbt build 98/98.
Traces: R-024, R-026
Status: active

## L-039 R-068 characterization test

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: tests/test_simulator_pathology_check.py pins every pathology count and the pass or fail result of pathology_check.report.
Why: No test covered the function TC-004 splits.
Basis: ACTUAL
Evidence: Commit 2637554, +62 test lines; passed on the unchanged code; the suite then passed 393, with dbt build 98/98.
Traces: R-068
Status: active

## L-040 TC-001 emit traffic loop split out

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: StageMachine._emit hands its traffic driving to _drive_traffic.
Why: One function resolved, shaped, sent, published and paced (CL2, CL3).
Basis: ACTUAL
Evidence: Commit 96de4de, machine.py +38 -33; the pinned sequence digest passes and request output matched a capture taken before the edit; the suite then passed 393, with dbt build 98/98.
Traces: R-018, R-020
Status: active

## L-041 TC-003 landing report split by check

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: landing_check.report is one function per printed section.
Why: One function printed five independent checks (CL2, CL3).
Basis: ACTUAL
Evidence: Commit f3c267d, landing_check.py +138 -102; report output matched a capture taken before the edit; the suite then passed 393, with dbt build 98/98.
Traces: R-067
Status: active

## L-042 TC-004 pathology report split

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: pathology_check.report has separate counting and printing functions.
Why: One function counted and printed everything (CL3).
Basis: ACTUAL
Evidence: Commit 6956de6, pathology_check.py +121 -87; report output matched a capture taken before the edit; the suite then passed 393, with dbt build 98/98.
Traces: R-068, L-039
Status: active

## L-043 TC-005 finale pipeline flattened

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: run_finale_pipeline calls _wait_for_landing and _score_and_attribute.
Why: Ingest polling, the lock and scoring sat in nested try blocks (CL3).
Basis: ACTUAL
Evidence: Commit 96de4de, finale.py +62 -56; finale states, failure reasons and lock release output matched a capture taken before the edit; the suite then passed 393, with dbt build 98/98.
Traces: R-059
Status: active

## L-044 R-078 characterization test

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: tests/test_coverage_chart.py pins render_svg's output for a fixed input.
Why: No test covered the generator TC-009 splits.
Basis: ACTUAL
Evidence: Commit 5d3520a (one commit for TC-006 to TC-009, chosen by the user), +23 test lines; passed on the unchanged code; the suite then passed 394, with dbt build 98/98.
Traces: R-078
Status: active

## L-045 TC-006 per-session triage steps shared

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: run_triage and triage_console_session call the baseline and LLM order steps in console_triage.py, where an existing test's mocks still apply.
Why: Both functions inlined the same steps (CL3).
Basis: ACTUAL
Evidence: Commit 5d3520a (one commit for TC-006 to TC-009, chosen by the user), __main__.py +22 -56 and console_triage.py +106 -46; stored rows, prompts and results matched a capture taken before the edit; the suite then passed 394, with dbt build 98/98.
Traces: R-047, R-059
Status: active

## L-046 TC-007 attempt endpoint split

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The attempt handler calls _offered_technique and _advance_run.
Why: One handler validated, attempted, advanced and finished the run (CL3).
Basis: ACTUAL
Evidence: Commit 5d3520a (one commit for TC-006 to TC-009, chosen by the user), app.py +69 -57 including TC-008; every attempt branch matched a capture taken before the edit; the suite then passed 394, with dbt build 98/98.
Traces: R-057
Status: active

## L-047 TC-008 producer settings and delivery report shared

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: services/common/producer.py holds the producer settings and the failed-delivery message used by four services.
Why: The settings were repeated three times and the callback four times (CL5).
Basis: ACTUAL
Evidence: Commit 5d3520a (one commit for TC-006 to TC-009, chosen by the user), producer.py +16; settings and messages matched a capture taken before the edit; the suite then passed 394, with dbt build 98/98; the honeypot image was not built.
Traces: R-001, R-018, R-058, R-061, DC-01
Status: active

## L-048 TC-009 render_svg split

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: render_svg is assembled from header, gridline, bar, tier label and legend functions.
Why: One function built the whole chart (CL3).
Basis: ACTUAL
Evidence: Commit 5d3520a (one commit for TC-006 to TC-009, chosen by the user), generate_coverage_chart.py +65 -57; the SVG matched a capture taken before the edit; the suite then passed 394, with dbt build 98/98.
Traces: R-078, L-044
Status: active

## L-049 R-079 docs corrected

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The drifted statements in docs/02, 03, 05 and 07 and the traffic.py docstring now describe the code, and a README clause pointing at a removed explanation is gone.
Why: R-079 requires the docs to match the code; the same fixes to the gitignored CLAUDE.md stay local.
Basis: ACTUAL
Evidence: Commit 123a3be; R-079's search finds only the metric name in docs/04 and a phase checkpoint in docs/06; the suite then passed 394, with dbt build 98/98.
Traces: R-079, R-070, R-003, R-030
Status: active

## L-050 U-001 separability extras kept in R-068

Date: 2026-12-14
Stage: trim
Type: DECISION
What: The separability diagnostics and the --villains and --consume-only options stay, and R-068 in SPEC.md now names them; the SPEC stays at version 1.0.
Why: The user chose to keep the Phase 3 investigation tools rather than delete them.
Basis: ACTUAL
Evidence: Commit 1817dc8, SPEC.md +2 -1.
Traces: R-068
Status: active

## L-051 U-002 EXTRACTION_VERSION deleted

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: The constant, the comments that cited it and two doc mentions of a versioned keyword module are gone.
Why: No production code read it and no chat_turn row recorded it; the user chose deletion.
Basis: ACTUAL
Evidence: Commit 52e8cc4; the suite then passed 394, with dbt build 98/98.
Traces: R-058
Status: active

## L-052 U-003 LLM failure made visible

Date: 2026-12-14
Stage: trim
Type: CHANGE
What: make triage prints why the LLM gave no answer, a finale that fell back to the baseline reports it as its reason, and the message includes the transport error.
Why: The error was kept in TriageResult.error, which nothing printed or stored.
Basis: ACTUAL
Evidence: Commit 43fabb6; a client that cannot connect showed the cause on both paths; 394 tests passed, dbt build 98/98.
Traces: R-050, R-059
Status: active

## L-053 U-004 tests keep their names

Date: 2026-12-14
Stage: trim
Type: DECISION
What: Tests are not renamed to carry R-IDs; the evidence elements in SPEC.md are the trace.
Why: The user chose the existing mapping over renaming the tests.
Basis: ACTUAL
Evidence: L-001 records the approved set; no test was renamed for this.
Traces: none
Status: active

## L-054 U-005 test ratio accepted

Date: 2026-12-14
Stage: trim
Type: DEVIATION
What: Test lines are 48.1% of implementation lines (6051 of 12581), over the B12 cap of 35%.
Why: What remains after the test findings is acceptance testing at tier T2, and the user accepted the ratio.
Basis: ACTUAL
Evidence: Line counts at 43fabb6; the baseline ratio was 50.8%.
Traces: none
Status: active

## L-055 pathology-check can pass with a pathology missing

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: List all twelve pathology counts even at zero, so an absent one fails the check.
Why: Six are listed only once counted: missing source_ip, missing path, schema drift, both clock skews and undeserializable.
Basis: ACTUAL
Evidence: report() returned True on the R-068 test corpus with the missing-path event removed.
Traces: R-068
Status: accepted

## L-056 Three baseline hard rules have no test

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Add tests for the Poison Ivy, Scarecrow and Ra's al Ghul rules.
Why: A change to any of them would go unnoticed.
Basis: ACTUAL
Evidence: With each rule switched off, on a scratch copy at 43fabb6 the full suite still passed (394).
Traces: R-049
Status: accepted

## L-057 Probability clamp test never reaches a bound

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Make test_probability_clamped_to_bounds use inputs that hit 0.02 and 0.95.
Why: Only the pinned seeded-sequence hash notices a removed clamp, and regenerating that hash would accept it.
Basis: ACTUAL
Evidence: With either bound removed, on a scratch copy at 43fabb6 the full suite failed only the pinned-sequence test.
Traces: R-011
Status: accepted

## L-058 run_triage has no test

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Add a test that run_triage writes a baseline order, and an LLM order when a key is set, for each selected session.
Why: TC-006 and U-003 changed it and were checked only by one-off captures.
Basis: ACTUAL
Evidence: git grep run_triage -- tests finds only a docstring.
Traces: R-047
Status: accepted

## L-059 LLM failure reason is not in the SPEC

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: State in the SPEC that a failed LLM call is shown by make triage and in the finale reason, and test it.
Why: U-003 added the behavior and no requirement or test covers it.
Basis: ACTUAL
Evidence: No requirement in docs/KICKOFF/SPEC.md mentions it.
Traces: R-050, R-059, L-052
Status: accepted

## L-060 triage_session is 79 lines

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Split the repair retry out of triage_session.
Why: It is over the CL3 length and was not among the approved findings.
Basis: ACTUAL
Evidence: services/triage/llm.py at 43fabb6.
Traces: R-050
Status: accepted

## L-061 SPEC component list names removed code

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Drop the session.py re-exports, drive_honeypot and schema_drift_active components from SPEC.md.
Why: The trim removed that code.
Basis: ACTUAL
Evidence: The component entries remain at 43fabb6; git grep finds no drive_honeypot or schema_drift_active in services or tests.
Traces: R-013, R-018, R-020
Status: accepted

## L-062 R-068 lists no test evidence for the pathology report

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Add tests/test_simulator_pathology_check.py to R-068's evidence.
Why: The test was added during the trim and U-004 makes SPEC evidence the trace.
Basis: ACTUAL
Evidence: R-068 in docs/KICKOFF/SPEC.md has only code evidence.
Traces: R-068, L-039
Status: accepted

## L-063 README wording on the assistant endpoint

Date: 2026-12-14
Stage: trim
Type: PROPOSAL
What: Say that the honeypot answers /api/v1/assistant with 404, not that it 404s outside the console.
Why: The console does not serve that path either.
Basis: ACTUAL
Evidence: match_route('/api/v1/assistant') returns status 404, and services/console/app.py has no such route.
Traces: R-079
Status: accepted

## L-064 README updated for close-out

Date: 2026-12-14
Stage: close
Type: CHANGE
What: Added configuration, test and operational-limit sections and a setup note; corrected the make transform comment and the assistant-endpoint 404 wording.
Why: The close-out rules require these sections at T2 and require the README to match the code.
Basis: ACTUAL
Evidence: git diff of README.md; make transform, test, lint-sql, triage, eval, reconcile and coverage exit 0 on a scratch copy.
Traces: R-070, R-079, L-063
Status: active

## L-065 Close out with listed gaps

Date: 2026-12-14
Stage: close
Type: DECISION
What: The user closed out with R-005, R-043, R-044, R-061, R-062, R-063, R-076, R-077 and R-078 open, R-046, R-070, R-071, R-072 and R-079 verified by inspection, and R-068 partly verified.
Why: The unbuilt items wait for a separate session, and the trim adds no behaviour.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, Requirement coverage.
Traces: R-005, R-043, R-044, R-046, R-061, R-062, R-063, R-068, R-070, R-071, R-072, R-076, R-077, R-078, R-079
Status: active

## L-066 SPEC 1.0 closed out

Date: 2026-12-14
Stage: close
Type: CLOSE
What: Closed out SPEC 1.0 at T2 with 42 of 44 findings applied.
Why: Every finding has a result and the suite is green.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; pytest 394 passed, dbt build PASS=98, ruff and sqlfluff clean.
Traces: L-065
Status: superseded by L-099

## L-067 console, dagster and dev-up failed under cmd.exe

Date: 2026-12-14
Stage: close
Type: CHANGE
What: The console and dagster targets set their variables with make's export, and dev-up ignores a topic-create failure with make's - prefix.
Why: With no sh on PATH make runs recipes in cmd.exe, which rejects VAR=x command, /dev/null and true. The close-out runs used Git Bash, so they did not show it.
Basis: ACTUAL
Evidence: The user's make console and make dagster errors, reproduced from PowerShell; make -n console dagster dev-up exits 0 there.
Traces: R-063, R-069
Status: active

## L-068 dev-reset and fmt work under cmd.exe

Date: 2026-12-14
Stage: close
Type: CHANGE
What: dev-reset deletes through services/consumer/dev_reset.py in place of find and rm, and fmt ignores a sqlfluff failure with make's - prefix.
Why: Under cmd.exe dev-reset removed the Docker volumes and then failed at find, and fmt ran a command named true that does not exist.
Basis: ACTUAL
Evidence: tests/test_consumer_dev_reset.py; old and new deletes left identical fake trees; pytest 396 passed; make fmt exits 0 from PowerShell on a scratch copy.
Traces: R-069, L-067
Status: active

## L-069 Private details removed from the log history

Date: 2026-12-15
Stage: close
Type: CHANGE
What: Removed private details from the two history sections; no log entry changed.
Why: The repository is public and the user asked for the docs to be scrubbed.
Basis: ACTUAL
Evidence: git diff of this file; a scan of the tracked Batcave_IDS files finds no local path, private address, email or key shape.
Traces: L-003
Status: active

## L-070 FU-001 README Track C and Airflow drift note closed

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Closed FU-001 without editing README.md, leaving the Track C and Airflow mentions as written.
Why: The user confirmed Track C and Airflow remain planned and not built, matching README.md and SPEC.md's non-goal wording.
Basis: ACTUAL
Evidence: User instruction of 2026-12-15; README.md:69-70,480-488; docs/KICKOFF/SPEC.md:756; docs/followup/FOLLOWUP-PLAN.md (FU-001).
Traces: R-079, L-064
Status: active

## L-071 FU-002 live-stack and console finale verification recorded

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Recorded that make dev-up (rebuilding the honeypot image) and a live console finale ran successfully after merging trim/2026-12-14.
Why: Closes the post-close-out operational verification question (FU-002) with no code changes required.
Basis: ACTUAL
Evidence: User instruction of 2026-12-15; docs/followup/FOLLOWUP-PLAN.md (FU-002); services/honeypot/Dockerfile:11.
Traces: R-069, R-059
Status: active

## L-072 FU-003..FU-006 SPEC updated to v1.1

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.0 to 1.1, removing three deleted trim components (L-061), adding test evidence to R-068 (L-062), and promoting fct_stage_progression (R-037) and Kafka error-message skipping (R-024).
Why: Aligns SPEC.md with the trimmed codebase and promotes two existing evidenced behaviors approved in follow-up.
Basis: ACTUAL
Evidence: Commit 230948d; user approval of 2026-12-15.
Traces: R-013, R-018, R-020, R-024, R-037, R-068, L-061, L-062
Status: active

## L-073 FU-007 local CLAUDE.md pytest count updated

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Updated CURRENT POSITION in local gitignored CLAUDE.md from pytest 403 to post-trim pytest 396 and dbt build 98/98.
Why: Removes stale pre-trim test counts from the local working context.
Basis: ACTUAL
Evidence: CLAUDE.md:17-20 (gitignored, local-only); user approval of 2026-12-15.
Traces: R-079, L-068
Status: active

## L-074 FU-009 triage_session repair retry split out

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Extracted _repair_parse and _failed_result from triage_session in services/triage/llm.py without changing observable behavior.
Why: Brings triage_session under the CL3 function-length and nesting limits.
Basis: ACTUAL
Evidence: Commit 52f2bed, +49/-27 source lines; pytest 396 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-052, L-060
Status: active

## L-075 FU-010 SPEC v1.2 tightens R-011 clamp verification

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.1 to 1.2 so R-011 verification requires inputs hitting both the 0.02 floor and 0.95 ceiling.
Why: Anchors the FU-010 small_fix test strengthening in SPEC.md before editing tests.
Basis: ACTUAL
Evidence: Commit 25536d0; user approval of 2026-12-15.
Traces: R-011, L-057
Status: active

## L-076 FU-010 both probability clamp bounds exercised in tests

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Parametrized test_probability_clamped_to_bounds in tests/test_simulator_probability.py with catalog inputs hitting 0.02 and 0.95.
Why: Previously only an interior value was tested, so removing either clamp would not fail that test.
Basis: ACTUAL
Evidence: Commit 25536d0, +23/-6 test lines; pytest 397 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-011, L-057, L-075
Status: active

## L-077 FU-011 SPEC v1.3 covers all six baseline hard rules

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.2 to 1.3, expanding R-049 verification and evidence to all six baseline hard discriminators.
Why: Anchors the FU-011 small_fix test additions in SPEC.md.
Basis: ACTUAL
Evidence: Commit 2693ddb; user approval of 2026-12-15.
Traces: R-049, L-056
Status: active

## L-078 FU-011 Poison Ivy, Scarecrow, and Ra's al Ghul hard rules tested

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added positive and negative threshold cases for Poison Ivy, Scarecrow, and Ra's al Ghul to tests/test_triage_baseline.py.
Why: Closes the untested gap across half of HARD_DISCRIMINATORS.
Basis: ACTUAL
Evidence: Commit 2693ddb, +8 test lines; pytest 405 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-049, L-056, L-077
Status: active

## L-079 FU-012 SPEC v1.4 resolves R-061 line 9 shutdown wording

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.3 to 1.4, updated R-061 verification for line 9's shutdown text, and removed R-061 from to_build.
Why: Anchors the FU-012 counterstrike readout fix in SPEC.md.
Basis: ACTUAL
Evidence: Commit c72a77d; user approval of 2026-12-15.
Traces: R-061, L-008
Status: active

## L-080 FU-012 counterstrike line 9 reworded to system shutdown

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Changed line 9 (T1529) in services/console/counterstrike.py and docs/08-interactive-experience.md to "SYSTEM SHUTDOWN IN 00:00:05 ..." and pinned lines 8 and 9 in tests/test_console_counterstrike.py.
Why: Line 9 previously described media capture while carrying shutdown technique T1529.
Basis: ACTUAL
Evidence: Commit c72a77d, +1/-1 source, +6/-1 tests; pytest 405 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-061, L-008, L-079
Status: active

## L-081 FU-013 SPEC v1.5 requires zero-initialized pathology counts

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.4 to 1.5, amending R-068 so pathology-check lists all twelve counts even at zero and fails when any is absent.
Why: Anchors the FU-013 pathology_check fix in SPEC.md.
Basis: ACTUAL
Evidence: Commit e6b9e1c; user approval of 2026-12-15.
Traces: R-068, L-055
Status: active

## L-082 FU-013 all 12 pathology counts initialized at zero

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Pre-populated all twelve pathology labels at 0 in services/simulator/pathology_check.py and added a 12-case missing-pathology test in tests/test_simulator_pathology_check.py.
Why: Six pathology keys were omitted when absent, allowing report() to return True with a missing pathology.
Basis: ACTUAL
Evidence: Commit e6b9e1c, +9/-1 source, +37/-37 tests; pytest 417 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-068, L-055, L-081
Status: active

## L-083 FU-014 SPEC v1.6 tightens R-047 batch triage verification

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.5 to 1.6 with observable Given/When/Then verification for run_triage.
Why: Anchors the FU-014 batch triage orchestration tests in SPEC.md.
Basis: ACTUAL
Evidence: Commit d08e2d4; user approval of 2026-12-15.
Traces: R-047, L-058
Status: active

## L-084 FU-014 observable tests added for run_triage

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added a table-driven run_triage test in tests/test_triage_store.py covering baseline-only and keyed LLM runs, snapshot creation, and skipping reference and below-threshold sessions.
Why: run_triage previously had no dedicated test despite orchestrating selection, baseline, and LLM order writes.
Basis: ACTUAL
Evidence: Commit d08e2d4, +140 test lines; pytest 419 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-047, L-058, L-083
Status: active

## L-085 FU-015 SPEC v1.7 specifies visible LLM failure reasons

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.6 to 1.7, adding U-003 visible LLM failure reporting to R-047 and R-059.
Why: Documents existing shipped U-003 behavior in SPEC.md and anchors its regression tests.
Basis: ACTUAL
Evidence: Commit 2db4a40; user approval of 2026-12-15.
Traces: R-047, R-059, L-052, L-059
Status: active

## L-086 FU-015 observable tests added for LLM failure reporting

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added tests for run_triage error= status lines and console finale baseline-fallback reason in tests/test_triage_store.py, tests/test_triage_console_triage.py, and tests/test_console_finale.py.
Why: Ensures U-003's transport and parse failure visibility is verified automatically.
Basis: ACTUAL
Evidence: Commit 2db4a40, +98/-6 test lines; pytest 423 passed, dbt test 59/59, ruff clean; user approval of 2026-12-15.
Traces: R-047, R-059, L-052, L-059, L-085
Status: active

## L-087 FU-017 SPEC v1.8 anchors T2 acceptance tests for R-005, R-043, R-044, R-063

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.7 to 1.8, updated verification and evidence for R-005, R-043, R-044, and R-063, and removed all four from to_build.
Why: Anchors the FU-017 T2 acceptance tests in SPEC.md.
Basis: ACTUAL
Evidence: Commit 996a7a9; user approval of 2026-12-15.
Traces: R-005, R-043, R-044, R-063, L-007
Status: active

## L-088 FU-017 T2 acceptance tests added for R-005, R-043, R-044, R-063

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added tests for X-Forwarded-For gating (tests/test_honeypot_routing.py), exact 19-row mart_reconciliation parity (tests/test_dbt_reconciliation.py), analytic mart schema and range checks (transform/models/marts/schema.yml, transform/tests/assert_analytic_mart_bounds.sql), and Makefile console target overrides (tests/test_scaffolding.py).
Why: Closes the four T2 test gaps listed under execution_directives.to_build in L-007.
Basis: ACTUAL
Evidence: Commit 996a7a9, +223 test/schema lines (+0/-0 source); pytest 427 passed, dbt test 71/71, ruff and sqlfluff clean; user approval of 2026-12-15.
Traces: R-005, R-043, R-044, R-063, L-007, L-087
Status: active

## L-089 FU-018 SPEC v1.9 anchors R-078 README screenshot verification

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.8 to 1.9, tightened R-078 verification, added test evidence in tests/test_scaffolding.py, and removed R-078 from to_build.
Why: Anchors the FU-018 README screenshot additions and image-existence test in SPEC.md.
Basis: ACTUAL
Evidence: Commit 789fb4b; user approval of 2026-12-15.
Traces: R-078, L-006
Status: active

## L-090 FU-018 README screenshots committed and R-078 image test added

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Committed live-captured docs/images/dagster-lineage.png and docs/images/redpanda-lag.png and added test_readme_images_exist to tests/test_scaffolding.py.
Why: Satisfies R-078 so every relative image embedded in README.md exists as a non-empty committed file.
Basis: ACTUAL
Evidence: Commit 789fb4b, +15 test lines (+0/-0 source) and 2 PNGs; pytest 428 passed, dbt test 71/71, ruff clean; user approval of 2026-12-15.
Traces: R-078, L-006, L-089
Status: active

## L-091 FU-008 broken README screenshot embeds resolved

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Closed the FU-008 doc-drift item for missing README screenshots with no edits to README.md.
Why: Commit 789fb4b added both embedded PNGs referenced at README.md:332,343 per the user's 2026-12-15 decision.
Basis: ACTUAL
Evidence: Commit 789fb4b, README.md:332,343, and tests/test_scaffolding.py:test_readme_images_exist; user instruction of 2026-12-15.
Traces: R-078, L-090
Status: active

## L-092 Remove obsolete screenshot capture instructions from README.md

Date: 2026-12-15
Stage: build
Type: PROPOSAL
What: Remove or trim the italicized _Capture instructions:_ paragraphs beneath the Dagster and Redpanda screenshots in README.md.
Why: Both screenshots are now committed, so inline capture instructions read as leftover TODO notes.
Basis: ACTUAL
Evidence: README.md:334-339,345-355 still carry _Capture instructions:_ after commit 789fb4b landed both PNGs.
Traces: R-078, L-090
Status: accepted

## L-093 FU-016 SPEC v1.10 resolves R-076 evicted console session handling

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.9 to 1.10, updated R-076 verification and evidence (including evicted batbot_pending precedence over R-019), and removed R-076 from to_build.
Why: Anchors the FU-016 console eviction fix in SPEC.md.
Basis: ACTUAL
Evidence: Commit d589dda; user approval of 2026-12-15.
Traces: R-076, L-004
Status: active

## L-094 FU-016 evicted unfinished console sessions finish as stalled

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added optional run_outcome override to StageMachine.finish() (services/simulator/machine.py), updated SessionRegistry._enforce_cap() (services/console/state.py) to finish evicted unfinished sessions as stalled without starting a finale and retain released state, updated README.md:457-459, and added eviction tests in tests/test_console_api.py.
Why: Prevents the 20-session console cap from silently dropping unfinished runs without an attack_run event or released state.
Basis: ACTUAL
Evidence: Commit d589dda, +19/-15 source, +62/-9 tests; pytest 429 passed, dbt test 71/71, ruff clean; user approval of 2026-12-15.
Traces: R-076, L-004, L-093
Status: active

## L-095 FU-019 SPEC v1.11 anchors make e2e and browser checklist (R-077, R-062)

Date: 2026-12-15
Stage: design
Type: PLAN_CHANGE
What: Bumped docs/KICKOFF/SPEC.md from 1.10 to 1.11, added docs/exercises.md and tests/test_e2e.py evidence to R-062 and R-077, added services/e2e.py to components, and removed R-077 from to_build.
Why: Anchors the FU-019 smoke runner and manual browser checklist in SPEC.md after the user chose to build R-077 rather than defer it to 2a.
Basis: ACTUAL
Evidence: Commit 7ea7799; user override and approval of 2026-12-15.
Traces: R-077, R-062, L-005
Status: active

## L-096 FU-019 make e2e smoke runner, browser checklist, and tests added

Date: 2026-12-15
Stage: build
Type: CHANGE
What: Added services/e2e.py and Makefile target e2e driving the zero-key headless pipeline and full console API run to terminal finale ready, appended the manual browser checklist to docs/exercises.md, and added observable tests in tests/test_e2e.py.
Why: Closes R-077 and R-062 verification in the repository under T2 rules.
Basis: ACTUAL
Evidence: Commit 7ea7799, +195 source, +102 tests; pytest 433 passed, CI sample dbt build PASS=110, ruff clean; user override and approval of 2026-12-15.
Traces: R-077, R-062, L-005, L-095
Status: active

## L-097 R-068 live harness targets verified

Date: 2026-12-15
Stage: close
Type: CHANGE
What: Recorded live-stack verification of R-068 harness targets (`make pathology-check`, `make separability`, `make feature-crosscheck`, `make transform`).
Why: Closes the remaining partial verification gap on R-068 before Stage 6 close-out.
Basis: ACTUAL
Evidence: User execution of 2026-12-15 (all three harness targets succeeded; local make transform hit assert_probability_calibration on audio_capture due to 2.62x repeated fixed-seed draws in local data/raw/, while clean sample dbt build passed 110/110).
Traces: R-068, R-041
Status: active

## L-098 L-092 obsolete screenshot capture instructions removed from README.md

Date: 2026-12-15
Stage: close
Type: CHANGE
What: Removed the two italicized _Capture instructions:_ paragraphs beneath docs/images/dagster-lineage.png and docs/images/redpanda-lag.png at README.md:334-339,345-355.
Why: Both live screenshots are committed (789fb4b), so leftover capture instructions cluttered the public README.
Basis: ACTUAL
Evidence: Stage 6 close-out diff of README.md; tests/test_scaffolding.py:test_readme_images_exist; user approval of 2026-12-15.
Traces: R-078, L-092
Status: active

## L-099 Stage 6 follow-up closed out (SPEC 1.11)

Date: 2026-12-15
Stage: close
Type: CLOSE
What: Stage 6 follow-up closed out (19 applied, 0 rejected, 0 routed to 2a, 0 deferred of 19 in FOLLOWUP-PLAN.md, plus L-092 applied) at SPEC version 1.11.
Why: All 19 follow-up items and 79 active requirements are verified and closed with the suite green.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md, docs/followup/FOLLOWUP-PLAN.md; pytest 433 passed, CI committed-sample dbt build PASS=110 (4 seeds, 35 models, 71 tests), ruff check/format and sqlfluff clean.
Traces: L-066, L-098
Status: active
