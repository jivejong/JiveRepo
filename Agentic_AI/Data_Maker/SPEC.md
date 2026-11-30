<requirements_spec source="user_chat" version="0.3" project="synthetic-data-generator">

<goal>
<idea>LLM-backed generator that produces synthetic single-table datasets for development use.</idea>
<problem>Developers need datasets that cannot be used (they contain PII) or do not exist (fictional domains). Development and test work stalls. The primary user is the author; other developers get it on request.</problem>
<success>A generated CSV whose rows match the user-supplied schema and types, and pass realism checks (a) ranges, (b) internal consistency, (c) domain vocabulary, with realism falling back to the model's own knowledge where the description states none.</success>
<actors>
<actor>Developer running the tool from the command line.</actor>
<actor>Developer using the local web UI on the same machine.</actor>
<actor>External language-model service that writes, judges, and repairs rows.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Domain description input</title>
<statement>The tool MUST accept a free-text domain description as a command-line argument.</statement>
<verification>
<criterion>Given a non-empty description, when the tool is run, then generation starts.</criterion>
<criterion>Given an empty or missing description, when the tool is run, then it exits non-zero, prints a message naming the description, and writes no CSV.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="F-01" status="active">
<title>Schema input</title>
<statement>The tool MUST accept a schema of field names and types, either as a file path or inline in the command.</statement>
<verification>
<criterion>Given a valid schema as a file path, when the tool is run, then the CSV header lists exactly the schema's field names in schema order.</criterion>
<criterion>Given the same schema inline, when the tool is run, then the CSV header is identical to the file-path run.</criterion>
<criterion>Given a schema that is unreadable, has a duplicate field name, or uses a type outside DC-01, when the tool is run, then it exits non-zero, prints a message naming the bad field, and writes no CSV.</criterion>
<criterion>Given both a schema file and an inline schema, when the tool is run, then it exits non-zero and writes no CSV.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="F-01" status="active">
<title>Row count input</title>
<statement>The tool MUST accept a row count from 10 to 100,000 inclusive.</statement>
<verification>
<criterion>Given 10 or 100,000, when the tool is run, then the run starts.</criterion>
<criterion>Given 9, 100,001, a non-integer, or no row count, when the tool is run, then it exits non-zero, prints the allowed range, and writes no CSV.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="F-02" status="active">
<title>Row generation</title>
<statement>The tool MUST produce rows whose values come from the language model.</statement>
<verification>
<criterion>Given a valid description, schema, and row count N, when the run completes, then the CSV holds between 0 and N data rows, each with exactly one value per schema field.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="F-03" status="active">
<title>Schema validation</title>
<statement>The tool MUST NOT write a row that fails schema validation.</statement>
<verification>
<criterion>Given a generated row with a missing field, an extra field, or a value that does not parse as its type (for example "12.5" for integer, "2026-02-30" for date, "yes" for boolean), when the run completes, then that row is absent from the CSV.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="F-04" status="active">
<title>Partial delivery on quota stop</title>
<statement>When the model service refuses requests for rate-limit or quota reasons, the tool MUST write the rows that passed validation so far.</statement>
<verification>
<criterion>Given a run cut short by a rate-limit or quota refusal, when the tool stops, then the CSV contains every row validated before the refusal, the tool exits non-zero, and it prints a message naming the refusal as the cause.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-04" status="active">
<title>CSV destination</title>
<statement>The tool MUST write the CSV to an output path given on the command.</statement>
<verification>
<criterion>Given a writable path, when the run completes, then a CSV matching DC-02 exists at that path.</criterion>
<criterion>Given a path to an existing file, when the run completes, then the file holds only this run's output.</criterion>
<criterion>Given an unwritable path, when the tool is run, then it exits non-zero and prints a message naming the path.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="F-05" status="active">
<title>Full judging at 100 rows or fewer</title>
<statement>When the row count is 100 or fewer, the tool MUST judge every row that passes schema validation against realism checks (a) ranges, (b) consistency, and (c) vocabulary.</statement>
<verification>
<criterion>Given N=50, when the run completes, then rows judged equals rows that passed schema validation.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="F-05" status="active">
<title>Sample rate above 100 rows</title>
<statement>When the row count is above 100, the tool MUST set a fixed sample rate for rows after the first 100 schema-valid rows from the judge's rejection rate in those first 100: ≤10% → 10%; >10% → 20%; >20% → 40%; >30% → 60%; >40% → 80%; ≥50% → every row.</statement>
<verification>
<criterion>Given N=1,000 and 5 rejections in the first 100 schema-valid rows, when the run completes, then the reported sample rate is 10% and does not change during the run.</criterion>
<criterion>Given 35 rejections, then the rate is 60%; given 50, then every row is judged.</criterion>
<criterion>Given N=1,000, when the run completes, then all of the first 100 schema-valid rows were judged.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="user: makes F-05 judging observable" status="active">
<title>Judging summary line</title>
<statement>The tool MUST print a closing line at the end of every run with rows judged, rows rejected, and the sample rate.</statement>
<verification>
<criterion>Given a completed run with N=1,000, when the tool exits, then its closing output includes rows judged, rows rejected, and a sample rate from R-009.</criterion>
<criterion>Given N=50, then the sample rate shows 100%.</criterion>
<criterion>Given a run stopped by a quota refusal, then the line is still printed.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="F-05" status="active">
<title>Judge rejection</title>
<statement>The tool MUST NOT write a row in the form the judge rejected.</statement>
<verification>
<criterion>Given a row the judge rejects, when the run completes, then that row with its rejected values is absent from the CSV.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="F-05" status="active">
<title>Range fallback</title>
<statement>When the domain description states no range or distribution for a field, realism check (a) MUST judge that field against the model's own knowledge of the domain.</statement>
<verification>
<criterion>Given the description "adult residents of Ohio" with no age range and a row with age −5, when the row is judged, then it is rejected for check (a).</criterion>
<criterion>Given age 42, then the row is not rejected for check (a).</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="should" source="F-06" status="active">
<title>Repair attempt</title>
<statement>The tool SHOULD make exactly one repair attempt on each row the judge rejects.</statement>
<verification>
<criterion>Given a rejected row with age −5 in an adult-residents domain, when the run completes, then no row in the CSV has age −5.</criterion>
<criterion>Given a test stand-in for the model service whose repairs always fail, when the run completes, then the stand-in received exactly one repair request per rejected row.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="should" source="F-06" status="active">
<title>Repaired-row validation</title>
<statement>The tool SHOULD write a repaired row only if it passes schema validation.</statement>
<verification>
<criterion>Given a repaired row that passes schema validation, when the run completes, then it appears in the CSV and is not counted again in rows judged.</criterion>
<criterion>Given a repaired row that fails schema validation, then it is absent from the CSV.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="should" source="F-07" status="active">
<title>Run report on terminal</title>
<statement>The tool SHOULD print a run report matching DC-03 at the end of every run.</statement>
<verification>
<criterion>Given a run requesting 1,000 rows that delivers 940, when the tool exits, then the terminal shows 1,000 requested, 940 delivered, and a failure count for each check.</criterion>
<criterion>Given a run stopped by a quota refusal, then the report is still printed.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="should" source="F-07" status="active">
<title>Run report file</title>
<statement>The tool SHOULD write the run report to a file whose path is derived from the CSV path.</statement>
<verification>
<criterion>Given the output path out/residents.csv, when the run completes, then a plain-text report file exists beside it with content identical to the terminal report.</criterion>
<criterion>Given a second run to the same path, then the report file holds only the second run's report.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="should" source="F-08" status="active">
<title>Schema suggestion</title>
<statement>Given a domain description and no schema, the tool SHOULD print a suggested schema in DC-01 form.</statement>
<verification>
<criterion>Given "census of Minas Tirith residents", a valid row count, and no schema, when the tool is run, then it prints a schema in which every field has a unique name and one DC-01 type, and writes no CSV.</criterion>
<criterion>Given a description, no schema, and no row count, then it exits non-zero per R-003.</criterion>
</verification>
</requirement>

