# The Jive Repo

![Jive Repo Banner](banner.jpg)

**Jong Lee ("Jive Jong")**: Solutions Architect / AI Engineer / Data Engineer / Software Engineer | 30+ years in IT | Northern Virginia

This is the public, working portfolio behind my resume: production-style software engineering, applied AI/LLM engineering, data engineering, MLOps, and technical architecture, with the reasoning behind each decision written up alongside the code. If you found this from LinkedIn or Translation Layer, this is home base. **Recruiters and hiring tools:** see [Skills](#skills) below for a structured breakdown, and [Contact](#contact) to reach me directly.

---

## Architectural Through-Line

This portfolio is organized around architectural judgment, not a technology inventory. The projects show how I create new solutions, modernize existing technology estates without replacing what already works, make cost and other nonfunctional requirements (NFRs) design inputs, and put explicit boundaries around probabilistic systems. The recurring choices are concrete:

- Modernize before replacing - from Java and .NET systems to database scripts and browser-native UI.
- Keep consequential decisions behind deterministic, auditable rules while AI interprets, summarizes, or proposes.
- Treat reliability, security, cost, latency, portability, and operational complexity as first-class constraints.
- Enforce governance structurally through lineage tests, schemas, state machines, and code-owned guardrails.
- Design streaming and distributed systems for duplication, delay, reordering, malformed input, and partial failure.
- Use the smallest technology surface that meets the requirements, and require metered or probabilistic components to justify their value.

For a cross-portfolio view of those decisions, see the [Portfolio Architecture](./ARCHITECTURE.md).

## What's Here

### [`/SpringfieldTalentPipeline`](./SpringfieldTalentPipeline)

A Spring Boot REST API modeling a full recruiting pipeline (ATS): sourcing, ranked matching, stage tracking, AI candidate scoring, structured mock interviews, and salary offers, backed by Simpsons character data instead of real candidate PII. Java 21, Postgres full-text search, a Spring Statemachine that actually enforces its transition table, LLM output parsed against a JSON schema rather than scraped from prose, and offer accept/decline decided arithmetically against BLS national wage data. A React front end demonstrates the whole flow end to end, verified by driving a real browser rather than assuming a build implies a working page. Built in phases against real infrastructure, including the live source API, real Postgres, and real model calls, with the places those systems contradicted the design written up alongside the code they explain. See the [project README](./SpringfieldTalentPipeline/README.md).

### [`/SuperHeroOps`](./SuperHeroOps)

A Blazor Server app pairing real Chicago Police Department crime data with a seeded, fictional superhero roster in a synthetic "intervention" model. Deploy a hero to a neighborhood to see a deterministic, illustrative projected effect per real crime category, followed by an LLM-generated report per hero. C# only, .NET 10, EF Core over Postgres, Groq for structured-JSON report generation with a disclaimer injected by code rather than left to the model. The crime pull is bounded to a trailing 90-day window via Socrata's `$where` filter rather than the multi-million-row full table; the hero roster is a build-time snapshot from SuperheroAPI, with the ingestion script checked in and re-runnable rather than treated as a one-off. The UI marks the exact point where real data ends and the fictional scoring model begins with an explicit banner, not just a code comment. See the [project README](./SuperHeroOps/README.md).

### [`/Chord_Chart_Manager`](./Chord_Chart_Manager)

A local, searchable chord-chart manager for live performance, combining a Python document-import pipeline with a React/Vite progressive web app, Express API, and PostgreSQL. It supports chart editing and transposition, setlists with gig-specific song settings and notes, and IndexedDB-backed offline work that syncs safely when a connection returns. Docker Compose runs the complete local application; cloud and Kubernetes deployment remain documented future work. See the [project README](./Chord_Chart_Manager/README.md).

### [`/Batcave_IDS`](./Batcave_IDS)

A local, streaming intrusion-detection pipeline: a simulated five-stage attack lands telemetry through Kafka (Redpanda) into a partitioned Parquet lakehouse, transformed with dbt on DuckDB and orchestrated by Dagster, with data-quality handling for ten deliberately injected pathologies (duplicates, late/out-of-order events, malformed JSON, schema drift, and clock skew). An LLM analyst then reconstructs attacker identity and MITRE ATT&CK techniques from sensor data alone. A dbt-lineage-level test prevents ground-truth leakage, and evaluation against a rule-based baseline reports attribution and technique-recall metrics by detection-observability tier. Runs entirely locally on Docker; no cloud account required. See the [Batcave_IDS README](./Batcave_IDS/README.md).

### [`/Force_Balance_Pipeline`](./Force_Balance_Pipeline)

A streaming ETL system that detects disturbances in the Force, built to show that its data survives edge, bridge and cloud outages with no gaps and no loss. A simulated Raspberry Pi probe sweeps 60 Star Wars planets every 15 minutes over MQTT (a SQLite store-and-forward buffer covers a dropped link), a desktop collector bridge lands NDJSON through the Databricks Files API, and Auto Loader and dbt build bronze, silver and gold layers on Unity Catalog: rolling 90-day baselines, deterministic signature classification, and 121 dbt tests plus 81 unit tests. A tool-calling Yoda agent (Gemini function calling) proposes what to do about each incident, but only behind a code-enforced constraint layer that rejects an illegal party with every reason that applies; a human gets the first look, and a local React dashboard over a Postgres copy offers a manual deploy through the identical constraint code. **Verified, not just built:** after a 13-day Databricks Free Edition stop, every day held 96 scans and 5,760 events with 0 duplicates and no scan gap over 15 minutes; the first live manual deploy rejected a bad party with two reasons and wrote nothing, then accepted the next as one audited `decided_by = 'user'` row. It is engineered for Free Edition limits (Job 1 every 2 hours, a poll gate that makes an idle agent cycle cost 0 warehouse statements, an 80-statement cap per publish) and watched by five external dead-man's-switch checks. Phase 8 added a one-way public mirror with a history-scan rule, six-job CI with no secrets, dbt docs on GitHub Pages, and `make demo`, which takes a clean clone to a working dashboard with no cloud account. About 2,500 tests across Python, Node and Pester, each new one mutation-checked. See the [project README](./Force_Balance_Pipeline/README.md), its [dbt docs](https://jivejong.github.io/Force_Balance_Pipeline/) and the [engineering log](./Force_Balance_Pipeline/docs/ENGINEERING-LOG.md).

### [`/Agentic_AI`](./Agentic_AI)

Fourteen independent applications, each isolating one agentic pattern and defaulting to Gemini `gemini-3.1-flash-lite`. The Streamlit apps keep keys in local Streamlit Secrets with deliberate user-triggered inference, and most of the web apps use a local `.env`; Code Matrix, Agentic MIDI Band, and GI Joe Poker run without an API key. See the [Agentic_AI README](./Agentic_AI/README.md).

- **[`Agentic_Adversarial`](./Agentic_AI/Agentic_Adversarial) (Agentic Adversarial):** a Bart, Marge, and rogue Homer snack negotiation over configurable household nutrition rules, using Chroma-backed nutrition retrieval with grounded and model-knowledge fallbacks. Streamlit, with a demo access gate. See the [app README](./Agentic_AI/Agentic_Adversarial/README.md).
- **[`Agentic_Approval`](./Agentic_AI/Agentic_Approval) (Agentic Approval):** a recorded idea is transcribed by Gemini, scored, and routed through an explicit Bundy-household escalation state machine, with Edge TTS and OpenTelemetry traces. Streamlit, with a demo access gate. See the [app README](./Agentic_AI/Agentic_Approval/README.md).
- **[`Agentic_MIDI_Band`](./Agentic_AI/Agentic_MIDI_Band) (Agentic MIDI Band):** Drums, Bass, and Keys agents share a 4-bar blackboard (Keys and Drums in parallel, then Bass) over FastAPI and SSE. A bandleader can steer the next phrase, phrases swap atomically on Bar 1 Step 0 in a Web Audio tracker with optional Web MIDI output, and a built-in starter groove plays with no model calls. See the [app README](./Agentic_AI/Agentic_MIDI_Band/README.md).
- **[`Agentic_Collaborative`](./Agentic_AI/Agentic_Collaborative) (Agentic Collaborative):** a TMNT team turns an uploaded or camera image into a verified poem, narration, and mood-matched local music. Streamlit, with a demo access gate. See the [app README](./Agentic_AI/Agentic_Collaborative/README.md).
- **[`Cheers_Jasmine_Dragon`](./Agentic_AI/Cheers_Jasmine_Dragon) (Cheers & The Jasmine Dragon):** a persistent-memory showcase that keeps an always-injected semantic profile apart from embedding-retrieved episodic memories. Each memory records the host who witnessed it, so a new host recalls it as a coworker handoff note, and a decoupled post-turn memory curator and a live memory inspector complete the loop. Streamlit with SQLite. See the [app README](./Agentic_AI/Cheers_Jasmine_Dragon/README.md).
- **[`Data_Maker`](./Agentic_AI/Data_Maker) (Canonical Data Maker):** a CLI and localhost web pipeline where Stan Lee generates synthetic single-table CSV datasets, deterministic local schema checks drop malformed rows, Comic Book Guy judges realism with adaptive sampling and one repair attempt per rejected row, and Mr. Burns reports token spend. See the [app README](./Agentic_AI/Data_Maker/README.md).
- **[`Code_Matrix`](./Agentic_AI/Code_Matrix) (Code Matrix):** a code review arcade game spanning 34 languages, in which falling snippets are rejected as bugs or approved for production. Gemini generates them in schema-validated batches; a batch that fails validation is requested once more and then replaced from an offline bank, so the game also runs without an API key. A per-session batch limit, optional access code, and on-screen cost estimate keep spending bounded. Streamlit. See the [app README](./Agentic_AI/Code_Matrix/README.md).
- **[`CringeMaxxing`](./Agentic_AI/CringeMaxxing) (CringeMaxxing):** two clashing Gen-Z personas translate a parent's everyday phrase and argue for one or two bounded rounds, optionally voiced in a single two-speaker Gemini TTS call, then are forced into a schema-validated "Dad Script" with an Aura Loss score and per-step latency and token telemetry. Streamlit. See the [app README](./Agentic_AI/CringeMaxxing/README.md).
- **[`GI_Joe_Poker`](./Agentic_AI/GI_Joe_Poker) (GI Joe Poker):** a four-seat Texas Hold'em and 5-Card Draw table over FastAPI and SSE, where a deterministic dealer engine owns the rules and isolated AI personas only choose among legal actions. It offers Play and Spectate modes, cross-hand opponent reads, an unlockable Custom Table Forge, a per-table call cap, and a zero-LLM heuristic fallback. See the [app README](./Agentic_AI/GI_Joe_Poker/README.md).
- **[`No_Cap`](./Agentic_AI/No_Cap) (No Cap):** a compact structured-output classifier in which a cultural-linguist prompt returns a constrained `bussin` / `mid` / `unc` verdict on slang. Streamlit, with a demo access gate. See the [app README](./Agentic_AI/No_Cap/README.md).
- **[`Rap_Battle`](./Agentic_AI/Rap_Battle) (Rap Battle):** an East Coast vs. West Coast cypher over FastAPI, SSE, and the Web Audio API, with agent-controlled beats and lighting, Gemini TTS (`gemini-3.8-flash-lite-tts`, plus a Mock TTS mode), parallel Heat Index moderation with mid-verse mic-cut circuit breakers, and post-battle judging. See the [app README](./Agentic_AI/Rap_Battle/README.md).
- **[`South_Park_Debate`](./Agentic_AI/South_Park_Debate) (South Park Town Hall Debate):** configurable character debates coordinated through persona prompts, independent judges, call-budget checks, and a live telemetry panel. Streamlit, with a demo access gate. See the [app README](./Agentic_AI/South_Park_Debate/README.md).
- **[`Sunday_Service`](./Agentic_AI/Sunday_Service) (Sunday Service):** a closed-loop affective sermon over FastAPI, SSE, and the Web Audio API. A Preacher adapts live Gemini TTS delivery and agent-called organ cues to a hidden-mood Congregation, whose closed-catalog body-language and dual-voice callout tools drive substance-gated Heat Index thresholds (`quenched` benediction or `shout` eruption) and a post-service backstory reveal. See the [app README](./Agentic_AI/Sunday_Service/README.md).
- **[`WWE_Hallmark`](./Agentic_AI/WWE_Hallmark) (WWE Hallmark):** an explicit multi-hop tool-calling loop in which a Gemini agent searches a cached WWE.com roster index, scrapes the chosen Superstars' kayfabe bios and portraits from domain-validated profile pages, and writes a three-act Hallmark movie pitch that grounds a 16:9 poster from `gemini-nano-banana-2.1`. Automatic function calling is disabled (up to six hops) so each hop's tokens, latency, and cost are visible, and a failed profile fetch is reported rather than invented. Streamlit. See the [app README](./Agentic_AI/WWE_Hallmark/README.md).

### [`/TNG_Subspace_Ledger`](./TNG_Subspace_Ledger)

A Star Trek: The Next Generation themed polyglot backend and analytics system. Six independent faction services written in Python, C#, Java, Go, TypeScript, and Rust implement one identical eight-route transactional HTTP contract over PostgreSQL 17, verified by a single shared black-box harness. Each service validates strictly at its language boundary and returns RFC 9457 Problem Details, enforces optimistic locking through version-checked updates and deletes, replays transactional idempotency keys behind a PostgreSQL advisory lock, and writes an immutable audit row in the same transaction as every committed mutation. Gemini 3.1 Flash-Lite is called over direct HTTPS REST with no SDK, a strict response schema and a hard output-token ceiling, and doomed requests are rejected before any tokens are spent. An operator-triggered "Borg" router then loads incremental changes and delete tombstones into BigQuery through a free batch load and a single `MERGE`, feeding Gold views and a zero-build single-file operations console and dashboard. Docker Compose runs the whole stack locally. See the [project README](./TNG_Subspace_Ledger/README.md).

### [`/ChuckNorrisVsTheWorld`](./ChuckNorrisVsTheWorld)

An analytics dashboard for the mythic Chuck Norris, written in C# on .NET 10 as a Blazor Interactive Server app plus a small CLI. Submit an opponent and the app retrieves before it generates: an exact normalized-name match first, then cosine similarity over stored Gemini embeddings (a 0.68 threshold chosen in a documented spike), and only on a miss does it look up api.chucknorris.io or have Gemini write a schema-constrained defeat record. Every generated record passes a schema check and a forbidden-word check that enforces the one rule, Chuck never loses, and a bad record is rejected rather than repaired. SQLite through raw SQL holds records, embeddings and the aggregations behind the profile and three SVG charts, which update live without JavaScript. A `rebuild` command rewrites the lore only if it preserves every Reference ID the current lore cites. Built spec-first, with requirement-tagged tests and an engineering log. The "Little Chuck" small-language-model training pipeline is documented as planned, not built. See the [project README](./ChuckNorrisVsTheWorld/README.md).

### [`/WorstPlanEver`](./WorstPlanEver)

A command-line Terraform static-analysis orchestrator and audit report generator, built twice from one specification: in C# (.NET 11), as the familiar baseline, and in Go, as a hands-on way to learn Go by comparing how each ecosystem handles CLI parsing, subprocess concurrency, serialization, embedded assets, error handling and offline testing on the same problem. It runs `tflint` and `trivy` in parallel, normalizes and deduplicates their SARIF 2.1.0 findings with numbered HCL source snippets, and exits with a severity-gated status code (`0` pass, `1` threshold breached, `2` fatal error). An optional Gemini-written audit report in a Comic Book Guy persona is bound to an XML output contract and a shared artifact-only critique guardrail, and both builds embed the same prompts and run against the same example Terraform fixtures. See the [project README](./WorstPlanEver/README.md).

### [`/Data_Engineering`](./Data_Engineering)

Databricks portfolio notebooks demonstrating production-relevant data engineering and LLM-orchestration patterns: medallion architecture (Bronze/Silver/Gold), strict deterministic-versus-LLM separation, resilient API design (backoff/jitter and concurrency caps), and retrieval pipelines. Each is wrapped in a pop-culture theme that is cosmetic to the underlying engineering: a full LLM-as-judge complaint-triage pipeline (Gringotts), a PDF-to-semantic-search RAG pipeline (Spinal Tap), an EAV-to-dimensional urban-triage scoring model with multi-agent synthesis (Wayne-Stark), a deterministic-pre-filter-then-LLM threat analysis with geospatial output (K.A.R.E.N.), and a dependency-free Zork rebuild as a state-machine counterpoint. See the [Data_Engineering README](./Data_Engineering/README.md).

### [`/Websites`](./Websites)

Fifteen standalone static sites, each in its own folder with no backend, demonstrating the smallest viable toolset for each experience rather than defaulting to a framework. This includes Console of Cringe, a launcher for a collection of satirical arcade games. See the [Websites README](./Websites/README.md).

- **[`console_of_cringe`](./Websites/console_of_cringe) (Console of Cringe):** a retro arcade launcher for satirical games about AI agents, software teams, and hiring. Each cabinet is a standalone browser page with its own controls and game loop. See the [launcher README](./Websites/console_of_cringe/README.md).
- **[`psychedelic_shack`](./Websites/psychedelic_shack) (Psychedelic Shack):** a full-screen visual synthesizer with nine generative modes, including fractals, WebGL fluid effects, lasers, and closed-eye visuals, with audio-reactive input. See the [site README](./Websites/psychedelic_shack/readme.md).
- **[`theremin`](./Websites/theremin) (Virtual Theremin):** a browser instrument controlled by mouse or touch, with selectable waveforms, scales, vibrato, delay, reverb, and a live oscilloscope. See the [site README](./Websites/theremin/readme.md).

- **[`vintage_bbs`](./Websites/vintage_bbs) (Buffer Overflow BBS):** an interactive portfolio presented as a late-1980s bulletin board system. The complete experience, including a modem handshake, C64-inspired boot sequence, keyboard and mouse navigation, puzzle gate, demoscene-style intro, synthesized audio, Pine-inspired contact screen, and in-page arcade, is built in plain HTML, CSS, and JavaScript. See the [site README](./Websites/vintage_bbs/README.md).
- **[`phreak_lab`](./Websites/phreak_lab) (PHREAK-85):** a single-file simulation of a 1980s CRT broadcast and a 1970s analog central-office switch. A glitching Max Headroom-style host connects in-band phone-network signaling to modern prompt injection, beside working Blue (MF), Red (coin tone), and Silver (DTMF/AUTOVON) boxes with a live oscilloscope, all built on vanilla Canvas, Web Audio, and Web Speech with a Web Audio fallback voice for browsers that block speech. See the [site README](./Websites/phreak_lab/readme.md).
- **[`rejection_letter`](./Websites/rejection_letter) (GhostedIn):** a satirical, fully client-side rejection-letter generator for job seekers with five flattery archetypes, copy-to-clipboard, and PNG export. It loads Tailwind CSS, html2canvas, confetti, and fonts from external CDNs. See the [site README](./Websites/rejection_letter/readme.md).
- **[`vintage_editor`](./Websites/vintage_editor) (Retro Notepad):** a plain-text editor with eleven 1980s computer skins, built on vanilla ES modules with no runtime dependencies. It opens and saves files through the File System Access API where supported, recovers unsaved text from `localStorage`, and works offline as an installable PWA through a hand-written service worker. See the [site README](./Websites/vintage_editor/README.md).
- **[`war_games`](./Websites/war_games) (JOSHUA-83):** a Cold War terminal simulator that pairs a verb-noun text adventure with a WOPR strategic defense simulation, using deterministic symbolic logic, SVG vector maps, procedural Web Audio, and an exhaustive minimax tic-tac-toe finale. See the [site README](./Websites/war_games/README.md).
- **[`bluetooth_keytar`](./Websites/bluetooth_keytar) (Bluetooth Keytar):** a single-file Web Audio synthesizer that turns a wireless keyboard and touchpad into Stradella accordion bass and chords, a keytar lead, and an Omnichord-style strumplate, with loadable patches and audio samples. See the [site README](./Websites/bluetooth_keytar/readme.md).
- **[`eliza_eras`](./Websites/eliza_eras) (ELIZA // Through the Eras):** a reworking of the 1966 psychotherapist chatbot with no model behind it: one pattern-matching engine, swappable rulebooks and skins for four eras, and a live inspector showing how each reply was chosen. See the [site README](./Websites/eliza_eras/readme.md).
- **[`multi_oracle`](./Websites/multi_oracle) (Ren and Stimpy's Multi Oracle System):** a fortune booth with seven oracles (Magic 8 Ball, Runes, I Ching, Tarot, Astrology, Tea Leaves, and Crystal Ball) behind one plug-in contract, so adding an oracle means writing one module. All chance flows through an injectable `crypto.getRandomValues` generator, which lets `node --test` replay any reading, and the Astrology oracle falls back to built-in readings when its daily-horoscope service is unavailable. See the [site README](./Websites/multi_oracle/README.md).
- **[`movie_rental`](./Websites/movie_rental) (Blockbuster vs. Hollywood Video):** a split-screen 1945-2010 inventory lookup terminal that runs a complete ETL pipeline in the browser: two ~20,000-row CSV catalogs with mismatched schemas go through a hand-written RFC-4180 parser, normalization, and an O(N + M) `Map`-based hash join, with dirty data flagged rather than dropped and a live telemetry strip showing parse and join time. See the [site README](./Websites/movie_rental/README.md).
- **[`dataswamp_pitfall`](./Websites/dataswamp_pitfall) (The Data Swamps of Northwind):** a single-file, Atari 2600-style *Pitfall!* clone with 16 wrapping sectors and 12 treasures, on a 320x200 virtual canvas with procedural sprites, synthesized 8-bit sound, and a delta-time loop that clamps its step so a stalled tab cannot teleport the player. See the [site README](./Websites/dataswamp_pitfall/README.md).
- **[`magic_eye`](./Websites/magic_eye) (Mall Austereograms):** a 1995 mall-poster kiosk that generates single-image random-dot stereograms from scratch on Canvas, in one HTML file with no image files. A pure engine of seeded functions (no DOM, no clock, no `Math.random`) is separate from the UI, and the picture and texture live in the URL hash so any image can be shared by link. See the [site README](./Websites/magic_eye/README.md).
- **[`mist_flash`](./Websites/mist_flash) (Who Killed Flash):** a MYST-style browser game investigating six suspects in the death of Flash, being built spec-first and still in development. See the [spec](./Websites/mist_flash/SPEC.md) (contains puzzle solutions).

### [`/SQL_Fun`](./SQL_Fun)

ASCII art and small games written entirely in SQL: recursive CTEs rendering a circle, a Mandelbrot set, a sine wave, and fireworks, plus stateful Minesweeper and Battleship played through stored procedures, each implemented in both PostgreSQL and T-SQL. See the [SQL_Fun README](./SQL_Fun/README.md).

### [`/Shell_Scripts`](./Shell_Scripts)

Standalone operations scripts: Bash tooling for database CRUD across three engines, rolling backups, and prompt-injection scanning; PowerShell tooling for Windows duplicate-file/folder cleanup. See the [Shell_Scripts README](./Shell_Scripts/README.md).

### [`/Prompts`](./Prompts)

145 AI system prompts across 11 folders (plus 23 fidelity checklists across `thinking/` and `code-dojo/`, and `clean-code/`'s shared kernel and assembly tooling) organized around one principle: **AI should expand human thinking, not replace it.** Each family fights the same failure mode—the model quietly doing the cognitive work the human was supposed to do—with a different structural mechanism:

- **[`healthy-ai/`](./Prompts/healthy-ai/)** (9): guardrails against AI dependency, drift, and flatness — **Quick Bot** (enforces a turn limit), **Decision Bot** (strips decisions to 2–3 choices and forces a verdict), **Focus Bot** (anchors to a mission and parks tangents), **Critic Bot** (pressure-tests logic and facts without proposing fixes), **Voice Bot** (matches the user's writing sample), **Plain Bot** (rewrites to plain English calibrated by first-language background), **GenX Advisor** (points back to the user's own skills and network), **Accountability Bot** (narrows intention-to-execution gaps), and **Anonymous Bot** (stateless sandbox with no memory or profile).
- **[`thinking/`](./Prompts/thinking/)** (19 across 3 subfolders, each with a matching `checklists/` folder): tools that hold questions open rather than collapsing toward an answer:
  - [`outward/`](./Prompts/thinking/outward/) (5 + `checklists/`): multiplies perspectives on an external idea or plan without forcing convergence — **Board of Advisors / Council of Selves**, **FrameBot**, **PremortemBot**, **HorizonBot**, and **EraBot**.
  - [`inward/`](./Prompts/thinking/inward/) (8 + `checklists/`): surfaces personal patterns as hypotheses to confirm or correct — **Voice Finder**, **Cognitive Archaeology**, **Metaphor Excavation**, **Curiosity Cartography**, **Contradiction Mapping**, **Epistemic Tracing**, **Cognitive Bias Mapper**, and **Values Through Tradeoffs**.
  - [`process/`](./Prompts/thinking/process/) (6 + `checklists/`): holds to the real mechanics of named instructional models — **Socratic Circle**, **Think-Pair-Share**, **Cognitive Apprenticeship**, **Project-Based Learning**, **Inquiry-Based Learning**, and **Case-Based Learning**.
- **[`code-dojo/`](./Prompts/code-dojo/)** (8 — 4 practices × 2 editions — plus `checklists/`): Eastern pedagogical coding practices (**The Defense**, **The Mirror**, **The Forms**, and **The Watch**) split across [`chat/`](./Prompts/code-dojo/chat/) (4; reasons without executing, leaving the human as final checker) and [`code/`](./Prompts/code-dojo/code/) (4; runs inside Claude Code where the runtime/test runner is the authority), backed by 4 fidelity checklists in [`checklists/`](./Prompts/code-dojo/checklists/).
- **[`dev-workflow/`](./Prompts/dev-workflow/)** (6): single-build coding pipeline with a deliberate seam — **Design/Architect** (`01`) turns a request into one Spec Doc, **Coder** (`02`, blind to tests) and **Tester** (`03`, blind to code) implement and test independently so ambiguities surface as visible divergences, **Linter** (`04`) audits semantic issues beneath automated tools, **Reviewer** (`05`) inspects spec, code, and tests together with advisory gate verdicts, and **Documenter** (`06`) records what shipped and known gaps.
- **[`clean-code/`](./Prompts/clean-code/)** (11 stage prompts across 6 stages + `kernel.md`, `engineering-log-standard.md`, and `tools/`): full-lifecycle, file-backed anti-bloat pipeline enforcing rigor tiers (`T0`–`T2`), anti-bloat rules (`B1`–`B13`), and readability rules (`CL1`–`CL6`) — **Kickoff** (`01a`/`01b`), **Requirements** (`02a` interview, `02b` extractor, `02c` reconciler), **Design & Plan** (`03`, deletion-test minimal slices), **Build** (`04`, slice-by-slice with `[BLOAT CHECK]` and `[DRIFT CHECK]`), **Trim** (`05a` read-only review, `05b` approved-only deletion), and an optional **Follow-up** (`06a` read-only triage of open items, `06b` approved-only execution), assembled from `kernel.md` via [`tools/`](./Prompts/clean-code/tools/) (`assemble.py` and templates for stages `04`, `05a`, `05b`, `06a`, and `06b`).
- **[`training/`](./Prompts/training/)** (4): learning pipeline modeled on the ML lifecycle with typed handoffs and return edges — **Pre-training Partner** (maps transfer onto prior knowledge), **Training Partner** (preserves productive friction while logging shaky areas), **Post-training Partner** (builds spaced retrieval routing gaps back to pre), and **Project Partner** (coaches scaled builds without building for the user).
- **[`writing/`](./Prompts/writing/)** (7): two corrective editors (**Anti-LinkedIn Bot**, **Voice Finder Bot**) and five collaborative assistants (**Creative**, **Non-Fiction**, **Business**, **Technical**, **Synthesis**) sharing a Collaboration Discipline that keeps the writer in the chair.
- **[`job-search/`](./Prompts/job-search/)** (9): evidence-grounded portfolio and interview prompts that refuse to fabricate experience — **Repository README**, **Architecture Document**, **Engineering Log** (real-time, catch-up, and historical variants using `OBSERVED`/`INFERRED` labels), **AI Sourcing Simulator**, **Deflation Gauntlet** (three fictional examiners cross-examine your own architecture artifact at a chosen difficulty, with optional coaching lifelines and a candid post-mortem that patches your docs), **Interview Post-Mortem** (timestamp- and quote-anchored), and **Mental Mapper** (explains unfamiliar tech through known mechanisms and flags false friends).
- **[`geeky/`](./Prompts/geeky/)** (48 across 9 subfolders): borrowed-voice personas built by inverting each character's canonical flaw with shared mechanics (named flaw, break-character override, rationed persona, elicitation gate, anti-hallucination directives):
  - [`bat-prompts/`](./Prompts/geeky/bat-prompts/) (15): Alfred, Arkham Asylum, Batplanner, Catwoman, Conditioning, Detective, Joker, Lucius, Mr. Freeze, Oracle, Penguin, Poison Ivy, Ra's al Ghul, Riddler, Two-Face.
  - [`reasoning/`](./Prompts/geeky/reasoning/) (8): Comic Book Guy, Council, Dr. Who, Nexus, Picard vs. Kirk, Spock, Statler & Waldorf, WW Lasso.
  - [`work/`](./Prompts/geeky/work/) (5): Gandalf, Klingon, Leslie Knope, Optimus Prime, Princess Leia.
  - [`everyday/`](./Prompts/geeky/everyday/) (4): Dune, Moe Szyslak, Scrooge McDuck, TMNT Pizza.
  - [`inner-life/`](./Prompts/geeky/inner-life/) (4): Hulk, Kusanagi, Troi, Uncle Iroh.
  - [`growth/`](./Prompts/geeky/growth/) (4): Charles Xavier, Edna Krabappel, Marauder's Map, Yoda.
  - [`research/`](./Prompts/geeky/research/) (3): Ferengi, Rita Skeeter, Sarah Jane Smith.
  - [`comedy/`](./Prompts/geeky/comedy/) (3): Captain America, Cartman, Judge Dredd.
  - [`language/`](./Prompts/geeky/language/) (2): Bilbo, C-3PO.
- **[`health/`](./Prompts/health/)** (12 — 6 traditions × Assessor/Advisor pairs): stateful two-bot holistic architectures across **TCM**, **Ayurveda & Chakras**, **Galenic Medicine**, **Ilm al-Nafs**, **Ubuntu**, and **The Medicine Wheel**, where each Assessor creates a persistent XML constitutional "passport" and each Advisor reads acute symptoms against it without revising the baseline.
- **[`methodologies/`](./Prompts/methodologies/)** (12 across 3 packs, plus shared `persona-core` files): the Albertson & Knope Delivery Suite, a stateful, XML-chained prompt library for software-delivery governance in which the rules are deterministic and a by-the-book auditor persona, **Jeff Albertson (Comic Book Guy)** by default or **Leslie Knope** via `persona=`, enforces them with identical strictness (the Court Jester pattern). Each pack keeps its history in an XML ledger you maintain yourself, so later prompts cite exact dates and IDs instead of summarizing one meeting and forgetting it, and the roast targets the artifact, the process, and the math, never the person:
  - [`agile/`](./Prompts/methodologies/agile/) (4): **daily standup**, **sprint retro**, **sprint planning**, and a **deep-work shield**, built around carry-forward constraints that planning must respect.
  - [`kanban/`](./Prompts/methodologies/kanban/) (4): **board snapshot**, **flow review**, **replenishment gate**, and a **deep-work shield**, built around WIP limits and Little's Law.
  - [`waterfall/`](./Prompts/methodologies/waterfall/) (4): **status audit**, **change control**, **phase gate**, and a **deep-work shield**, built around signed baselines and the critical path.

The collection also documents how each constraint behaves across model families (RLHF-tuned, open-weight, reasoning) and tests for boundary integrity rather than eloquence. These are drafted prompts, not yet validated against real conversation transcripts at scale; the [prompts README](./Prompts/readme.md) states that status plainly, and [ARCHITECTURE.md](./ARCHITECTURE.md#8-the-same-law-applied-to-the-human-in-the-loop) explains the design.

### [`/Clean-Code-Harness`](./Clean-Code-Harness)

Two local harnesses that run the build, trim, and follow-up stages (Stages 4 to 6) of the [clean-code prompt pipeline](./Prompts/clean-code/) inside an AI coding agent, enforcing the prompts' rules in code instead of trusting the agent to remember them. Over a long autonomous run the prompts' self-checks (bloat checks per slice, a 35% test-line cap, an evidence log, one stage per session) drift, so the harness moves them into hooks the agent cannot skip: a pre-edit hook enforces per-stage write boundaries, an end-of-turn hook runs the engineering-log lint, the B12 test-ratio check, and the test suite and returns rule IDs with up to three strikes, a git pre-commit hook re-runs the gates while a shell guard blocks `--no-verify`, and the harness pauses for a human after three slices, at the end of a batch, when a review report is ready, or after three failed attempts. State lives in a per-project `.harness/state.json` scoped to the project folder, so agents in sibling folders do not interfere, and the code is Python 3.10+ standard library only. The two editions come from a bake-off in which Claude Code and Antigravity (Gemini) each designed and built a harness for its own runtime from the same starting spec: the [Claude Code edition](./Clean-Code-Harness/Claude/README.md) wires `.claude/settings.json` hooks around one pure transition function and uses slash commands as the human channel, and the [Antigravity edition](./Clean-Code-Harness/Gemini/README.md) wires `.agents/hooks.json` and uses a `!harness` chat prefix. Each ran live runtime spikes before building its bindings and logged its departures from the spec, and the README compares them side by side, including the open divergences to settle before a shared core can exist. See the [Clean-Code-Harness README](./Clean-Code-Harness/README.md).

### [`/Docs`](./Docs)

Long-form writing in three formats: `articles/` (pieces for LinkedIn and other platforms), `Translation_Layer/` (article-form adaptations of the YouTube channel), and `white_papers/` (abstracts and Zenodo links for the academic work). Formal writing meant to last. See the [docs README](./Docs/README.md).

---

## File Naming Conventions

- **Java and C#:** `PascalCase`
- **Python:** `snake_case`
- **Prompts:** `kebab-case`

---

## Skills

Architectural capabilities are demonstrated in code, tests, ADRs, and project documentation throughout the repository. The supporting technologies remain listed because they are evidence of those capabilities.

**Solutions & Systems Architecture:** solution architecture · modernization of existing technology estates · NFR-driven design · distributed-systems reliability · workflow and state-machine design · offline-first synchronization · platform portability · trade-off analysis · ADRs and technical architecture documentation

**AI Engineering & Governance:** bounded and agentic AI systems · deterministic/probabilistic separation · structured JSON and schema-constrained generation · RAG, embeddings, and semantic retrieval · evaluation against deterministic baselines · human-in-the-loop decision seams · governance-as-code · lineage controls · model-call budgets and access controls · constraint layers around LLM function calling · human-first decision windows · tool-calling agent loops · text-to-speech and image generation

**Data Architecture & Engineering:** streaming · Bronze/Silver/Gold medallion pipelines · dimensional modeling · Kafka-compatible Redpanda · MQTT/Mosquitto · edge store-and-forward buffering · exactly-once Auto Loader ingestion · outage-recovery evidence queries · Parquet lakehouses · dbt · Dagster · DuckDB · data quality · observability · Unity Catalog · Delta Lake · Auto Loader · PySpark · Spark SQL · Databricks (Free Edition quota engineering) · local Postgres serving layer · SQLite · BigQuery · ChromaDB · Socrata Open Data API integration

**Security & Risk:** Zero-Trust boundaries · MITRE ATT&CK-mapped threat detection · prompt-injection scanning · secret-aware configuration · auditability · trust boundaries · ground-truth-leakage prevention · structured-output reliability · Terraform static analysis (tflint, Trivy) · SARIF

**FinOps & Operations:** cost-aware architecture · deterministic pre-filtering before metered inference · bounded model calls · local-versus-managed service trade-offs · Docker and Docker Compose · Raspberry Pi/systemd deployment · OpenTelemetry with GenAI semantic conventions · GitHub Actions CI · one-way repository mirroring · GitHub Pages (dbt docs) · Windows Task Scheduler operations · dead-man's-switch monitoring (Healthchecks) · credential rotation runbooks · statement and quota budgets · deployment-complexity restraint

**Application & Platform Engineering:** Java · C# · Python · Go · Rust · TypeScript · JavaScript/JSX · SQL (PostgreSQL, T-SQL, PL/SQL, Spark SQL) · Bash · PowerShell · HTML/CSS · Spring Boot (Web, Data JPA, Statemachine) · .NET 10 · Blazor Server · Entity Framework Core · Node.js/Express · React · Vite · Recharts · FastAPI · Streamlit · Pydantic · Progressive Web Apps · service workers · IndexedDB · File System Access API · Web Audio API · Web Speech API · Canvas and SVG graphics · Server-Sent Events · REST APIs

**Delivery & Quality:** Gradle · npm · Make · JUnit · xUnit · pytest · unittest · Pester · go test · Node test runner · Vitest · Playwright/Chromium · Ruff · SQLFluff · pre-commit · mutation-checked tests · browser-driven verification · clean-clone demo checks

---

## Background

30+ years in professional IT, and tamer of computers for even longer. Old enough to remember the sound of a modem's handshake, young enough to still ship fast, and wise enough to avoid breaking things. The technical work spans PC field work to enterprise architecture, systems administration to full-stack web and ETL development, and, most recently, hands-on AI/LLM engineering and AI implementation strategy. Roles and responsibilities across that span include software engineer, solutions architect, systems administrator, and technical lead. I have the coffee and aspirin bills to prove it.

---

## Contact

- **LinkedIn**: [Jong Lee](https://www.linkedin.com/in/jong-lee-874aa49/) (best way to reach me)
- **Location**: Northern Virginia, USA

## Channels

- **Translation Layer**: [YouTube](https://www.youtube.com/@TranslationLayer)

---

## Academic Work

White papers published on [Zenodo](https://zenodo.org/communities/jivejong/): peer-indexed, DOI-assigned, citable. Current work examines how organizations can turn legacy data estates into durable AI advantages without recreating the debt through undisciplined ingestion; how AI tools can preserve productive human judgment rather than prematurely closing thought; and how frontier models differ in behavior, self-perception, and image-generation strategy under controlled comparisons. It also proposes digital archaeology, digital therapy, and LLM SEO as emerging disciplines for recovering, repairing, and deliberately preserving knowledge in an age of training compression. It also looks at how the scarcity of 1980s computing built both efficiency and security thinking and how to rebuild those conditions on purpose; at the deterministic disciplines of the mainframe era that now have to be rebuilt as a shell around probabilistic models; and at why the costly human signal in the pre-2022 web mattered, where synthetic data can and cannot replace it. Links in `/Docs`.

---

## A Note on AI Use

Everything here is HITL: human-in-the-loop, applied as a quality gate before anything gets posted, published, or committed. AI accelerates the work. It doesn't replace the judgment.

---

_The handle predates the internet. The work is ongoing._
