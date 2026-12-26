# SuperHeroOps

Pick a Chicago neighborhood, send in up to four superheroes, and see what a made-up model
says they would do about crime there. The city does not accept this as a staffing plan.

**This is a modeling exercise, not a real forecast.** The crime data is real. Everything
about a hero's projected effect is fiction, and the app draws a hard, visible line between
the two.

## Description

SuperHeroOps is a Blazor Server app that pairs real Chicago Police Department crime data
with a seeded superhero roster and a synthetic, deterministic "intervention" model.

1. Sort all 77 community areas by crime numbers, then open one to see its crime types.
2. Search or browse the roster of 566 heroes and add up to 4 to your deployment cart,
   across as many searches as you like.
3. **Hero Details** (Step 1): read the biographical details of the heroes you picked.
4. **Impact Comparison** (Step 2): see each hero's projected effect on the scored crime
   categories in that neighborhood. This is where real data ends and fiction begins, and a
   banner in the UI says so. No LLM is involved.
5. **AI-Generated Reports** (Step 3): read one LLM-written report per hero, side by side.
   Cached reports appear immediately and missing ones generate on their own.

## Design/Architecture

Two console apps feed the web app, on very different schedules:

- Hero ingestion writes SuperheroAPI data to `seed-data/heroes.json`, a file checked into
  the repo. The web app loads it into Postgres at startup if the `heroes` table is empty.
- Crime ingestion loads recent incidents from the Chicago Data Portal into Postgres.

The web app scores heroes against those incidents in C# and calls Gemini
(`gemini-3.1-flash-lite`) only for the Step 3 reports. Gemini returns structured JSON, a
malformed response gets one retry, and code adds a fixed disclaimer to every report.

### Heroes: a build-time snapshot, not a runtime dependency