<requirement id="R-018" priority="should" source="F-08" status="active">
<title>Suggested schema reuse</title>
<statement>The tool SHOULD accept a printed suggested schema, unchanged or edited, as inline schema input.</statement>
<verification>
<criterion>Given the printed suggestion pasted back unchanged as the inline schema, when the tool is run, then generation starts.</criterion>
<criterion>Given an edited version with one field removed, then the CSV header lacks that field.</criterion>
</verification>
</requirement>

<requirement id="R-019" priority="should" source="F-17" status="active">
<title>Web UI input</title>
<statement>A local web UI SHOULD accept the same domain description, schema, and row count as the CLI, under the same validation.</statement>
<verification>
<criterion>Given a valid description, schema, and row count of 500 entered in the UI, when submitted, then generation starts.</criterion>
<criterion>Given a row count of 9, then the UI shows the allowed range and nothing is generated.</criterion>
</verification>
</requirement>

<requirement id="R-020" priority="should" source="F-17" status="active">
<title>Web CSV download</title>
<statement>The web UI SHOULD deliver a web run's CSV as a browser download.</statement>
<verification>
<criterion>Given a completed web run, when it finishes, then the browser offers a download matching DC-02.</criterion>
<criterion>Given a web run stopped by a quota refusal, then the download holds the rows validated before the refusal and the page names the refusal as the cause.</criterion>
</verification>
</requirement>

