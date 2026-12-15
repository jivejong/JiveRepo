# SuperHeroOps

**This is a modeling exercise, not a real forecast.** SuperHeroOps pairs real Chicago
crime data with a seeded, fictional superhero dataset and a synthetic, deterministic
"intervention" model to explore a "what if we deployed a comic-book hero to this
neighborhood" scenario. The crime data is real. Everything about a hero's projected
effect is fiction, and the app draws a hard, visible line between the two.

## Concept

1. Browse real Chicago Police Department crime data by neighborhood (community area):
   a sortable list, then a crime-type breakdown for one area.
2. Search or browse the seeded roster of 566 superheroes (autocomplete search with
   results page, or paginated full checklist) and add up to 4 heroes to your
   deployment cart across multiple searches before deploying.
3. Review biographical details for the selected heroes (Step 1), then continue to
   Impact Comparison (Step 2) — **the real → synthetic pivot point**, marked explicitly
   in the UI with a banner, not just in code comments.
4. See a deterministic, instant "projected effect" per hero per real crime category
   present in that neighborhood: a capped, illustrative percentage derived from the
   hero's powerstats relative to the rest of the roster. No LLM involved.
5. Continue to Deployment Reports (Step 3, up to 4 heroes) to automatically
   display cached or newly generated LLM-written per-hero reports interpreting those
   numbers across equal dynamic-width columns (1/1, 1/2, 1/3, or 1/4).

## Tech stack

