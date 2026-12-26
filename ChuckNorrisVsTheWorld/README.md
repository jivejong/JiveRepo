# Chuck Norris vs. the World

Name an opponent and find out how they lost. Whether they lost is not up for discussion.

## Description

An analytics dashboard for the mythic, tall-tale Chuck Norris, written in C#. It is a
locally run portfolio project covering C#, data pipelines, semantic matching and AI
engineering.

The app keeps a growing dataset of defeats. Each record is an opponent Chuck Norris beat, how
he did it, and how long it took (a negative time means he won before the opponent arrived).
Around that data it builds:

- **A submission form.** Enter a name and an optional description, and get back the outcome,
  category, method, time to defeat, date and challenge count.
- **A profile.** Fixed details, every attribute at ∞, "None" as the only weakness and
  Roundhouse Kick first among the signature moves. Abilities, notable feats, notable traits
  and other signature moves start from an authored set and can be rebuilt from the data.
  Three statistics come from the dataset: total defeats, fastest defeat and most frequent
  method.
- **A dashboard** with three charts: defeats per category (all seven, empty ones included),
  defeats per year, and time to defeat in 500 ms buckets from −500 to 3000.
- **A lore page** at `/lore`, a narrative built from `assets/Reference.md`, the author's
  ground-truth document, with its tags such as `[F17]` hidden.

## Design/Architecture

One .NET 10 executable with two modes. With no arguments it is a web server (Blazor
Interactive Server). With `ingest` or `rebuild` it is a command line tool. Both use the same
services, wired together in `Program.cs`.

```mermaid
flowchart TD
    UI["Blazor UI<br/>submission form, profile, 3 charts, lore page"] --> SP["SubmissionPipeline"]
    SP --> M["Matcher"]
    M -->|"1. exact normalized name"| DB[("SQLite<br/>DefeatStore")]
    M -->|"2. cosine over stored embeddings"| DB
    M -->|"embed the submission"| G["GeminiClient<br/>embeddings and structured JSON"]
    SP -->|"miss"| J["JokeSourceClient<br/>api.chucknorris.io"]
    SP -->|"miss"| G
    SP --> V["RecordValidator<br/>schema and forbidden words"]
    V -->|"passes"| DB
    DB --> DS["DashboardState event"]
    DS --> UI
    CLI["CLI: ingest, rebuild"] --> G
    CLI --> DB
    CLI --> CS["ContentStore<br/>assets/ files"]
```

A submission runs like this:

1. **Match by name**, ignoring case and spacing. This works even when Gemini is unreachable.
2. **Match by meaning.** The text is embedded and compared with every stored record, so
   "Category Five Tropical Cyclone" finds "A Category 5 Hurricane". The similarity threshold
   is 0.68.
3. **On a match**, return the stored record and add 1 to its challenge count.
4. **On a miss**, search api.chucknorris.io, dropping explicit and blocked-word jokes. Gemini
   fills in the missing fields, or writes the whole record when there is no usable joke. It
   gets the Reference document as its instruction, not the matched records.
5. **Check, then store.** A record that breaks the schema or uses a forbidden word is shown
   as an error, not stored and not retried.

Records and embeddings live in `chucknorris.db`. Everything the author maintains lives in
`assets/`, as plain text, so a rebuild shows up as an ordinary git diff.

## Quick start

```powershell
cd src/ChuckNorrisVsTheWorld
$env:GEMINI_API_KEY = "<your key>"
dotnet run -- ingest ../../assets/seed-fixture.csv
dotnet run
```

This loads a six-row sample. For the full seed of 733 opponents, ingest
`../../assets/ChuckNorrisData.csv` instead. Then open http://localhost:5000 and submit an
opponent.

## Requirements

- Windows, the only supported platform.
- The .NET 10 SDK.
- A Gemini API key, to ingest, to generate a defeat for a new opponent and to rebuild the
  lore.
- Internet access to the Gemini API. api.chucknorris.io is optional: if it is down or has no
  usable joke, the app generates the defeat and shows no error.

## Configuration

| Setting | Purpose |
|---|---|
| `GEMINI_API_KEY` | Environment variable, the only place the app reads the key. |
| `assets/forbidden-words.txt` | Words that reject a generated record or rebuilt lore. |
| `assets/blocked-words.txt` | Words that filter out a joke. |
| `assets/profile.fixed.json` | The fixed profile values. |
| `assets/Reference.md` | The ground truth the lore is built from. |

The word lists take one word per line, with `#` for comments. Restart the app after editing
them. Model names and timeouts are constants in the code.

## Usage

