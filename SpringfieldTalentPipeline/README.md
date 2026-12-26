# Springfield Talent Pipeline

Recruiting software needs candidates, and real ones come with real personal data. These ones
come from a cartoon, so nobody's résumé leaks.

## Description

A Spring Boot REST API and React demo front end modeling a recruiting pipeline (ATS):
sourcing, ranked matching, stage tracking, interview feedback and salary offers, backed by
Simpsons character data instead of real candidate PII.

Two AI features use Google Gemini. One writes a per-role candidate profile with a fit score,
the other runs a structured mock interview in character, grounded in the candidate's data
from The Simpsons API. Everything else is ordinary, deterministic code.

## Design/Architecture

The front end talks only to the Spring Boot API. The API keeps everything in PostgreSQL,
syncs candidates from The Simpsons API, and calls Gemini for the two AI features. Wage data
for offers is seeded locally, so it is not a runtime dependency.

### Data model

Ten entities, with UUID primary keys except `OccupationWage`, which is keyed by SOC code.

- **`Candidate`** is synced from The Simpsons API, never hand-entered. A unique `externalId`
  (the API's character id) makes a re-sync an update rather than a duplicate. `occupation`
  is free text, populated for all 1,182 characters, and does the heavy lifting for matching.
  `age` is null for 94% of them and never defaults to 0. `characterStatus` is deliberately
  not called `status`, so it is never mistaken for a pipeline stage.
- **`phrases`** (empty for 77%) maps to a separate `candidate_phrase` table, so
  `SELECT phrases FROM candidate` fails. Join on `candidate_id` and order by `phrase_order`.
- **`Requisition`** is a job opening. `targetKeywords` is the full-text query used for
  matching. `keywordsUpdatedAt` advances only when that text really changes, so re-saving an
  unchanged requisition does not invalidate its cached AI profiles.
- **`JobApplication`** joins a candidate to a requisition and is the pipeline record. The
  name avoids colliding with Spring's `ApplicationContext` vocabulary. `currentStage`
  changes only through the state machine.
- **`StageTransition`** is the audit log, one row per move. `fromStage` is null only on the
  row recording an application's creation.
- **`AiCandidateProfile`** is one per application, because fit depends on the role.
  Regenerating overwrites it.
- **`MockInterviewSession`** and **`MockInterviewTurn`** hold one session per generation,
  each with 5–8 Q&A turns. Regenerating **adds** a session. A failed generation is recorded
  as `FAILED`, so a run of failures is visible.
- **`OccupationWage`** and **`OfferDecision`** hold the wage reference data and the record of
  one salary offer. A decision stores the matched occupation and wage band as they were at
  the time, with a templated rationale, because it describes arithmetic already done.
- **`RecruiterFeedback`** is the human's verdict. It lives in the `pipeline` package, not
  `ai`: it is the one judgement in the system that no model produced.

### Pipeline stages

| From | Allowed to |
|---|---|
| `SOURCED` | `SCREENING`, `REJECTED`, `WITHDRAWN` |
| `SCREENING` | `INTERVIEWING`, `REJECTED`, `WITHDRAWN` |
| `INTERVIEWING` | `OFFER`, `REJECTED`, `WITHDRAWN` |
| `OFFER` | `HIRED`, `REJECTED`, `WITHDRAWN` |
| `HIRED`, `REJECTED`, `WITHDRAWN` | _(terminal)_ |

There is no backward path: allowing one would make the audit trail meaningless. Spring
Statemachine enforces the table, declared in one place,
[`PipelineStateMachineConfig`](src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfig.java).
An invalid move returns **409** with what is actually reachable, read back from the machine's
own configuration so the message cannot drift from the rules:

```json
{
  "error": "HIRED is a terminal stage; no transition to SCREENING (or anything else) is possible",
  "currentStage": "HIRED",
  "requestedStage": "SCREENING",
  "allowedNextStages": []
}
```

Every successful move writes an audit row, and rejected attempts write nothing. One
application per candidate and requisition is enforced in the service layer, not by a unique
constraint, so re-applying after a rejection or withdrawal stays possible.

At `OFFER` the pipeline waits for a salary, and the offer decides between `HIRED` and
`WITHDRAWN`. An application reaching `HIRED` marks its requisition `FILLED`, which then stops
accepting applications. At startup, an open requisition that already has a hire is marked
`FILLED` too.

### Matching

Postgres full-text search over `candidate.occupation`, ranked with `ts_rank` and backed by a
GIN index. For "bartender tavern bar drinks", Moe Szyslak ranks first as the only candidate
matching two query terms.

- **Terms are OR-ed.** `plainto_tsquery` joins terms with AND, which returns zero matches for
  that query. The parsed query is re-joined with OR, after `plainto_tsquery` has handled
  stemming, stop words and arbitrary typed input.
- **Normalisation flag `1` matters.** It divides by `1 + log(document length)`. Without it,
  every single-term match scores identically and ordering falls back to alphabetical.
- **`ts_rank_cd` changes nothing.** It scores how close matched terms sit together, and a
  single matched term has no distance to measure.
- **IDF weighting backfires at this size.** "servic" appears in 1 of 1,182 occupations and
  "bartend" in 4, so it would rank a babysitting receptionist above every bartender.

Among candidates matching the same number of terms, document length is the only tiebreaker.
An actual bartender can sort below "Owner of Virgin" for a bartending role purely because
that string is shorter.

### AI profile and fit score

The profile is cached per application. Changing a requisition's `targetKeywords` marks it
stale, and the next request regenerates it. Re-submitting the same keywords costs nothing.
Scores are specific to the requisition: an earlier model scored Moe Szyslak 95 for Bartender
and 25 for Nuclear Safety Inspector, and Homer 55 for the nuclear role and 20 for bartending.

**If you change the scoring prompt, keep the scoring bands.** Without them, the same
candidate scored anywhere from 20 to 70 across runs, and lowering the temperature from 0.4 to
0.1 barely helped. With explicit bands the same case returned 55 five times running. Both
results were measured on Groq's `gpt-oss-20b`, before the move to Gemini.

| Band | Meaning |
|---|---|
| 90–100 | the candidate's occupation **is** this role, or names its primary keyword directly |
| 70–89 | closely adjacent: the core skill transfers, little ramp-up needed |
| 40–69 | partial overlap: right field or one significant keyword, missing the specific domain |
| 10–39 | unrelated occupation, but a trainable working adult |
| 0–9 | no relevant background at all |

Telling the model to pick the _lower_ band when a candidate sits between two matters as much
as the bands themselves.

### Mock interviews

One structured call produces 5–8 turns and a closing assessment. Each generation adds a
session, so don't build anything that assumes an application has only one interview.

The session's `overallAssessment` and `overallRating` are the model's opinion of the
transcript it just wrote. `RecruiterFeedback` is yours. The two are stored separately and
never merged, which would quietly launder a generated opinion into a human one. They are free
to disagree: in testing on the earlier model, the AI rated Mr. Burns 2/5 for Chief of Police
and the recruiter gave 1/5 with "AI was generous".

If you edit the interview prompt, keep two instructions:

1. **Unsuitability shows through the answers** and is never described. This is why Bart
   answers a police-budget question with fourth-grade cafeteria logistics.
2. **Catchphrases are temperament, not answers**: one or two per interview, inside a
   sentence. Drop this and transcripts become lists of quotes.

### Offer decisions

Acceptance is decided **arithmetically against national wage data**, with no model involved,
so the same number always gives the same answer.

An offer inside the occupation's 10th–90th percentile band is **`ACCEPTED`** (`HIRED`).
Outside it, the offer is **`DECLINED`** (`WITHDRAWN`), because the candidate walked away
rather than being turned down. Both are terminal, so an offer is one-shot. The offer goes
through the transition service, so the state machine still decides what is legal.

The data is U.S. Bureau of Labor Statistics, Occupational Employment and Wage Statistics
(OEWS), national cross-industry estimates, **May 2025** (`resources/national_M2025_dl.xlsx`).
BLS blocks automated download, so the workbook is fetched by hand and converted to
`src/main/resources/db/occupation_wage_seed.sql`, which seeds idempotently at startup.

- Only `total` and `detailed` rows are imported, **831 of 1,401**. Broad aggregates such as
  "Management Occupations" are not jobs anyone holds.
- BLS's `'*'` suppression marker imports as NULL rather than an invented bound.
- Occupations match SOC codes with `ts_rank`, above a **0.0070** confidence threshold, so
  "Bartender" is trusted and an incidental shared word is not. Below it, matching falls back
  to All Occupations rather than blocking the offer.

Moe Szyslak resolves to `35-3011 Bartenders` ($20,110–$73,770). Marge Simpson's "Unemployed"
falls back to All Occupations ($31,200–$128,560).

### Upstream quirks

Both were established against the live Simpsons API rather than its published examples.

- **`status` has seven values, and `Dead` is not one of them:** `Alive` (855), `Deceased`
  (136), `Unknown` (126), `Fictional` (50), `Noncanon` (9), `Noncanon Deceased` (4) and
  `Destroyed Icon` (2). Modelling only the three obvious ones misfiles 201 records, 17% of
  the pool. `CharacterStatus` covers all seven and logs a warning before falling back to
  `UNKNOWN`.
- **The portrait CDN base is `https://cdn.thesimpsonsapi.com/{width}`**, with widths 200, 500
  and 1280 (others return 403). The API does not publish it. It is configurable as
  `simpsons.cdn-base-url` (default 500), and only `portrait_path` is stored, so a CDN change
  needs no re-sync.

## Quick start

You need JDK 21, a running PostgreSQL and, for the AI features, a Gemini key. See
[Requirements](#requirements).

1. Copy the config template, then fill in your Postgres password and Gemini key:

   ```bash
   cp config/local.yml.example config/local.yml
   ```

2. Start the API:

   ```bash
   ./gradlew bootRun          # macOS / Linux
   .\gradlew.bat bootRun      # Windows
   ```

3. In another terminal, check health and load the candidates (about 30 seconds, first run
   only):

   ```bash
   curl http://localhost:8081/actuator/health
   curl -X POST http://localhost:8081/api/candidates/sync
   curl "http://localhost:8081/api/candidates?q=szyslak"
   ```

## Requirements

- **JDK 21** on the `PATH`, or a `JAVA_HOME` pointing at one. Gradle comes with the wrapper.
- **PostgreSQL** with a `springfield` database. With Docker:

  ```bash
  docker run -d --name springfield-postgres -p 5432:5432 -e POSTGRES_DB=springfield -e POSTGRES_PASSWORD=your-postgres-password postgres:16
  ```

  On an existing server: `CREATE DATABASE springfield;`
- **A Gemini API key** (free tier, from aistudio.google.com), for the two AI features only.
  Sync, matching and the pipeline run without one.
- **Node.js** `^20.19 || >=22.12`, for the [demo front end](#demo-front-end) only.

## Configuration

No secret or machine-specific value is committed. Precedence is **environment variable >
`config/local.yml` > defaults in [`application.yml`](src/main/resources/application.yml)**.
`config/local.yml` is gitignored and optional, so a fresh clone or CI runner starts without
it.

| Variable | Default | Purpose |
|---|---|---|
| `DB_URL` | `jdbc:postgresql://localhost:5432/springfield` | JDBC URL |
| `DB_USERNAME` | `postgres` | database user |
| `DB_PASSWORD` | _(none; required)_ | database password |
| `GEMINI_API_KEY` | _(empty)_ | Gemini API key. **Never commit this.** |
| `VITE_API_TARGET` | `http://localhost:8081` | where the front end proxies `/api` |

Startup fails if no database password is configured.

## Usage

The API listens on port 8081. A healthy `/actuator/health` reports `"status":"UP"` with a
`db` component also `UP`. If Postgres is unreachable, the `db` component names the failure.
`GET /` returns 404 because there is no root resource.

### Sync and find candidates

```bash
curl -X POST http://localhost:8081/api/candidates/sync

curl "http://localhost:8081/api/candidates"                 # whole pool, alphabetical
curl "http://localhost:8081/api/candidates?q=burns"         # name or occupation
```

The sync walks 60 pages one at a time with a 200ms pause, because the service is free and
publishes no rate limit. It upserts on `externalId` and returns a summary, so one bad record
is reported rather than failing the batch:

```json
{"pagesExpected": 60, "pagesFetched": 60, "pagesFailed": 0,
 "recordsSeen": 1182, "created": 1182, "updated": 0, "failed": 0, "failures": []}
```

Search is plain case-insensitive substring matching, so `szys` finds the Szyslaks. A
multi-word `q` is one literal string, so `q=bartender tavern` matches nothing. Ranked
matching is the separate `/matches` endpoint.

### Requisitions and the pipeline

```bash
# Create a job opening. targetKeywords is the full-text search query used for matching.
curl -X POST http://localhost:8081/api/requisitions \
  -H 'Content-Type: application/json' -d '{"title":"Bartender","department":"Food & Beverage","targetKeywords":"bartender tavern bar drinks","hiringManager":"Marge Simpson"}'

# Ranked candidate matches
curl "http://localhost:8081/api/requisitions/{id}/matches?limit=10"

# Edit a requisition. Omitted fields are left alone.
curl -X PATCH http://localhost:8081/api/requisitions/{id} \
  -H 'Content-Type: application/json' -d '{"targetKeywords":"mixologist cocktails craft spirits"}'

# Create an application, then move it through the pipeline
curl -X POST http://localhost:8081/api/applications \
  -H 'Content-Type: application/json' -d '{"candidateId":"...","requisitionId":"..."}'
curl -X POST http://localhost:8081/api/applications/{id}/transition \
  -H 'Content-Type: application/json' -d '{"toStage":"SCREENING","note":"Phone screen booked"}'

curl http://localhost:8081/api/applications/{id}/history
```

### AI profile

```bash
curl -X POST http://localhost:8081/api/applications/{id}/ai-profile
curl -X POST "http://localhost:8081/api/applications/{id}/ai-profile?refresh=true"
curl http://localhost:8081/api/applications/{id}/ai-profile   # cached only, 404 if never generated
```

The response says why the model was or was not called (`CACHED`, `GENERATED_FIRST_TIME`,
`REGENERATED_KEYWORDS_CHANGED` or `REGENERATED_ON_REQUEST`) and reports token usage for a new
generation. Gemini counts thinking tokens in `total_tokens` but not in `completion_tokens`,
so the parts do not sum.

### Mock interviews and feedback

```bash
# Generate an interview
curl -X POST http://localhost:8081/api/applications/{id}/mock-interview

# Every attempt for this application, newest first
curl http://localhost:8081/api/applications/{id}/mock-interviews

# One stored transcript (costs no tokens)
curl http://localhost:8081/api/mock-interviews/{sessionId}

# Your own verdict. sessionId is optional.
curl -X POST http://localhost:8081/api/applications/{id}/feedback \
  -H 'Content-Type: application/json' -d '{"sessionId":"...","rating":1,"comments":"AI was generous."}'
```

### Offer

```bash
curl -X POST http://localhost:8081/api/applications/{id}/offer \
  -H 'Content-Type: application/json' -d '{"offerAmount":45000}'
```

### Demo front end

With the API running:

```bash
cd frontend
npm install
npm run dev            # http://localhost:5173
```

It walks the whole story from opening a requisition to hiring or rejecting someone. See
[`frontend/README.md`](frontend/README.md).

## API reference

### Candidates

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/candidates/sync` | Full sync from The Simpsons API |
| `GET` | `/api/candidates?q=` | Search by name or occupation; whole pool when `q` is omitted |
| `GET` | `/api/candidates/{id}` | One candidate with catchphrases |

### Requisitions and matching

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/requisitions` | Create a job opening |
| `GET` | `/api/requisitions?status=` | Requisitions in one status (default `OPEN`), newest first, with who was hired |
| `GET` | `/api/requisitions/{id}` | Read one |
| `PATCH` | `/api/requisitions/{id}` | Partial update |
| `GET` | `/api/requisitions/{id}/matches?limit=` | Ranked candidate matches |
| `GET` | `/api/requisitions/{id}/applications` | Who has applied, newest first, with their stage |

### Applications and the pipeline

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/applications` | Create an application (candidate ↔ requisition) |
| `GET` | `/api/applications/{id}` | Read one, including the stages reachable from here |
| `POST` | `/api/applications/{id}/transition` | Move to a new stage |
| `GET` | `/api/applications/{id}/history` | Audit trail, oldest first |

### AI features

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/applications/{id}/ai-profile?refresh=` | Generate or return the cached profile and fit score |
| `GET` | `/api/applications/{id}/ai-profile` | Cached profile only; never calls the model |
| `POST` | `/api/applications/{id}/mock-interview` | Generate an interview; each call adds a session |
| `GET` | `/api/applications/{id}/mock-interviews` | Every attempt, newest first |
| `GET` | `/api/mock-interviews/{sessionId}` | One full transcript |

### Offer and feedback

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/applications/{id}/offer` | Extend a salary offer; legal only at `OFFER` |
| `GET` | `/api/applications/{id}/offer` | The offer decision, if one was made |
| `POST` | `/api/applications/{id}/feedback` | The human's own rating and comments |
| `GET` | `/api/applications/{id}/feedback` | Feedback, newest first |

### Status codes

| Code | When |
|---|---|
| `400` | Missing `targetKeywords` or `toStage`, non-positive `offerAmount`, applying to a requisition that is not `OPEN`, a feedback `sessionId` belonging to another application, or a rating outside 1–5 |
| `404` | Unknown id, or a cached AI profile that has never been generated |
| `409` | Invalid stage transition, an offer on an application not at `OFFER`, or a second application for the same pair unless the earlier one was rejected or withdrawn |
| `502` | The Simpsons API or Gemini is unreachable, or Gemini sends an unusable reply |

## Tests

```bash
./gradlew test
```

145 tests across 21 classes: 133 offline unit and `@WebMvcTest` controller tests across 17
classes, plus 12 live-Postgres tests across 4 classes. The offline tests use mocks and no
network, and never call Gemini.

`SpringfieldTalentPipelineApplicationTests`, `DatabaseBehaviourTest` and the two
`StartupWithout…` tests start the real application context and **need Postgres running**.
`DatabaseBehaviourTest` covers what lives in SQL (ordering, literal matching, full-text
indexes, wage rows and startup scripts) and rolls every change back.

Character voice in generated interviews is deliberately untested: it is a judgement about
prose, not an assertion.

The front end has its own browser checks, described in
[`frontend/README.md`](frontend/README.md#tests).

## Layout

```
src/main/java/com/jivejong/springfieldtalentpipeline/
  candidate/     Simpsons API client, sync, search
  requisition/   job openings and matching
  pipeline/      applications, state machine, audit log, recruiter feedback
  offer/         wage matching and offer decisions
  ai/            Gemini client, profiles, mock interviews
  config/        bound properties
  web/           REST controllers and error handling
src/main/resources/   application.yml and startup SQL
src/test/             JUnit tests
frontend/             React demo and Playwright scripts
config/               local.yml template
resources/            BLS source workbook
docs/                 spec, close-out, engineering log and historical planning records
```

## Skills and Technologies Demonstrated

- Java 21, Spring Boot 3.5.16 and Gradle 9.7.1
- Spring Web, Spring Data JPA and PostgreSQL full-text search
- Spring Statemachine 4.0.2 for stage transitions, which pins Boot to the 3.5 line (see the
  note in `build.gradle`)
- Gemini (`gemini-3.1-flash-lite`, OpenAI-compatible endpoint) with structured output parsed
  against a JSON schema rather than scraped from prose
- Failure isolation in batch sync and rate-limit retries on AI calls
- React 19 and Vite 8, checked in real Chromium with Playwright

## Notes

- **No endpoint has authentication or rate limiting**, including candidate sync, the
  Gemini-calling AI endpoints and the detailed health endpoint. Do not expose this to a
  network you don't trust.
- Two simultaneous requests can create duplicate applications for the same candidate and
  requisition, because no database constraint covers the pair.
- The schema is managed by Hibernate's `ddl-auto: update`, with no versioned migrations.
- The [SPEC](docs/KICKOFF/SPEC.md), [close-out](docs/CLOSE-OUT.md) (including what is not yet
  verified) and [engineering log](docs/EngineeringLog.md) hold the detail.

## Attribution

> Character data provided by [The Simpsons API](https://thesimpsonsapi.com), sourced from The Simpsons Wiki (CC BY-SA).

Wage data: U.S. Bureau of Labor Statistics, OEWS, May 2025.

This is a non-commercial portfolio/demo project. It is not affiliated with, authorized by, or
endorsed by Fox or Disney, who own The Simpsons.

License: [MIT](license).
