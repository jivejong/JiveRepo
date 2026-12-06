# Working rules for Quadrant Subspace Ledger

## Lock

tier: T1
situation: greenfield
style: idiomatic_pragmatist
Apply the build prompt with this lock. The rules below sit on top of it.

## Sources of truth, in order

SPEC.md, then docs/KICKOFF/DESIGN.md, then docs/KICKOFF/PLAN.md.
Do NOT read docs/KICKOFF/BRAINSTORM.md. It is archived and non-authoritative.
If these conflict and the order does not resolve it, stop and ask.

## Scope discipline

- Build only active requirements in SPEC.md, one slice at a time, in PLAN order.
- Every change traces to a slice and an R-ID.
- Anything in SPEC non_goals and later, and anything in DESIGN Rejected, is off-limits.
- If the spec is ambiguous or silent on something you need, stop and ask. Do not guess.
- Existing situation: preserve every ID in invariants_to_preserve. Delete only what to_delete lists.

## Commits

- Do not commit or push unless a constraint below says otherwise. At the end of each slice, report: slice ID, R-IDs completed, done-check result, deviations, proposals, and a proposed commit message naming the slice and R-IDs.

## Engineering log

- Maintain docs/ENGINEERING_LOG.md under the log standard in the build prompt.

## Sessions

- Start every session from the build prompt. PLAN.md and the log hold the state; the chat does not.
- A slice is done when the log holds an active SLICE entry (or SPIKE entry for a spike slice) for it.

## Project constraints

- [basis: given | area: technical] Implement six independent faction backend services: Ferengi (port 8081: Python, FastAPI, Pydantic v2, psycopg v3 async), Federation (port 8082: C# .NET 11 Minimal APIs, Npgsql, Dapper), Cardassian (port 8083: Java 25, Spring Boot, JdbcClient, Bean Validation), Klingon (port 8084: Go, net/http ServeMux, pgx/v5, sqlc), Romulan (port 8085: Node.js 24 / TypeScript, Fastify, Zod, pg), and Vulcan (port 8086: Rust, axum, sqlx, serde).
- [basis: given | area: technical] Implement the operations console and analytics dashboard as a zero-build single-file HTML/JS web client.
- [basis: given | area: technical] Use PostgreSQL 16+ for operational Bronze storage with per-service connection pools capped at 5 to 10 connections.
- [basis: given | area: technical] Use Google BigQuery with a linked billing account, free Batch Load jobs, GoogleSQL MERGE, and 24-hour query caching for Silver and Gold analytical layers; metered streaming inserts are forbidden.
- [basis: given | area: technical] Invoke Gemini 3.1 Flash-Lite directly over HTTPS REST with thinking_level set to minimal, enforced responseJsonSchema, and a hard ceiling of 512 maximum output tokens per synthesis request; third-party LLM SDKs are forbidden.
- [basis: given | area: technical] Exclude heavy ORM frameworks across all six services and prohibit compile-time database connection dependencies in the Rust build (use runtime-checked queries or offline sqlx metadata).
- [basis: given | area: technical] Target a local Windows host OS with live internet connectivity required for Gemini API and Google BigQuery requests.
- [basis: given | area: technical] Use only dependencies distributed under permissive open-source licenses, with exceptions for psycopg v3 and its psycopg-binary and psycopg-pool packages (LGPL-3.0), for certifi (MPL-2.0), and for the operating-system and Java runtime components of official container base images (including GPL and LGPL), each used unmodified.
- [basis: given | area: technical] Operate at low interactive data volume with no hard latency ceiling at Tier T1 and unauthenticated public endpoint access; supply API keys and GCP credentials strictly via environment variables.
- [basis: given | area: environment] Run PostgreSQL in Docker Compose while executing the six faction services directly on localhost (ports 8081–8086) during development to avoid container rebuild loops.
- [basis: chosen | area: environment] Deliver Dockerfiles and Compose service definitions for all six faction services and the console after host black-box verification passes across all ports.
- [basis: chosen | area: environment] Maintain a $0 cloud spend ceiling within Google BigQuery Always Free limits (1 TiB/month query processing, 10 GiB active storage) enforced by a custom 10 GiB/day GCP query quota cap.
- [basis: given | area: environment] Complete the project within a 2-weekend appetite (~16–24 hours of active steering) using a shared black-box verification harness runnable on Windows.
- [basis: given | area: working] Follow the gated specification workflow (SPEC.md -> DESIGN.md -> PLAN.md -> BUILD, preceded by spike SP-00 and concluding with a Stage 5 trim pass) across slices S-00 through S-07.
- [basis: chosen | area: working] Use a single coding agent executing SP-00 and S-00 through S-07 sequentially, committing after each slice passes its verification gate.
- [basis: chosen | area: working] Require explicit human review checkpoints at the SPEC, DESIGN, and PLAN gates and after completing the S-01 Ferengi reference service.