<requirement id="R-021" priority="should" source="F-17" status="active">
<title>Web run report</title>
<statement>The web UI SHOULD show the DC-03 run report on the page after each web run.</statement>
<verification>
<criterion>Given a completed web run, when it finishes, then the page shows every DC-03 field with the same values the report file would hold.</criterion>
</verification>
</requirement>

<requirement id="R-022" priority="should" source="F-17" status="active">
<title>Local-only access</title>
<statement>The web UI SHOULD refuse connections from any machine other than the one it runs on.</statement>
<verification>
<criterion>Given the UI running, when it is opened from the same machine, then the page loads.</criterion>
<criterion>Given the UI running, when another machine on the network requests it, then no page is served.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Schema: an ordered list of fields; each has a unique name and one type from {string, integer, decimal, boolean, date}. No ranges or distributions; those appear optionally in the domain description. Supplied as a file path or inline; the printed suggestion (R-017) uses the inline form.</contract>
<contract id="DC-02">CSV output: header line of schema field names in schema order, then one line per row. Date as YYYY-MM-DD; boolean as true/false; decimal as a plain number with no thousands separator. Overwritten on each run to the same path.</contract>
<contract id="DC-03">Run report: rows requested; rows delivered; failure counts for schema validation and realism checks (a), (b), (c), where a row failing several checks counts once under each; rows judged, rows rejected, sample rate. Plain text; file path derived from the CSV path, overwritten each run.</contract>
</data_contracts>

<non_goals>
<item>Hosted synthetic-data service (F-16): build chosen over buy.</item>
<item>Cross-table relationship check (d) (F-18): single table this run.</item>
<item>External data sources as input (F-19): rows come from the model only.</item>
<item>Replacement rows for dropped rows: a run may deliver fewer than N.</item>
<item>Repair of rows that fail schema validation: they are dropped; the fixer handles judge rejections only.</item>
<item>Re-judging repaired rows: repaired rows get schema validation only.</item>
<item>Schema suggestion in the web UI: CLI only.</item>
</non_goals>

<later>
<item priority="could">F-09 JSON/JSONL output.</item>
<item priority="could">F-10 Faker/Mimesis for standard PII-shaped fields.</item>
<item priority="could">F-11 Duplicate and near-duplicate detection.</item>
<item priority="later">F-12 Multi-table output with joins.</item>
<item priority="later">F-13 Parquet and SQL INSERT output.</item>
<item priority="later">F-14 SDV distribution fitting.</item>
<item priority="later">F-15 Seeded reproducibility.</item>
<item priority="later">F-20 Full-judge run (every row) as a separate process.</item>
</later>

