<requirements_spec source="user_chat" version="0.3" project="chuck-norris-vs-the-world">
<goal>
<idea>A C# app that keeps a Chuck Norris profile, built from fixed lore plus changing defeat data, alongside an analytics dashboard; users submit new opponents and get back a defeat outcome.</idea>
<problem>Jong needs a portfolio domain other than Northwind to show C#, data pipelines, RAG and AI engineering. The users are Jong running the app locally and portfolio reviewers who clone the public repo.</problem>
<success>Runs locally. A public repo with a README and demo video shows the demo lookup path resolving a submitted opponent and the dashboard updating in under 30 seconds.</success>
<actors>
<actor>Jong: runs the app locally, submits opponents, runs ingest and the rebuild command, writes Reference, the starting set and the fixed profile values.</actor>
<actor>Portfolio reviewer: clones the public repo and runs the app locally.</actor>
<actor>External joke source (api.chucknorris.io).</actor>
<actor>Language model used for generation and rebuild.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No validation at the seed ingest boundary: the seed is checked before ingest (user).</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Seed ingest</title>
<statement>The system MUST load every row of the seed CSV into the dataset as one defeat record.</statement>
<verification>
<criterion>Given an empty dataset and a seed file of N rows, when ingest runs, then the dataset holds N records and the category chart totals N.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-01" status="active">
<title>One-time ingest</title>
<statement>The system MUST NOT create duplicate records when ingest runs against a dataset that already holds records.</statement>
<verification>
<criterion>Given a dataset that already holds records, when ingest runs again, then it stops with a message that the dataset is already seeded and the record count is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-14" status="active">
<title>Starting challenge count</title>
<statement>The system MUST give every seeded record a ChallengeCount of 0.</statement>
<verification>
<criterion>Given a fresh ingest, when any seeded record is inspected, then its ChallengeCount is 0.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-02" status="active">
<title>Opponent submission</title>
<statement>The system MUST accept an opponent submission made up of a required name and an optional description.</statement>
<verification>
<criterion>Given the app is running, when the user submits "A Category 5 Hurricane", then the submission is accepted and a defeat outcome is shown.</criterion>
<criterion>Given the app is running, when the user submits an empty or whitespace-only name, then an error message is shown and no record is created or changed.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-03" status="active">
<title>Match returns the existing record</title>
<statement>When a submission matches an existing record, the system MUST return that record's outcome without creating a new record.</statement>
<verification>
<criterion>Given a dataset of N records including "A Category 5 Hurricane", when the user submits a matching opponent, then that record's OutcomeSummary is shown and the dataset still holds N records.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-14" status="active">
<title>Match increments the challenge count</title>
<statement>When a submission matches an existing record, the system MUST add 1 to that record's ChallengeCount.</statement>
<verification>
<criterion>Given a record with ChallengeCount 2, when a matching submission is made, then that record's ChallengeCount is 3, and is still 3 after the app restarts.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-04" status="active">
<title>Generate a record on a miss</title>
<statement>When a submission matches no existing record, the system MUST generate a new defeat record for that opponent.</statement>
<verification>
<criterion>Given no record matches "A Haunted Spreadsheet", when it is submitted, then an outcome is shown with every schema field filled in, DefeatDate is the submission date, and ChallengeCount is 1.</criterion>
<criterion>Given an empty or whitespace-only name, when it is submitted, then no record is generated (see R-004).</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="F-05" status="active">
<title>Schema check on generated records</title>
<statement>The system MUST NOT write a generated record that breaks the record schema.</statement>
<verification>
<criterion>Given a generated record whose Category is outside the 7 allowed values, or whose TimeToDefeatMs is outside −500 to 3000, when the check runs, then the record is not written and the user sees an error naming the failed field.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="F-05" status="active">
<title>Dominance check on generated records</title>
<statement>The system MUST NOT write a generated record whose OutcomeSummary or MethodOfDefeat contains a word from the forbidden list.</statement>
<verification>
<criterion>Given a generated record whose OutcomeSummary contains a forbidden word (e.g. loses, draw, tie, struggles, escapes), when the check runs, then the record is not written, nothing is regenerated, and the user sees an error saying the dominance check failed.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="F-06" status="active">
<title>Write back records that pass</title>
<statement>The system MUST store a generated record that passes both the schema check and the dominance check.</statement>
<verification>
<criterion>Given a dataset of N records, when a generated record passes both checks, then the dataset holds N+1 records, and still does after the app restarts.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="F-06" status="active">
<title>Dashboard refresh</title>
<statement>After a record is written back, the system MUST show it in the profile data stats and the category chart without the app restarting.</statement>
<verification>
<criterion>Given the category chart shows 10 Nature records, when a new Nature record is written back, then the chart shows 11 and total defeats goes up by 1 in the same session.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="F-07" status="active">
<title>Total defeats</title>
<statement>The profile MUST show total defeats as the number of records in the dataset.</statement>
<verification>
<criterion>Given a dataset of N records, when the profile is shown, then total defeats reads N.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="must" source="F-07" status="active">
<title>Fastest defeat</title>
<statement>The profile MUST show the record with the lowest TimeToDefeatMs as the fastest defeat.</statement>
<verification>
<criterion>Given records with TimeToDefeatMs of −500, 120 and 3000, when the profile is shown, then fastest defeat reads −500 ms with that record's opponent name.</criterion>
<criterion>Given two records tied on the lowest TimeToDefeatMs, when the profile is shown, then the record with the earlier DefeatDate is shown.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="must" source="F-07" status="active">
<title>Most frequent method</title>
<statement>The profile MUST show the MethodOfDefeat that appears on the most records.</statement>
<verification>
<criterion>Given 5 records with "Roundhouse Kick" and 3 with "Death Stare", when the profile is shown, then most frequent method reads "Roundhouse Kick".</criterion>
<criterion>Given two methods tied on record count, when the profile is shown, then the method first in alphabetical order is shown.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="must" source="F-07" status="active">
<title>Fixed attributes</title>
<statement>The profile MUST show every attribute (strength, speed, intelligence and the rest) as ∞ regardless of the data.</statement>
<verification>
<criterion>Given any dataset, when the profile is shown, then every attribute reads ∞.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="must" source="F-07" status="active">
<title>Roundhouse Kick is always the first signature move</title>
<statement>The profile MUST always list Roundhouse Kick first among the signature moves.</statement>
<verification>
<criterion>Given any dataset and any number of rebuilds, when the profile is shown, then Roundhouse Kick is the first signature move.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="must" source="F-07" status="active">
<title>No weaknesses</title>
<statement>The profile MUST show "None" as the only weakness.</statement>
<verification>
<criterion>Given any dataset and any number of rebuilds, when the profile is shown, then the weaknesses section contains only "None".</criterion>
</verification>
</requirement>