Hero data comes from [SuperheroAPI](https://superheroapi.com): powerstats, biography,
appearance, work and connections. `SuperHeroOps.Ingestion.Heroes` pulls IDs 1-731 once,
drops records with missing powerstats, and writes the rest to `seed-data/heroes.json`.
The web app never calls SuperheroAPI.

**The ingestion app is checked into this repo on purpose.** It documents the real
integration and makes the seed data reproducible: anyone with a free SuperheroAPI token can
regenerate `heroes.json` and get the same shape of data back.

Heroes appear as initial-letter placeholders, not portraits. SuperheroAPI's image CDN sits
behind a Cloudflare bot challenge that blocks non-browser HTTP clients regardless of
headers or source IP (confirmed by direct testing). The app does not route around that with
browser automation.

### Crime: a bounded, real pull into Postgres

Crime data comes from the Chicago Data Portal's Socrata API, dataset `ijzp-q8t2`
("Crimes - 2001 to Present"). `SuperHeroOps.Ingestion.Crime` pulls **only the trailing 90
days** with a `$where` date filter, never the full multi-million-row table.

It reloads `crime_incidents` inside a single database transaction. The 77 community areas
are seeded from a fixed reference list, independent of the pull, so areas with no incidents
in the window still show up.

### The intervention scoring model

A hero's "effect" on a crime category is a deterministic function of their powerstats:

| Category | Weighted powerstats |
|---|---|
| Violent (battery, assault, robbery) | strength, combat, durability |
| Property (theft, burglary, motor vehicle theft) | speed, intelligence |
| Criminal Damage | speed, power |
| Narcotics | intelligence, power |
| Weapons Violation | combat, strength |
| Deceptive Practice | intelligence |

A hero's raw score is normalized against the **best score anyone in the seeded roster**
achieves for that category, not a theoretical stat maximum. It then maps linearly onto an
illustrative projected effect capped at 40%.

Sexual-violence categories (criminal sexual assault, sex offense) and catch-all types
(other offense, criminal trespass, public peace violation) are deliberately left unscored:
this app does not pretend a hero's combat stats solve them. Their real incident counts
still appear in the neighborhood breakdown. `SuperHeroOps.Core/Scoring/` and its unit
tests have the exact math.

## Quick start

Run all commands from the `SuperHeroOps/` directory.

1. Copy `.env.example` to `.env`. Add a `GEMINI_API_KEY` if you want Step 3 reports.

2. Start Postgres:

   ```
   docker compose up -d
   ```

3. Pull crime data. This also applies database migrations and seeds the community areas.

   ```
   dotnet run --project src/SuperHeroOps.Ingestion.Crime
   ```

4. Run the web app. It seeds the heroes on first run and opens `http://localhost:5246`.

   ```
   dotnet run --project src/SuperHeroOps.Web
   ```

**Warning:** running crime ingestion again replaces the incidents and **deletes all saved
intervention scores and hero reports.**

## Requirements

- .NET 10 SDK
- Docker, for local PostgreSQL 16
- A Gemini API key, for Step 3 reports only. Everything else works without one.

## Configuration

Set these in `.env`, which is gitignored. Every entry point loads it at startup, and
variables already set in your shell take precedence. Never commit your keys.

| Variable | Needed for | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Step 3 reports | Gemini access |
| `GEMINI_MODEL` | Optional | Overrides the default model |
| `SOCRATA_APP_TOKEN` | Optional | Avoids throttling on the crime pull |
| `SUPERHEROOPS_DB_CONNECTION` | Optional | Overrides the Postgres connection string (default matches `docker-compose.yml`, `localhost:5434`) |
| `SUPERHERO_API_TOKEN` | Hero ingestion only | SuperheroAPI access; sign in at superheroapi.com with GitHub |

`docker-compose.yml` creates the `superheroops-postgres` container, with `superheroops` as
database, user and password, and keeps data in the `superheroops-postgres-data` volume.
These credentials are for local development only.

## Usage

Run with HTTPS on `https://localhost:7274` (and `http://localhost:5246`):

```
dotnet run --project src/SuperHeroOps.Web --launch-profile https
```

Use another port if 5246 is taken:

```
dotnet run --project src/SuperHeroOps.Web --urls http://localhost:5500
```

Stop the web app with `Ctrl+C`. Stop Postgres and keep your data:

```
docker compose down
```

Stop Postgres and **wipe the database volume**:

```
docker compose down -v
```

Regenerate the hero roster (optional, requires `SUPERHERO_API_TOKEN`):

```
dotnet run --project src/SuperHeroOps.Ingestion.Heroes
```

If any ID fails to fetch, or no hero passes validation, it names the cause, leaves the
existing `seed-data/heroes.json` untouched and exits with code 1. A new `heroes.json` loads
only into an empty `heroes` table, so an existing database keeps the old roster.

## Tests

```
dotnet test src/SuperHeroOps.Core.Tests
dotnet test src/SuperHeroOps.Integration.Tests
```

The integration tests need Docker Postgres running on port 5434 (`docker compose up -d`).
They use a separate `superheroops_test` database.

## Layout

```
SuperHeroOps.slnx
/src
  SuperHeroOps.Core               domain models, intervention scoring logic
  SuperHeroOps.Core.Tests         unit tests for the scoring math and disclaimer
  SuperHeroOps.Integration.Tests  bUnit and PostgreSQL integration tests
  SuperHeroOps.Data               EF Core DbContext, migrations, seed loaders
  SuperHeroOps.Ingestion.Heroes   console app: one-time SuperheroAPI pull -> seed file
  SuperHeroOps.Ingestion.Crime    console app: bounded Socrata pull -> Postgres
  SuperHeroOps.Web                the Blazor Server app
/seed-data
  heroes.json                     build-time snapshot of the hero roster
/docs                             engineering logs, close-out and review records
SPEC.md                           requirements
docker-compose.yml                local Postgres
.env.example                      template for local secrets
```

## Skills and Technologies Demonstrated

- C# and .NET 10, with no second language or JavaScript framework
- Blazor Server with interactive server-side rendering
- PostgreSQL and EF Core: migrations, transactional reloads and unique indexes
- Bounded ingestion from two external APIs, with limited retries
- LLM integration (Gemini) with structured JSON output and a code-enforced disclaimer
- Deterministic scoring kept separate from generated text
- Unit and integration testing with xUnit and bUnit
- Local infrastructure with Docker Compose

## Notes

- The [engineering log](docs/ENGINEERING_LOG.md) records changes and the decisions behind
  them. The [earlier build log](docs/EngineeringLog.md) covers the original build.

## Attribution

- Hero data: [SuperheroAPI](https://superheroapi.com)
- Crime data: [Chicago Data Portal](https://data.cityofchicago.org)
- Report generation: [Google Gemini](https://ai.google.dev)
- License: [MIT](license)