<constraints>
<constraint basis="given" area="technical">LLM is Gemini 3.1 Flash-Lite, model code gemini-3.1-flash-lite (stable).</constraint>
<constraint basis="chosen" area="technical">Language is Python.</constraint>
<constraint basis="chosen" area="technical">The LLM writes rows directly; no LLM-written rules or generator configs.</constraint>
<constraint basis="chosen" area="technical">Rows are generated in batches.</constraint>
<constraint basis="chosen" area="technical">Single table only this run.</constraint>
<constraint basis="chosen" area="technical">Build rather than buy; no external data sources as input.</constraint>
<constraint basis="chosen" area="technical">Rows the fixer cannot repair are dropped; a run may deliver fewer than N rows; rows outside the judge's sample may reach the CSV unjudged.</constraint>
<constraint basis="chosen" area="technical">For fictional domains, realism falls back to the model's own knowledge.</constraint>
<constraint basis="chosen" area="technical">API key is read from an environment variable and never written to the CSV, the report, or the repo.</constraint>
<constraint basis="chosen" area="technical">No dependency or license restriction beyond the model's client library.</constraint>
<constraint basis="chosen" area="technical">No performance budget.</constraint>
<constraint basis="chosen" area="technical">Model client library is google-genai (Python SDK).</constraint>
<constraint basis="chosen" area="environment">Runs on the author's workstation, online.</constraint>
<constraint basis="chosen" area="environment">No cost ceiling per run.</constraint>
<constraint basis="chosen" area="environment">Tooling: git with a public GitHub repo.</constraint>
<constraint basis="given" area="environment">Appetite 11 hours max; target 5–6 sessions of about 2 hours</constraint>
<constraint basis="chosen" area="working">Rigor tier T1, even though other developers may use it on request.</constraint>
<constraint basis="chosen" area="working">Coding agent is Claude Code, the only agent on this project.</constraint>
<constraint basis="chosen" area="working">Opus medium plans; Sonnet medium codes.</constraint>
<constraint basis="chosen" area="working">Weekday commits and pushes only after 6 PM.</constraint>
<constraint basis="chosen" area="working">Review at each build-plan phase gate.</constraint>
<constraint basis="chosen" area="working">Agent persona names (Stan Lee, Comic Book Guy, The Borg) stay in the public repo.</constraint>
<constraint basis="given" area="working">BRAINSTORM.md is archived: excluded from downstream stages and from publication.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Sample rate is fixed once, from the first 100 schema-valid rows.</assumption>
<assumption status="confirmed">Quota or rate-limit stop writes validated rows and exits non-zero.</assumption>
<assumption status="confirmed">Repaired rows get schema validation only; one repair attempt per rejected row.</assumption>
<assumption status="confirmed">Missing ranges fall back to the model's own knowledge.</assumption>
<assumption status="confirmed">Actors are the CLI developer, the local web UI developer, and the model service.</assumption>
<assumption status="confirmed">Schema suggestion is CLI-only.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Generated PII-shaped values may collide with real people's data. Is any guard needed at T1?</question>
<question blocks="design">R-012 and R-013 criteria depend on model verdicts; how tests supply fixed rows to the judge and fixer.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-11-29" r_ids="R-001 to R-022">Initial spec from kickoff handoff packet.</entry>
<entry version="0.2" date="2026-11-29">Appetite raised to 11 hours max, 5–6 sessions of about 2 hours; full plan sized at 5.5 sessions (design stage).</entry>
<entry version="0.3" date="2026-11-29">Design stage (D5): appended chosen technical constraint "Model client library is google-genai (Python SDK)." per DESIGN D-002.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-11-29">
<check n="1" result="pass">F-01 to F-05 map to R-001 to R-012.</check>
<check n="2" result="pass">All 22 requirements have a source, a keyword matching priority, and at least one criterion.</check>
<check n="3" result="fixed">R-013 criteria replaced with observable ones (CSV content; repair-request count at a test stand-in).</check>
<check n="4" result="pass">No requirement names a library, framework, data structure, file layout, or algorithm.</check>
<check n="5" result="pass">non_goals holds 7 items.</check>
<check n="6" result="pass">F-16, F-18, F-19 in non_goals; F-09 to F-15 and F-20 in later; the rest in requirements.</check>
<check n="7" result="pass">All 22 constraints have a basis.</check>
<check n="8" result="pass">Blocking packet questions resolved (sample rate, quota stop, fixer re-check); model ID resolved; remaining questions block nothing or design.</check>
<check n="9" result="pass">No unconfirmed defaults remain.</check>

<summary>Decided: Python CLI plus local-only web UI; inputs are description, schema (five types, file or inline), and row count 10 to 100,000. Gemini 3.1 Flash-Lite writes rows in batches; schema-invalid rows are dropped without replacement. The judge checks every row up to 100, then samples at a rate fixed by the first 100 schema-valid rows; ranges fall back to model knowledge. The fixer gets one repair per rejected row, re-checked by schema only. A quota stop writes validated rows and exits non-zero. Outputs: CSV, judging summary, run report on terminal and file; schema suggestion via CLI. R-010 and R-015 conflict resolved by dropping the last-line rule. Deferred: JSON, Faker, duplicate detection, multi-table, Parquet/SQL, SDV, seeds, full-judge run. Open: PII collision guard; test fixtures for the judge and fixer.</summary>
</gate_report>

</requirements_spec>