<requirement id="R-018" priority="must" source="F-07" status="active">
<title>Starting set for the changeable sections</title>
<statement>Until a rebuild has been run, the profile MUST show Jong's starting entries for abilities, notable feats, notable traits and the other signature moves.</statement>
<verification>
<criterion>Given a fresh install where no rebuild has been run, when the profile is shown, then each of those four sections shows its starting entries and none can be edited in the app.</criterion>
</verification>
</requirement>

<requirement id="R-019" priority="must" source="F-07" status="active">
<title>Fixed profile details</title>
<statement>The profile MUST show fixed values for type, height, weight, origin, era and description.</statement>
<verification>
<criterion>Given any dataset and any number of rebuilds, when the profile is shown, then those six fields show their fixed values unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-020" priority="must" source="F-08" status="active">
<title>Lore display</title>
<statement>The app MUST show the current lore narrative without its Reference tags.</statement>
<verification>
<criterion>Given the lore narrative in the repo, when the lore view is opened, then the full narrative is shown with no tags such as [F17] visible.</criterion>
</verification>
</requirement>

<requirement id="R-021" priority="must" source="F-09" status="active">
<title>Category breakdown chart</title>
<statement>The dashboard MUST show the number of records in each of the 7 Categories.</statement>
<verification>
<criterion>Given 10 Nature records, 5 Physics records and none in the other categories, when the chart is shown, then Nature reads 10, Physics reads 5 and the other 5 categories each read 0.</criterion>
</verification>
</requirement>

<requirement id="R-022" priority="should" source="F-10" status="active">
<title>Joke source before generation</title>
<statement>When a submission matches no existing record, the system SHOULD look for a usable joke in the external joke source before generating a record.</statement>
<verification>
<criterion>Given no record matches "Bowling Ball" and a search of the joke source on that name returns a usable joke, when it is submitted, then an outcome is shown whose OutcomeSummary is the joke text, DefeatDate is the submission date, ChallengeCount is 1, and Category, MethodOfDefeat and TimeToDefeatMs are filled in.</criterion>
<criterion>Given the joke source has no usable joke, or is down or returns an error, when the opponent is submitted, then generation runs as in R-007 and no joke-source error is shown.</criterion>
</verification>
</requirement>