Run commands from `src/ChuckNorrisVsTheWorld`. From any other folder, add
`--project src/ChuckNorrisVsTheWorld` after `dotnet run`. The built executable finds the
assets only when started from that folder.

**Load a seed.** `ingest <csvPath>` loads a CSV once into `chucknorris.db`, created in the
current folder. A second run stops with "already seeded" and changes nothing. Delete
`chucknorris.db` to start over. The CSV needs the columns `OpponentName`,
`OpponentDescription`, `Category`, `DefeatDate`, `MethodOfDefeat`, `TimeToDefeatMs` and
`OutcomeSummary`. Rows are not validated, so check them first.

**Submit opponents.** A new record updates the profile and charts without a restart.

**Rebuild the lore:**

```powershell
dotnet run -- rebuild
```

`rebuild` asks Gemini for a new `assets/Lore.md` and new changeable profile sections in
`assets/profile.dynamic.json`, using `assets/Reference.md` and the records with a challenge
count above 3. It writes nothing if the new lore is empty, drops a Reference ID that the
current lore cites or contains a forbidden word. Otherwise it **overwrites both files**.

## Tests

From the `ChuckNorrisVsTheWorld/` folder:

```powershell
dotnet test ChuckNorrisVsTheWorld.sln
```

Gemini and the joke source are stubbed, so no key is needed. Tests that need a database use
their own temporary SQLite file, and test names carry the requirement IDs they verify.

## Layout

```text
ChuckNorrisVsTheWorld/
├── src/ChuckNorrisVsTheWorld/
│   ├── Cli/          ingest and rebuild
│   ├── Clients/      Gemini and joke source
│   ├── Components/   Blazor pages, charts, profile, form
│   ├── Data/         SQLite store and asset files
│   ├── Domain/       record and profile models
│   └── Services/     matching, validation, submission pipeline
├── tests/            xUnit tests
├── assets/           reference, lore, profile, word lists, seed data
├── docs/             design, plan, trim report, close-out, engineering log
├── SPEC.md           requirements
└── AGENTS.md         working rules
```

## Skills and Technologies Demonstrated

- C# on .NET 10 with ASP.NET Core Blazor Interactive Server, and charts drawn as inline SVG
- **Semantic matching before generation:** exact name first, then embeddings, and a model call
  to write a record only on a miss
- **Structured generation:** a JSON response schema with the category as an enum
  (`gemini-3.1-flash-lite`, with `gemini-embedding-001` for embeddings)
- **Guardrails:** schema and whole-word checks on model output, which rejects rather than
  repairs
- **Graceful degradation** when the joke source is slow or failing
- SQLite through raw SQL with `Microsoft.Data.Sqlite`, including atomic counters and chart
  aggregations, and CsvHelper for seed loading
- A live dashboard with no hand-written JavaScript
- Spec-driven work: [requirements](SPEC.md), [design decisions](docs/KICKOFF/DESIGN.md) with
  rejected options, an [engineering log](docs/ENGINEERING_LOG.md) and a
  [close-out](docs/CLOSE-OUT.md) that lists accepted gaps

It deliberately has no ORM, vector database, AI SDK or JavaScript charting library. The
reasons are in the design document.

## Little Chuck (planned)

**Not built. Nothing in this repository trains or serves a model.** The idea is that the
app's victory records become training data for a small language model chatbot, Little Chuck,
which offers advice on dealing with opponents and adversity.

| Step | Status |
|---|---|
| 1. Seed the dataset with `ingest` | Built |
| 2. Grow it: each new opponent adds a record tagged by source (seed, joke or model) | Built |
| 3. Review records and mark those fit for training | Planned (F-15) |
| 4. Build verified question-and-answer pairs from them | Planned (F-16) |
| 5. Train Little Chuck on those pairs | Planned (F-17) |

Little Chuck would not replace any lookup in this app. The QA format, base model, training
method, evaluation, hosting and reviewer are not decided.

## Notes

- **Seed records are never checked.** Only records created by submissions pass the schema and
  forbidden-word checks, so seed data needs review before any training use.
- Opponent names and descriptions are sent to Gemini, and names of new opponents to
  api.chucknorris.io. Do not enter anything private.
- The 30-second target for showing a new outcome has no automated test.

## Attribution

- Jokes: [api.chucknorris.io](https://api.chucknorris.io)
- Generation and embeddings: [Google Gemini](https://ai.google.dev)
- The Chuck Norris here is a tall-tale figure, not the actor. This project is not affiliated
  with or endorsed by the actor or his estate.
- License: [MIT](license)