- .NET 10, C# only (no second language, no JS framework)
- Blazor Server (interactive server-side rendering)
- PostgreSQL via Docker for local dev
- EF Core for data access and migrations
- [Gemini](https://ai.google.dev) (`gemini-3.1-flash-lite`) for LLM report generation: structured JSON output, one
  retry on a malformed response, a fixed disclaimer injected by code into every report

## Project structure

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
docker-compose.yml                local Postgres (host port 5434)
.env.example                      template for required/optional local secrets
```

## Data sources

### Heroes: a build-time snapshot, not a runtime dependency

Hero data comes from [SuperheroAPI](https://superheroapi.com) (powerstats, biography,
appearance, work/connections for ~731 characters). `SuperHeroOps.Ingestion.Heroes` is a
real, runnable console app that pulls the full roster once and writes it to
`seed-data/heroes.json`; the web app loads that file into Postgres at startup and never
calls SuperheroAPI itself.

**The ingestion script is checked into this repo on purpose, not left as a missing
feature.** It documents the real integration and makes the seed data reproducible:
anyone with a free SuperheroAPI token can regenerate `heroes.json` from scratch and get
the same shape of data back. Records with missing/null powerstats are dropped at
ingestion time.

Hero portrait images are **not** downloaded or hotlinked: SuperheroAPI's image CDN sits
behind a Cloudflare bot challenge that blocks non-browser HTTP clients regardless of
headers or source IP (confirmed by direct testing). Rather than route around that with
browser automation, the UI shows a simple initial-letter placeholder instead of a
broken image link.

### Crime: a bounded, real pull into Postgres

Crime data comes from the Chicago Data Portal's Socrata API, dataset `ijzp-q8t2`
("Crimes - 2001 to Present"). `SuperHeroOps.Ingestion.Crime` pulls **only the trailing
90 days** via a `$where` date filter: never the full multi-million-row table: and
reloads `crime_incidents` inside a single database transaction (clearing stale
`intervention_scores` and `hero_reports` rows). The 77 fixed Chicago community areas are
seeded from the Chicago Data Portal's own reference list, independent of the crime
pull, so areas with zero incidents in the current window still show up.

## The intervention scoring model

A hero's "effect" on a crime category is a deterministic function of their powerstats,
computed once real crime data made the actual category mix visible:

| Category | Weighted powerstats |
|---|---|
| Violent (battery, assault, robbery) | strength, combat, durability |
| Property (theft, burglary, motor vehicle theft) | speed, intelligence |
| Criminal Damage | speed, power |
| Narcotics | intelligence, power |
| Weapons Violation | combat, strength |
| Deceptive Practice | intelligence |

Sexual-violence categories (criminal sexual assault, sex offense) and ambiguous
catch-all IUCR types (other offense, criminal trespass, public peace violation) are
deliberately left unscored: modeling those as something a hero's combat stats "solve"
isn't something this app represents, the same reasoning that kept mental health data
out of the concept entirely. Real incident counts for those categories still appear in
the neighborhood breakdown; they just don't get a hero-effect projection.

A hero's raw score for a category is normalized against the **best score anyone in the
seeded roster** achieves for that category (not a theoretical stat maximum), then
mapped linearly onto a capped, illustrative "projected effect" percentage. See
`SuperHeroOps.Core/Scoring/` and its unit tests for the exact math.

## Local setup

**Prerequisites:** `.NET 10 SDK` and `Docker` (for local PostgreSQL). Run all commands below from the `SuperHeroOps/` directory.

1. **Copy `.env.example` to `.env`** and fill in:
   - `SUPERHERO_API_TOKEN`: required only to run hero ingestion yourself (sign in at
     superheroapi.com with GitHub). `heroes.json` is already checked in, so most
     workflows don't need this.
   - `GEMINI_API_KEY`: required to generate hero reports. Never commit it; `.env` is gitignored. `GEMINI_MODEL` optionally overrides the default model. The web app still runs without `GEMINI_API_KEY` (neighborhood browsing, hero search/roster, and Step 2 scoring all work; only Step 3 report generation requires the key).
   - `SOCRATA_APP_TOKEN`: optional, avoids throttling on the crime pull.
   - `SUPERHEROOPS_DB_CONNECTION`: optional, overrides the local Postgres connection
     string (defaults to match `docker-compose.yml` on `localhost:5434`).

   Every entry point loads `.env` at startup, so a normal `dotnet run` picks it up
   automatically: no manual `export` needed.

2. **Start Postgres:**
   ```
   docker compose up -d
   ```
   This starts PostgreSQL 16 (`superheroops-postgres`) on `localhost:5434` (database/user/password: `superheroops`) with a persistent Docker volume (`superheroops-postgres-data`).

3. **Pull crime data** (bounded to the trailing 90 days):
   ```
   dotnet run --project src/SuperHeroOps.Ingestion.Crime
   ```
   This also applies EF Core migrations and seeds the 77 community areas.

4. **Run the web app:**
   ```
   dotnet run --project src/SuperHeroOps.Web
   ```
   By default (`http` launch profile), the app listens on and opens `http://localhost:5246`.
   - To run with HTTPS enabled:
     ```
     dotnet run --project src/SuperHeroOps.Web --launch-profile https
     ```
     This listens on `https://localhost:7274` (and `http://localhost:5246`).
   - To use a custom port if `5246` is in use:
     ```
     dotnet run --project src/SuperHeroOps.Web --urls http://localhost:5500
     ```
   On first run this applies any pending migrations, seeds the 566 heroes from
   `seed-data/heroes.json`, and serves the Neighborhoods view at `/`.

Stopping local services:
- Press `Ctrl+C` in the terminal to stop the web app.
- Run `docker compose down` to stop Postgres while keeping your database volume, or `docker compose down -v` to stop and wipe the local database volume.

Regenerating `heroes.json` yourself (optional, requires `SUPERHERO_API_TOKEN`):
```
dotnet run --project src/SuperHeroOps.Ingestion.Heroes
```
If any ID fails to fetch, or no hero passes validation, it names the cause, leaves the
existing `seed-data/heroes.json` untouched, and exits with code 1.

Running the test suite:
```
dotnet test src/SuperHeroOps.Core.Tests
dotnet test src/SuperHeroOps.Integration.Tests
```
Note: `SuperHeroOps.Integration.Tests` requires local Docker Postgres running on port `5434` (`docker compose up -d`) and uses an isolated `superheroops_test` database.

## Known limitations

- Hero portraits are placeholders (see "Heroes" above): not a bug, a deliberate
  response to CDN bot protection rather than a workaround that hotlinks or scrapes it.
