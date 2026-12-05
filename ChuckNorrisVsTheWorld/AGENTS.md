# Working rules for chuck-norris-vs-the-world

## Lock

tier: T1
situation: greenfield
style: minimalist_surgeon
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

- [given | technical] C1: C# is the primary language, on the current .NET LTS. UI, datastore, matching method and the packet's quarantined stack ideas are left to design.
- [given | technical] C3: Dominance invariant: Chuck never loses, struggles or draws (enforced by R-009, R-017).
- [given | technical] C7/C8 (revised): Reference.md in the repo is ground truth; the lore narrative is derived from it; the facts website is not read at runtime.
- [given | environment] C9: The repo is public; BRAINSTORM.md is excluded from publication.
- [chosen | technical] C2: The seed is about 1,000 rows, generated offline and validated before ingest.
- [chosen | technical] C5: The joke source is api.chucknorris.io; the old ICNDB endpoint is not used.
- [chosen | technical] C6: Jokes in the explicit category, or containing foul language or sexual references, are excluded.
- [chosen | technical] C10: The 30-second target applies only to the demo path (R-032).
- [chosen | technical] C11: Written records will later feed the Little Chuck training pipeline.
- [chosen | technical] C12 (narrowed): A record qualifies for the rebuild when its ChallengeCount is above 3.
- [chosen | technical] C13: A model produces the lore narrative and the changeable profile sections, bounded by R-031.
- [chosen | technical] The app works offline except for the joke source and the hosted model.
- [chosen | technical] Data volume: about 1,000 seed rows, growing only through submissions.
- [chosen | technical] The only performance budget is R-032.
- [chosen | technical] API keys come from the local environment and are never committed.
- [chosen | technical] Only dependencies under permissive open-source licenses.
- [given | environment] Runs and is demoed on Windows; only Windows is supported.
- [chosen | environment] Hosted model; one generation call per miss and no regeneration; no other cost ceiling.
- [given | environment] Appetite: up to 30 hours for the Phase 1 MVP (replaces the packet's 24).
- [given | working] Coding agent: Gemini Antigravity, one agent only on this project, with Neon for planning and design and Hydrogen for coding.
- [chosen | working] Weekday commits and pushes only after 6 PM; agents never commit or push during the day.
- [chosen | working] Jong reviews at the end of each build phase defined by the design stage.
- [chosen | technical] Stack (D-001): Single .NET 10 (net10.0) ASP.NET Core Blazor Interactive Server + CLI (ingest, rebuild) binary with inline SVG charts.
- [chosen | technical] Datastore & CSV (D-002): Local SQLite via Microsoft.Data.Sqlite (MIT) and seed CSV parsing via CsvHelper (Apache-2.0/MS-PL).
- [chosen | technical] Matching (D-003): Hybrid exact normalized-name lookup followed by in-memory cosine similarity over Gemini float32 embeddings stored in SQLite.
- [chosen | technical] External APIs (D-004): Gemini Flash Lite 3.1 and Gemini embeddings via direct typed HttpClient (GEMINI_API_KEY env var, responseSchema JSON); api.chucknorris.io via typed HttpClient with 3s timeout.