<requirement id="R-023" priority="should" source="F-10, C6" status="active">
<title>No explicit jokes</title>
<statement>The system SHOULD exclude jokes in the joke source's explicit category.</statement>
<verification>
<criterion>Given the only joke that matches is in the explicit category, when the opponent is submitted, then that joke is not used and generation runs.</criterion>
</verification>
</requirement>

<requirement id="R-024" priority="should" source="F-10" status="active">
<title>Same checks for joke-based records</title>
<statement>The system SHOULD run the schema and dominance checks (R-008, R-009) on joke-based records before writing them back.</statement>
<verification>
<criterion>Given a joke-based record containing a forbidden word, when the check runs, then the record is not written and the user sees an error saying the dominance check failed.</criterion>
</verification>
</requirement>

<requirement id="R-025" priority="should" source="F-10, user" status="active">
<title>Clean jokes only</title>
<statement>The system SHOULD exclude jokes that contain a word from the blocked-word list for foul language and sexual references.</statement>
<verification>
<criterion>Given the only joke that matches contains a blocked word, when the opponent is submitted, then that joke is not used and generation runs.</criterion>
</verification>
</requirement>

<requirement id="R-026" priority="should" source="F-11" status="active">
<title>Defeats-over-time chart</title>
<statement>The dashboard SHOULD show the number of defeats per year of DefeatDate.</statement>
<verification>
<criterion>Given 3 records dated in 1985 and 2 in 2026, when the chart is shown, then 1985 reads 3 and 2026 reads 2.</criterion>
</verification>
</requirement>

<requirement id="R-027" priority="should" source="F-11" status="active">
<title>Time-to-defeat chart</title>
<statement>The dashboard SHOULD show the number of records in each 500 ms TimeToDefeatMs bucket from −500 to 3000, with negative values in their own bucket left of 0.</statement>
<verification>
<criterion>Given records with TimeToDefeatMs of −500, −200 and 1200, when the chart is shown, then the −500 to 0 bucket reads 2 and the 1000 to 1500 bucket reads 1.</criterion>
</verification>
</requirement>

<requirement id="R-028" priority="should" source="F-12" status="active">
<title>Source tag</title>
<statement>Every record SHOULD carry a source tag of CanonicalSeed, ApiCanon or LlmGenerated, stored but not shown in the app.</statement>
<verification>
<criterion>Given a fresh ingest followed by one joke-based record and one generated record, when the dataset is inspected, then the seed records read CanonicalSeed, the joke-based record reads ApiCanon and the generated record reads LlmGenerated.</criterion>
</verification>
</requirement>

<requirement id="R-029" priority="should" source="F-13" status="active">
<title>Lore rebuild</title>
<statement>When Jong runs the rebuild command, the system SHOULD produce a new lore narrative from Reference plus the records whose ChallengeCount is above 3.</statement>
<verification>
<criterion>Given one record with ChallengeCount 4 that is not in the current narrative, when the rebuild runs, then the new narrative mentions that opponent and replaces the previous narrative.</criterion>
</verification>
</requirement>

<requirement id="R-030" priority="should" source="F-13" status="active">
<title>Profile rebuild</title>
<statement>The same rebuild command SHOULD replace the abilities, notable feats, notable traits and other signature moves.</statement>
<verification>
<criterion>Given a rebuild has run, when the profile is shown, then those four sections show the rebuilt entries, Roundhouse Kick is still first (R-016) and Weaknesses still reads "None" (R-017).</criterion>
</verification>
</requirement>

<requirement id="R-031" priority="should" source="F-13, user (Q3 round 10)" status="active">
<title>Rebuild preservation check</title>
<statement>The rebuild SHOULD write nothing when the new narrative drops a Reference ID cited in the current narrative or fails the dominance check.</statement>
<verification>
<criterion>Given the current narrative cites F17, when a rebuild produces a narrative that does not cite F17, then the rebuild reports the missing ID and the current narrative and profile sections are unchanged.</criterion>
<criterion>Given a rebuilt narrative containing a forbidden word, when the rebuild runs, then it reports that the dominance check failed and nothing is replaced.</criterion>
</verification>
</requirement>

