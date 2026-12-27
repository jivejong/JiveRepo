# The Jive Repo

![Jive Repo Banner](banner.jpg)

**Jong Lee ("Jive Jong")**: Solutions Architect / AI Engineer / Data Engineer / Software Engineer | 30+ years in IT | Northern Virginia

Serious engineering in silly costumes. **Recruiters and hiring tools:** see [Skills](#skills-and-technologies-demonstrated) for a structured breakdown, and [Contact](#background-writing-and-contact) to reach me directly.

## Description

This is the public, working portfolio behind my resume: production-style software engineering, applied AI/LLM engineering, data engineering, MLOps and technical architecture, with the reasoning behind each decision written up alongside the code. If you found this from LinkedIn or Translation Layer, this is home base.

The projects use pop-culture and retro themes, which avoids real personal data and keeps the work fun. Each one is still built to solve a specific enterprise engineering problem.

## Problems I Solve (From Portfolio to Production)

The banner shows how this repo works: playful premises (01) and architectural "what-ifs" (02) are stress-tested through deterministic boundaries, data quality and unit tests (03) to reach production patterns that meet their nonfunctional requirements (04). If your team faces any of the following, this is where the working proof lives.

| Enterprise problem | Solution | Proof in this repo |
| :--- | :--- | :--- |
| **"Our AI agents hallucinate or take unauthorized actions."** | LLMs propose or summarize; deterministic code owns state changes, money math and security gates. | [Force Balance](./Force_Balance_Pipeline), [Springfield Talent](./SpringfieldTalentPipeline), [TNG Ledger](./TNG_Subspace_Ledger) |
| **"LLM outputs break downstream parsers or quietly fabricate data."** | Strict JSON/XML contracts, fail-fast validation and tests that keep answer keys out of model context. | [Batcave IDS](./Batcave_IDS), [Chuck Norris](./ChuckNorrisVsTheWorld), [Worst Plan Ever](./WorstPlanEver) |
| **"Our AI spend is unpredictable and unmeasured."** | Deterministic filtering before paid inference, hard call budgets and comparison against rule-based baselines. | [Data Engineering](./Data_Engineering), [WWE Hallmark](./Agentic_AI/WWE_Hallmark), [Batcave IDS](./Batcave_IDS) |
| **"Our streaming/edge pipelines lose or duplicate data during outages."** | Store-and-forward buffering, explicit deduplication and idempotency keys. | [Force Balance](./Force_Balance_Pipeline), [Batcave IDS](./Batcave_IDS), [TNG Ledger](./TNG_Subspace_Ledger) |
| **"We have legacy Java, .NET or SQL systems we can't afford to rip and replace."** | Modern API contracts, batch syncs and bounded AI enrichment around the databases and services you already have. | [TNG Ledger](./TNG_Subspace_Ledger), [SuperHeroOps](./SuperHeroOps), [Worst Plan Ever](./WorstPlanEver), [Shell Scripts](./Shell_Scripts) |
| **"AI coding tools are bloating our codebase and eroding team judgment."** | Write boundaries, test-ratio caps and separate Coder and Tester roles that force ambiguity into the open. | [Clean-Code-Harness](./Clean-Code-Harness), [Prompts](./Prompts) |

## Projects

### [`/SpringfieldTalentPipeline`](./SpringfieldTalentPipeline)

A recruiting pipeline (ATS) in Spring Boot, Postgres and React, staffed by Simpsons characters instead of real candidates. A Spring Statemachine enforces the stage transitions, LLM output is checked against a JSON schema, and offers are accepted or declined by arithmetic against BLS wage data. See the [project README](./SpringfieldTalentPipeline/README.md).

### [`/SuperHeroOps`](./SuperHeroOps)

A Blazor Server app (.NET 10) that pairs real Chicago crime data with fictional superheroes. Deploying a hero shows a deterministic, illustrative effect on each crime category, followed by an LLM-written report, and a banner marks where the real data ends. See the [project README](./SuperHeroOps/README.md).

### [`/Chord_Chart_Manager`](./Chord_Chart_Manager)

A searchable chord-chart manager for live performance, with a Python import pipeline, a React progressive web app, an Express API and PostgreSQL. It transposes charts, builds setlists and keeps working offline. It runs locally in Docker Compose; cloud deployment is future work. See the [project README](./Chord_Chart_Manager/README.md).

### [`/Batcave_IDS`](./Batcave_IDS)

A streaming intrusion-detection pipeline that stages a four-stage break-in at the Batcave, then asks an LLM to work out who did it from sensor data alone. It uses Redpanda, dbt on DuckDB and Dagster, injects ten kinds of bad data on purpose and grades the model against a rule-based baseline. It runs on your machine with Docker, no cloud account required. See the [project README](./Batcave_IDS/README.md).

### [`/Force_Balance_Pipeline`](./Force_Balance_Pipeline)

A streaming ETL system that watches 60 planets for disturbances in the Force, from a Raspberry Pi probe through MQTT, Databricks and dbt to a React dashboard. A Gemini agent proposes a response, but code-enforced constraints decide, and it is built to keep its data through edge and bridge outages. `make demo` runs the dashboard with no cloud account. See the [project README](./Force_Balance_Pipeline/README.md), its [dbt docs](https://jivejong.github.io/Force_Balance_Pipeline/) and the [engineering log](./Force_Balance_Pipeline/docs/ENGINEERING-LOG.md).

### [`/Agentic_AI`](./Agentic_AI)

Fourteen independent applications, each isolating one agentic pattern, from shared blackboards to tool-calling loops and debate judges. The casts include a TMNT poetry team, a WWE movie studio and a sermon that reacts to its congregation. See the [Agentic_AI README](./Agentic_AI/README.md).

### [`/TNG_Subspace_Ledger`](./TNG_Subspace_Ledger)

Six services in Python, C#, Java, Go, TypeScript and Rust implement one identical HTTP contract over PostgreSQL, checked by a single black-box test harness. It covers optimistic locking, idempotency keys, audit rows and incremental loads into BigQuery. See the [project README](./TNG_Subspace_Ledger/README.md).

### [`/ChuckNorrisVsTheWorld`](./ChuckNorrisVsTheWorld)

A C# analytics dashboard that records how Chuck Norris defeats any opponent you submit. It retrieves a stored record before generating a new one, and rejects any generated record that breaks the one rule: Chuck never loses. See the [project README](./ChuckNorrisVsTheWorld/README.md).

### [`/WorstPlanEver`](./WorstPlanEver)

A Terraform static-analysis tool built twice from one specification, in C# and in Go, to compare the two ecosystems. It runs `tflint` and `trivy`, merges their findings and can have Gemini write the audit report in a Comic Book Guy voice. See the [project README](./WorstPlanEver/README.md).

### [`/Data_Engineering`](./Data_Engineering)

Five Databricks notebooks in costume, covering medallion architecture, retrieval pipelines, retry handling and keeping deterministic logic apart from LLM calls. See the [Data_Engineering README](./Data_Engineering/README.md).

### [`/Websites`](./Websites)

Fourteen browser projects with no backend, using the smallest toolset each one needs. They include a retro arcade for satirical games, a set of Web Audio instruments and a 1980s bulletin board that doubles as a portfolio. See the [Websites README](./Websites/README.md).

### [`/SQL_Fun`](./SQL_Fun)

ASCII art and small games written entirely in SQL, including fireworks, Minesweeper and Battleship, in both PostgreSQL and T-SQL. See the [SQL_Fun README](./SQL_Fun/README.md).

### [`/Shell_Scripts`](./Shell_Scripts)

Bash scripts for database work, rolling backups and prompt-injection scanning, plus PowerShell cleanup of duplicate files on Windows. See the [Shell_Scripts README](./Shell_Scripts/README.md).

### [`/Sanford_Data_Center`](./Sanford_Data_Center)

A planned home mini cloud built from hardware other people were done with, for hosting these projects and learning platform engineering and FinOps. Only the first of ten build slices has code, and it is not yet verified on the hardware. See the [project README](./Sanford_Data_Center/README.md).

### [`/Prompts`](./Prompts)

145 AI system prompts in 11 folders, built around one principle: **AI should expand human thinking, not replace it.** The collection spans dependency guardrails, thinking and coding practices, software delivery and borrowed-voice personas. They are drafted prompts, not yet validated against real conversation transcripts at scale. See the [Prompts README](./Prompts/readme.md).

### [`/Clean-Code-Harness`](./Clean-Code-Harness)

Two local harnesses, one for Claude Code and one for Antigravity, that enforce the [clean-code pipeline](./Prompts/clean-code/) rules in code instead of trusting the agent to remember them. Hooks block out-of-bounds edits, run the tests and pause for a human. See the [Clean-Code-Harness README](./Clean-Code-Harness/README.md).

### [`/Docs`](./Docs)

Long-form writing: essays on AI strategy, engineering and leadership, [Translation Layer](./Docs/Translation_Layer/README.md) pieces on computing history, and white papers. See the [Docs README](./Docs/README.md) for the full catalog.

## Design and architecture

This portfolio is organized around architectural judgment, not a technology inventory. The projects show how I create new solutions, modernize existing technology estates without replacing what already works, make cost and other nonfunctional requirements (NFRs) design inputs, and put explicit boundaries around probabilistic systems. The recurring choices are concrete:

- Modernize before replacing, from Java and .NET systems to database scripts and browser-native UI.
- Keep consequential decisions behind deterministic, auditable rules while AI interprets, summarizes or proposes.
- Treat reliability, security, cost, latency, portability and operational complexity as first-class constraints.
- Enforce governance structurally through lineage tests, schemas, state machines and code-owned guardrails.
- Design streaming and distributed systems for duplication, delay, reordering, malformed input and partial failure.
- Use the smallest technology surface that meets the requirements, and require metered or probabilistic components to justify their value.

For a cross-portfolio view of those decisions, see the [Portfolio Architecture](./ARCHITECTURE.md).

## Skills and technologies demonstrated

Architectural capabilities are demonstrated in code, tests, ADRs and project documentation throughout the repository. The supporting technologies are listed because they are evidence of those capabilities.

**Solutions & Systems Architecture:** solution architecture · modernization of existing technology estates · NFR-driven design · distributed-systems reliability · workflow and state-machine design · offline-first synchronization · platform portability · trade-off analysis · ADRs and technical architecture documentation

**AI Engineering & Governance:** bounded and agentic AI systems · deterministic/probabilistic separation · structured JSON and schema-constrained generation · RAG, embeddings and semantic retrieval · evaluation against deterministic baselines · human-in-the-loop decision seams · governance-as-code · lineage controls · model-call budgets and access controls · constraint layers around LLM function calling · human-first decision windows · tool-calling agent loops · text-to-speech and image generation

**Data Architecture & Engineering:** streaming · Bronze/Silver/Gold medallion pipelines · dimensional modeling · Kafka-compatible Redpanda · MQTT/Mosquitto · edge store-and-forward buffering · exactly-once Auto Loader ingestion · outage-recovery evidence queries · Parquet lakehouses · dbt · Dagster · DuckDB · data quality · observability · Unity Catalog · Delta Lake · PySpark · Spark SQL · Databricks (Free Edition quota engineering) · local Postgres serving layer · SQLite · BigQuery · ChromaDB · Socrata Open Data API integration

**Security & Risk:** Zero-Trust boundaries · MITRE ATT&CK-mapped threat detection · prompt-injection scanning · secret-aware configuration · auditability · trust boundaries · ground-truth-leakage prevention · structured-output reliability · Terraform static analysis (tflint, Trivy) · SARIF

**FinOps & Operations:** cost-aware architecture · deterministic pre-filtering before metered inference · bounded model calls · local-versus-managed service trade-offs · Docker and Docker Compose · Raspberry Pi/systemd deployment · OpenTelemetry with GenAI semantic conventions · GitHub Actions CI · one-way repository mirroring · GitHub Pages (dbt docs) · Windows Task Scheduler operations · dead-man's-switch monitoring (Healthchecks) · credential rotation runbooks · statement and quota budgets · deployment-complexity restraint

**Application & Platform Engineering:** Java · C# · Python · Go · Rust · TypeScript · JavaScript/JSX · SQL (PostgreSQL, T-SQL, PL/SQL, Spark SQL) · Bash · PowerShell · HTML/CSS · Spring Boot (Web, Data JPA, Statemachine) · .NET 10 · Blazor Server · Entity Framework Core · Node.js/Express · React · Vite · Recharts · FastAPI · Streamlit · Pydantic · Progressive Web Apps · service workers · IndexedDB · File System Access API · Web Audio API · Web Speech API · Canvas and SVG graphics · Server-Sent Events · REST APIs

**Delivery & Quality:** Gradle · npm · Make · JUnit · xUnit · pytest · unittest · Pester · go test · Node test runner · Vitest · Playwright/Chromium · Ruff · SQLFluff · pre-commit · mutation-checked tests · browser-driven verification · clean-clone demo checks

## Notes

### File naming conventions

- **Java and C#:** `PascalCase`
- **Python:** `snake_case`
- **Prompts:** `kebab-case`

### A note on AI use

Everything here is HITL: human-in-the-loop, applied as a quality gate before anything gets posted, published or committed. AI accelerates the work. It doesn't replace the judgment.

## Background, writing and contact

### Background

30+ years in professional IT, and tamer of computers for even longer. Old enough to remember the sound of a modem's handshake, young enough to still ship fast, and wise enough to avoid breaking things. The technical work spans PC field work to enterprise architecture, systems administration to full-stack web and ETL development, and, most recently, hands-on AI/LLM engineering and AI implementation strategy. Roles and responsibilities across that span include software engineer, solutions architect, systems administrator and technical lead. I have the coffee and aspirin bills to prove it.

### Articles and white papers

A selection by topic. The [Docs README](./Docs/README.md) has the full catalog.

| Topic | Related articles | Related white papers |
| --- | --- | --- |
| AI governance and objectives | [Thoughtful AI](./Docs/articles/Thoughtful_AI.md), [Train Agents](./Docs/articles/Train_Agents.md), [MBO for AI](./Docs/articles/MBO_For_AI.md) | [Governance by Objectives for AI Agent Systems](./Docs/white_papers/GBO_For_AI_Agents.md), [Against the Gravity](./Docs/white_papers/Against_The_Gravity.md) |
| Data estates and legacy platforms | [Data Estate Advantage](./Docs/articles/Data_Estate_Advantage.md) | [Forward Legacy](./Docs/white_papers/Forward_Legacy.md), [The Swamp Architect](./Docs/white_papers/The_Swamp_Architect.md), [Load Bearing](./Docs/white_papers/Load_Bearing.md) |
| Agent workflows and AI-assisted practice | [AI Agents as a Crew](./Docs/articles/AI_Agent_Crew.md), [Chuck Norris and Comic Book Guy](./Docs/articles/Chuck_Norris_and_Comic_Book_Guy.md), [Healthy AI Repo](./Docs/articles/Healthy_AI_Repo.md) | [Why Code Is the Perfect Medium for Eastern Pedagogies](./Docs/white_papers/Eastern_Pedagogies_For_Code.md), [Against the Gravity](./Docs/white_papers/Against_The_Gravity.md) |
| Model behavior, incentives and evaluation | [AI CEOs as Salesmen](./Docs/articles/AI_CEO_Salesmen.md), [Think High, Write Low](./Docs/articles/Think_High_Write_Low.md) | [The VM Bar](./Docs/white_papers/VM_Bar.md), [Vibe vs. Vector](./Docs/white_papers/Vibe_Vs_Vector.md), [Reported vs. Revealed](./Docs/white_papers/Reported_vs_Revealed.md), [Grading the Contest You Entered](./Docs/white_papers/Grading_The_Contest_You_Entered.md) |
| Engineering discipline and computing history | [History Rhymes](./Docs/articles/History_Rhymes.md), [Older Workers and Deterministic Systems](./Docs/articles/Older_Workers_Deterministic_Systems.md), [Return of the Apex Predator](./Docs/articles/Return_of_the_Apex_Predator.md) | [38K](./Docs/white_papers/38K.md), [Discipline Rebuilt](./Docs/white_papers/Discipline_rebuilt.md) |
| Leadership, careers and hiring | [Watership Down Leadership](./Docs/articles/Watership_Down_Leadership.md), [The Fear Economy](./Docs/articles/The_Fear_Economy.md), [Forty Years Quitting Computers](./Docs/articles/Computer_Breakups.md) | — |

### Academic work

White papers are published on [Zenodo](https://zenodo.org/communities/jivejong/), where each has a DOI and can be cited. Current work examines:

- How organizations can turn legacy data estates into durable AI advantages without recreating the debt through undisciplined ingestion.
- How AI tools can preserve productive human judgment instead of closing thought too early.
- How frontier models differ in behavior, self-perception and image-generation strategy under controlled comparisons.
- Digital archaeology, digital therapy and LLM SEO as emerging disciplines for recovering, repairing and deliberately preserving knowledge in an age of training compression.
- How the scarcity of 1980s computing built efficiency and security thinking, and how to rebuild those conditions on purpose.
- The deterministic disciplines of the mainframe era that now have to be rebuilt as a shell around probabilistic models.
- Why the costly human signal in the pre-2022 web mattered, and where synthetic data can and cannot replace it.

### Contact

- **LinkedIn**: [Jong Lee](https://www.linkedin.com/in/jong-lee-874aa49/) (best way to reach me)
- **Location**: Northern Virginia, USA
- **Translation Layer**: [YouTube](https://www.youtube.com/@TranslationLayer)

---

_The handle predates the internet. The work is ongoing._