<requirement id="R-032" priority="must" source="derived: packet success + C10" status="active">
<title>Demo-path latency</title>
<statement>On the demo path, the system MUST show the outcome and the updated category chart within 30 seconds of submission.</statement>
<verification>
<criterion>Given a seeded dataset and an opponent that matches no record, when it is submitted, then within 30 seconds the generated outcome is shown and the category chart includes the new record.</criterion>
</verification>
</requirement>

<requirement id="R-033" priority="should" source="derived: trim promotion P-1, D-003" status="active">
<title>Exact match works without the hosted model</title>
<statement>When a submission's normalized name equals an existing record's, the system SHOULD return that record's outcome even when the hosted model is unreachable.</statement>
<verification>
<criterion>Given a dataset including "A Category 5 Hurricane" and a hosted model that cannot be reached, when the user submits "a category 5 hurricane", then that record's OutcomeSummary is shown, its ChallengeCount rises by 1 and no error is shown.</criterion>
</verification>
</requirement>

<requirement id="R-034" priority="should" source="derived: trim promotion P-2, PLAN S-008" status="active">
<title>Empty-dataset profile stats</title>
<statement>When the dataset holds no records, the profile SHOULD show total defeats as 0 and show "—" for fastest defeat and most frequent method.</statement>
<verification>
<criterion>Given an empty dataset, when the profile is shown, then total defeats reads 0, fastest defeat reads "—" and most frequent method reads "—".</criterion>
</verification>
</requirement>

<requirement id="R-035" priority="should" source="derived: trim promotion P-4, R-016, R-031" status="active">
<title>Rebuild empty-narrative guard and signature-move order</title>
<statement>The rebuild SHOULD write nothing when the new narrative is empty, and SHOULD NOT write Roundhouse Kick into the other signature moves, so that it stays first only once (R-016).</statement>
<verification>
<criterion>Given a rebuild that returns an empty narrative, when the rebuild runs, then it reports that the narrative was empty and the current narrative and profile sections are unchanged.</criterion>
<criterion>Given a rebuild that returns "Roundhouse Kick" among the other signature moves, when the rebuild runs, then the stored other signature moves do not include it.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Defeat record, persisted between runs. OpponentName: text, required. OpponentDescription: text. Category: one of Nature, Physics, Pop Culture, History, Technology, Mythology, Everyday. DefeatDate: date yyyy-MM-dd (seed 1970-01-01 to 2026-12-01; new records use the submission date). MethodOfDefeat: free text, not empty. TimeToDefeatMs: integer, −500 to 3000 (negative means defeated before arriving). OutcomeSummary: text, not empty. ChallengeCount: integer ≥ 0 (seed 0, new 1, +1 per matched submission). Source: CanonicalSeed, ApiCanon or LlmGenerated (R-028). CanonAuditNote: dropped. Further columns: open.</contract>
<contract id="DC-02">Seed file: CSV, about 1,000 rows, columns OpponentName, OpponentDescription, Category, DefeatDate, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary. Generated offline and validated before ingest. Loaded once.</contract>
<contract id="DC-03">Submission: name (required, not empty or whitespace-only) and description (optional).</contract>
<contract id="DC-04">Outcome shown to the user: at least OutcomeSummary. Other displayed fields: open.</contract>
<contract id="DC-05">Reference document: in the repo, author-maintained, not shown in the app. It is ground truth. Precedence: rulings (R) over facts (F) over the lore narrative. J entries are author ground truths. Anything not covered is unknown.</contract>
<contract id="DC-06">Lore narrative: in the repo, cites Reference IDs as tags. The app shows it with the tags hidden. The rebuild replaces it.</contract>
<contract id="DC-07">Profile content written by Jong: fixed values for type, height, weight, origin, era and description; every attribute is ∞; Weaknesses is "None"; Roundhouse Kick is the first signature move; starting entries for abilities, notable feats, notable traits and other signature moves. The rebuild replaces only those four changeable sections.</contract>
</data_contracts>

<non_goals>
<item>User accounts or sign-in (F-18): local single-user app.</item>
<item>Hosted or cloud deployment (F-19): runs locally only.</item>
<item>Scraping the facts website at runtime (F-20): lore comes from Reference in the repo.</item>
<item>Editing Reference or the lore from inside the app (F-21): author-maintained in the repo.</item>
<item>Catchphrase on the profile: not needed (user).</item>
<item>Footer tagline on the profile: not needed (user).</item>
<item>Showing Reference in the app: kept in the repo only (user).</item>
<item>Showing the source tag in the app: stored only (user).</item>
<item>Regenerating automatically after a rejected record: T1 has no retries (user).</item>
</non_goals>

<later>
<item priority="could">F-15: ReviewedForTraining flag and manual relevance override for human-reviewed data.</item>
<item priority="later">F-16: Export verified QA pairs for training.</item>
<item priority="later">F-17: Little Chuck, a standalone small-model chatbot; does not replace any lookup.</item>
</later>

<constraints>
<constraint basis="given" area="technical">C1: C# is the primary language, on the current .NET LTS. UI, datastore, matching method and the packet's quarantined stack ideas are left to design.</constraint>
<constraint basis="given" area="technical">C3: Dominance invariant: Chuck never loses, struggles or draws (enforced by R-009, R-017).</constraint>
<constraint basis="given" area="technical">C7/C8 (revised): Reference.md in the repo is ground truth; the lore narrative is derived from it; the facts website is not read at runtime.</constraint>
<constraint basis="given" area="environment">C9: The repo is public; BRAINSTORM.md is excluded from publication.</constraint>
<constraint basis="chosen" area="technical">C2: The seed is about 1,000 rows, generated offline and validated before ingest.</constraint>
<constraint basis="chosen" area="technical">C5: The joke source is api.chucknorris.io; the old ICNDB endpoint is not used.</constraint>
<constraint basis="chosen" area="technical">C6: Jokes in the explicit category, or containing foul language or sexual references, are excluded.</constraint>
<constraint basis="chosen" area="technical">C10: The 30-second target applies only to the demo path (R-032).</constraint>
<constraint basis="chosen" area="technical">C11: Written records will later feed the Little Chuck training pipeline.</constraint>
<constraint basis="chosen" area="technical">C12 (narrowed): A record qualifies for the rebuild when its ChallengeCount is above 3.</constraint>
<constraint basis="chosen" area="technical">C13: A model produces the lore narrative and the changeable profile sections, bounded by R-031.</constraint>
<constraint basis="chosen" area="technical">The app works offline except for the joke source and the hosted model.</constraint>
<constraint basis="chosen" area="technical">Data volume: about 1,000 seed rows, growing only through submissions.</constraint>
<constraint basis="chosen" area="technical">The only performance budget is R-032.</constraint>
<constraint basis="chosen" area="technical">API keys come from the local environment and are never committed.</constraint>
<constraint basis="chosen" area="technical">Only dependencies under permissive open-source licenses.</constraint>
<constraint basis="given" area="environment">Runs and is demoed on Windows; only Windows is supported.</constraint>
<constraint basis="chosen" area="environment">Hosted model; one generation call per miss and no regeneration; no other cost ceiling.</constraint>
<constraint basis="given" area="environment">Appetite: up to 30 hours for the Phase 1 MVP (replaces the packet's 24).</constraint>
<constraint basis="given" area="working">Coding agent: Gemini Antigravity, one agent only on this project, with Neon for planning and design and Hydrogen for coding.</constraint>
<constraint basis="chosen" area="working">Weekday commits and pushes only after 6 PM; agents never commit or push during the day.</constraint>
<constraint basis="chosen" area="working">Jong reviews at the end of each build phase defined by the design stage.</constraint>
<constraint basis="chosen" area="technical">Stack (D-001): Single .NET 10 (net10.0) ASP.NET Core Blazor Interactive Server + CLI (ingest, rebuild) binary with inline SVG charts.</constraint>
<constraint basis="chosen" area="technical">Datastore &amp; CSV (D-002): Local SQLite via Microsoft.Data.Sqlite (MIT) and seed CSV parsing via CsvHelper (Apache-2.0/MS-PL).</constraint>
<constraint basis="chosen" area="technical">Matching (D-003): Hybrid exact normalized-name lookup followed by in-memory cosine similarity over Gemini float32 embeddings stored in SQLite.</constraint>
<constraint basis="chosen" area="technical">External APIs (D-004): Gemini Flash Lite 3.1 and Gemini embeddings via direct typed HttpClient (GEMINI_API_KEY env var, responseSchema JSON); api.chucknorris.io via typed HttpClient with 3s timeout.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">The seed is validated before ingest; ingest runs no checks of its own (tier deviation).</assumption>
<assumption status="confirmed">F-14 (challenge count) is promoted from Could to Must.</assumption>
<assumption status="confirmed">Reference.md is ground truth; the lore narrative is derived from it and rebuilt only by the manual rebuild command (replaces C7/C8 wording).</assumption>
<assumption status="confirmed">The blocked-word filter for foul or sexual content applies to jokes only, not to generated records.</assumption>
<assumption status="confirmed">The rebuild replaces the previous narrative with no prior version kept (R-029).</assumption>
<assumption status="confirmed">R-031 rebuild preservation check.</assumption>
<assumption status="confirmed">R-032 30-second demo-path requirement, derived from the packet success line and C10.</assumption>
<assumption status="confirmed">When no description is submitted, generation also fills OpponentDescription (R-007).</assumption>
<assumption status="confirmed">Joke-based records use one generation call to fill Category, MethodOfDefeat and TimeToDefeatMs (R-022).</assumption>
<assumption status="open">Jong adds the fixed height, weight, origin and description to Reference as J entries so the gap rule holds.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="design">What is the Lookup 1 match measure and threshold?</question>
<question blocks="design">Can generation finish within the 30-second demo target on the chosen model (R-032)?</question>
<question blocks="design">Contents of the forbidden-word list (R-009) and the blocked-word list (R-025).</question>
<question blocks="design">Which fields does the outcome view show besides OutcomeSummary (DC-04)?</question>
<question blocks="design">Which further record columns, if any, are needed (DC-01)?</question>
<question blocks="design">Which bucket gets values exactly on a boundary (0, 500, …) in R-027?</question>
<question blocks="design">What are api.chucknorris.io's uptime, rate limits and terms of use?</question>
<question blocks="nothing">C12 relevance test: "category not in the lore", "unique opponent" and the human override are unresolved; only ChallengeCount above 3 is in use.</question>
<question blocks="nothing">Who reviews written-back joke-based and generated records before they become Little Chuck training data?</question>
<question blocks="nothing">How are Reference and the lore kept to Jong's own words, with the facts site credited, in a public repo?</question>
<question blocks="nothing">Should free-text opponent names be limited (real people, offensive input) before they reach the model?</question>
<question blocks="nothing">Does the profile show a portrait? The mock-up's portrait resembles the actor, whose likeness shouldn't be used in a public repo.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-05" r_ids="R-001 to R-032">Initial spec from kickoff handoff v1; F-14 promoted to Must; R-032 derived from success and C10.</entry>
<entry version="0.2" date="2026-12-05" r_ids="D-001 to D-004">Appended chosen technology constraints from design phase under D5 (.NET 10 Blazor Server + CLI, SQLite/CsvHelper, Gemini embeddings + Flash Lite 3.1 REST HttpClient).</entry>
<entry version="0.3" date="2026-12-05" r_ids="R-033 to R-035">Promoted trim candidates P-1, P-2 and P-4 to Should requirements; the behavior is already built, no new code.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-05">
<check n="1" result="pass">F-01 to F-09 map to R-001 to R-021; F-14 (promoted) maps to R-003 and R-006.</check>
<check n="2" result="pass">All 32 requirements have a source, a keyword matching their priority, and at least one criterion.</check>
<check n="3" result="pass">Every criterion names observable values; vague terms (struggles, clean, fast) were replaced by word lists, buckets and the 30-second bound.</check>
<check n="4" result="pass">No requirement names a library, framework, storage or algorithm; technology appears only in constraints.</check>
<check n="5" result="pass">non_goals holds 9 items.</check>
<check n="6" result="fixed">All packet items F-01 to F-21 placed; the resolved model-cost question was removed from open_questions.</check>
<check n="7" result="pass">All 22 constraints carry a basis.</check>
<check n="8" result="pass">All four blocking packet questions resolved: profile stats, match behaviour, DefeatDate, working schema; remaining questions block design or nothing.</check>
<check n="9" result="pass">The only unconfirmed item (J entries for fixed profile values) is in assumptions_and_debt as open.</check>
<summary>Decided: a local, Windows-only, T1 public C# app with up to 30 hours of appetite. Musts cover seed ingest, submission, matching with challenge counts, single-call generation on a miss, schema and forbidden-word checks, write-back with same-session refresh, a profile of fixed values plus three data stats and a starting set, tag-free lore display, a category chart and a 30-second demo path. Shoulds add a filtered joke-source step, two more charts, source tags and a manual rebuild guarded by a preservation check. Reference.md is ground truth. Deferred: review flag and override (Could), QA export and Little Chuck (Later). Design must settle the match threshold, word lists, outcome view fields, chart boundaries and joke-source limits.</summary>
</gate_report>
</requirements_spec>
