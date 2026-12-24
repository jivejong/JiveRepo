<requirements_spec source="user_chat" version="0.10" project="synthetic-data-generator">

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

<tier visibility="public">T1; tier rules apply by reference. <deviation>T1 allows no retries; R-024 makes one further attempt after a failed judging request.</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="F-01" status="active">
<title>Domain description input</title>
<statement>The tool MUST accept a free-text domain description as a command-line argument.</statement>
<verification>
<criterion>Given a non-empty description, when the tool is run, then generation starts.</criterion>
<criterion>Given an empty or missing description, when the tool is run, then it exits non-zero, prints a message naming the description, and writes no CSV.</criterion>
<criterion>Given a description holding only whitespace, when the tool is run, then it is rejected like an empty one.</criterion>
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
<criterion>Given a schema with no fields, a field with no name, or a type not written in lowercase as in DC-01, when the tool is run, then it exits non-zero, prints a message naming the problem, and writes no CSV.</criterion>
<criterion>Given two field names that differ only in letter case, when the tool is run, then they are treated as separate fields.</criterion>
<criterion>Given a schema file that starts with a byte order mark, when the tool is run, then the CSV header is the same as without it.</criterion>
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
<criterion>Given a refusal of a judging request, when the tool stops, then the schema-valid rows awaiting a verdict are written without one.</criterion>
<criterion>Given a refusal of a repair request, when the tool stops, then no rejected row is written and every other validated row is.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="F-04" status="active">
<title>CSV destination</title>
<statement>The tool MUST write the CSV to an output path given on the command.</statement>
<verification>
<criterion>Given a writable path, when the run completes, then a CSV matching DC-02 exists at that path.</criterion>
<criterion>Given a path to an existing file, when the run completes, then the file holds only this run's output.</criterion>
<criterion>Given an unwritable path, when the tool is run, then it exits non-zero and prints a message naming the path.</criterion>
<criterion>Given a path inside a folder that does not exist, when the tool is run, then the folder is created and the CSV is written there.</criterion>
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
<statement>The tool MUST print a closing line at the end of every command-line generation run with rows judged, rows rejected, and the sample rate.</statement>
<verification>
<criterion>Given a completed run with N=1,000, when the tool exits, then its closing output includes rows judged, rows rejected, and a sample rate from R-009.</criterion>
<criterion>Given N=50, then the sample rate shows 100%.</criterion>
<criterion>Given a run stopped by a quota refusal, then the line is still printed.</criterion>
<criterion>Given a run that never reaches 100 schema-valid rows, then the sample rate shows 100%.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="F-05" status="active">
<title>Judge rejection</title>
<statement>The tool MUST NOT write a row in the form the judge rejected.</statement>
<verification>
<criterion>Given a row the judge rejects, when the run completes, then that row with its rejected values is absent from the CSV.</criterion>
<criterion>Given a row the judge returns no verdict for, when the run completes, then it is absent from the CSV and is counted as judged and rejected, with no check failure counted.</criterion>
<criterion>Given a repair that would write the same CSV line as the rejected row, when the run completes, then that line is absent from the CSV.</criterion>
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
<statement>The tool SHOULD make exactly one repair attempt on each row the judge rejects for at least one check.</statement>
<verification>
<criterion>Given a rejected row with age −5 in an adult-residents domain, when the run completes, then no row in the CSV has age −5.</criterion>
<criterion>Given a test stand-in for the model service whose repairs always fail, when the run completes, then the stand-in received exactly one repair request per rejected row.</criterion>
<criterion>Given a row the judge returns no verdict for, when the run completes, then no repair request was made for it.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="should" source="F-06" status="active">
<title>Repaired-row validation</title>
<statement>The tool SHOULD write a repaired row only if it passes schema validation.</statement>
<verification>
<criterion>Given a repaired row that passes schema validation, when the run completes, then it appears in the CSV and is not counted again in rows judged.</criterion>
<criterion>Given a repaired row that fails schema validation, then it is absent from the CSV and is counted under schema-validation failures.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="should" source="F-07" status="active">
<title>Run report on terminal</title>
<statement>The tool SHOULD print a run report matching DC-03 at the end of every command-line generation run.</statement>
<verification>
<criterion>Given a run requesting 1,000 rows that delivers 940, when the tool exits, then the terminal shows 1,000 requested, 940 delivered, and a failure count for each check.</criterion>
<criterion>Given a run stopped by a quota refusal, then the report is still printed.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="should" source="F-07" status="active">
<title>Run report file</title>
<statement>The tool SHOULD write the report of a command-line generation run to a file whose path is derived from the CSV path.</statement>
<verification>
<criterion>Given the output path out/residents.csv, when the run completes, then a plain-text report file exists beside it with content identical to the terminal report.</criterion>
<criterion>Given a second run to the same path, then the report file holds only the second run's report.</criterion>
<criterion>Given a report file that cannot be written, when the run ends, then the tool exits non-zero and prints a message naming the report path.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="should" source="F-08" status="active">
<title>Schema suggestion</title>
<statement>Given a domain description and no schema, the tool SHOULD print a suggested schema in DC-01 form.</statement>
<verification>
<criterion>Given "census of Minas Tirith residents", a valid row count, and no schema, when the tool is run, then it prints a schema in which every field has a unique name and one DC-01 type, and writes no CSV.</criterion>
<criterion>Given a description, no schema, and no row count, then it exits non-zero per R-003.</criterion>
<criterion>Given a successful suggestion, when the tool exits, then it has printed only the schema line, with no run report or closing line, and has ignored any output path.</criterion>
<criterion>Given a suggestion that is not a valid DC-01 schema, or any model-service failure including a quota refusal, then the tool exits non-zero with a one-line message and prints no schema.</criterion>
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
<criterion>Given no API key, when the web UI is started, then it exits non-zero with a message naming the missing environment variable.</criterion>
</verification>
</requirement>

<requirement id="R-020" priority="should" source="F-17" status="active">
<title>Web CSV download</title>
<statement>The web UI SHOULD deliver a web run's CSV as a browser download.</statement>
<verification>
<criterion>Given a completed web run, when it finishes, then the browser offers a download matching DC-02.</criterion>
<criterion>Given a web run stopped by a quota refusal, then the download holds the rows validated before the refusal and the page names the refusal as the cause.</criterion>
<criterion>Given no web run since the UI started, when the download is requested, then no file is served.</criterion>
</verification>
</requirement>

<requirement id="R-021" priority="should" source="F-17" status="active">
<title>Web run report</title>
<statement>The web UI SHOULD show the DC-03 run report on the page after each web run.</statement>
<verification>
<criterion>Given a completed web run, when it finishes, then the page shows every DC-03 field with the same values the report file would hold.</criterion>
<criterion>Given a completed web run, then no report file is written and no separate closing line is shown.</criterion>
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

<requirement id="R-023" priority="should" source="user: spec gaps, 2026-11-30" status="active">
<title>Model-service failure</title>
<statement>When a model-service request fails for a reason other than a rate-limit or quota refusal, and R-024 does not recover it, the tool SHOULD stop and report the cause in one line.</statement>
<verification>
<criterion>Given such a failure in a command-line generation run, when the tool stops, then rows already written stay in the CSV, rows awaiting a verdict are not written, the run report and closing line are printed, and the tool exits non-zero.</criterion>
<criterion>Given such a failure in a web run, when the run stops, then the page shows the cause, the run report, and a download of the rows already written.</criterion>
<criterion>Given a model response that cannot be read in the form the tool asked for, then it is such a failure.</criterion>
</verification>
</requirement>

<requirement id="R-024" priority="should" source="user: L-036, 2026-11-30" status="active">
<title>Regeneration after a failed judging request</title>
<statement>When a judging request fails for a reason other than a rate-limit or quota refusal, the tool SHOULD once generate new rows in place of those awaiting its verdict and judge them.</statement>
<verification>
<criterion>Given a judging request that fails once, when the run completes, then the rows that awaited its verdict are absent, one further generation request was made for that many rows, and the new schema-valid rows were judged under the same sampling rules.</criterion>
<criterion>Given a further generation or judging request that also fails for such a reason, then the run stops under R-023.</criterion>
<criterion>Given a quota refusal during the further attempt, then R-006 applies.</criterion>
<criterion>Given two failed judging requests with a successful one between them, then each gets its own further attempt.</criterion>
</verification>
</requirement>

<requirement id="R-025" priority="should" source="user: L-047, 2026-11-30" status="active">
<title>Single web server</title>
<statement>The tool SHOULD allow only one web UI server on the UI's address at a time.</statement>
<verification>
<criterion>Given the web UI running, when a second one is started, then the second exits non-zero with a message naming the address and the first keeps serving.</criterion>
</verification>
</requirement>

<requirement id="R-026" priority="should" source="user: spec gaps, 2026-11-30" status="active">
<title>Run date as age reference</title>
<statement>The tool SHOULD tell the model service the date of the run, and that an age counts only the birthdays reached by that date, when generating, judging, and repairing rows.</statement>
<verification>
<criterion>Given a generation, judging, or repair request, when it is sent, then it states the run date and that age rule.</criterion>
</verification>
</requirement>

<requirement id="R-027" priority="should" source="user: web UI theme, 2026-11-30" status="active">
<title>Comic book theme</title>
<statement>The web UI SHOULD present its page as "Canonical Data Maker" in an action comic book style.</statement>
<verification>
<criterion>Given the UI running, when the page loads, then its tab title and its heading read "Canonical Data Maker".</criterion>
<criterion>Given the page, then its background is yellow and its text and elements are red and black, with white only inside speech bubbles and input boxes.</criterion>
<criterion>Given comic book fonts that cannot be loaded, when the page loads, then installed fonts are used in their place.</criterion>
</verification>
</requirement>

<requirement id="R-028" priority="should" source="user: web UI theme, 2026-11-30" status="active">
<title>Characters during a web run</title>
<statement>While a web run is in progress, the web UI SHOULD show on its page the character for each step the run has reached.</statement>
<verification>
<criterion>Given a web run, when a generation request is made, then the page shows Stan Lee.</criterion>
<criterion>Given a web run, when a judging or repair request is made, then the page shows Comic Book Guy judging or repairing to match the request.</criterion>
<criterion>Given a character already shown, when the run moves to another step, then that character stays on the page, uncovered, until the run ends.</criterion>
<criterion>Given a web run with no repair request, then no repair step is shown.</criterion>
<criterion>Given a browser that closes during a web run, when the run ends, then it has run to completion and its CSV can be downloaded.</criterion>
<criterion>Given a web run, when it starts, then the page scrolls to where the characters appear, without waiting for the run to end.</criterion>
<criterion>Given a submitted form, when its page has finished loading, then the results or input errors are in view.</criterion>
</verification>
</requirement>

<requirement id="R-029" priority="should" source="user: web UI theme, 2026-11-30" status="active">
<title>Data quality report</title>
<statement>After each web run, the web UI SHOULD show the DC-03 report as Comic Book Guy's data quality report, with a pedantic remark from him about the rows judged.</statement>
<verification>
<criterion>Given a completed web run, then the data quality report shows every DC-03 field with the values R-021 requires.</criterion>
<criterion>Given a completed web run, then the data quality report shows Comic Book Guy with his remark.</criterion>
<criterion>Given a completed web run, then the remark states the numbers of rows judged and rejected.</criterion>
<criterion>Given a rejected row with a failed check, then the remark names a failed check and a value from such a row.</criterion>
<criterion>Given no rejected rows, then the remark says none were rejected.</criterion>
<criterion>Given a web run, then no model-service request is made for a remark.</criterion>
</verification>
</requirement>

<requirement id="R-030" priority="should" source="user: web UI theme, 2026-11-30" status="active">
<title>Retcon report</title>
<statement>After each web run, the web UI SHOULD show a retcon report of the rejected rows, with a sarcastic remark from Comic Book Guy.</statement>
<verification>
<criterion>Given a run with rejected rows, then the report shows the numbers of rows retconned (their repair was written) and rows dropped, which add up to rows rejected.</criterion>
<criterion>Given a listed rejected row, then it shows its failed checks and its outcome: for a retconned row, the old and new value of each changed field; for a dropped row, why it was dropped.</criterion>
<criterion>Given more than 20 rejected rows, then the report lists the first 20 and says how many more there are.</criterion>
<criterion>Given no rejected rows, then the report says there is nothing to retcon.</criterion>
<criterion>Given a row value holding HTML markup, then the page shows it as text.</criterion>
<criterion>Given a run stopped before a rejected row was repaired, then that row is listed as dropped because the run stopped.</criterion>
<criterion>Given any web run, then the retcon report shows Comic Book Guy with his remark.</criterion>
</verification>
</requirement>

<requirement id="R-031" priority="should" source="user: characters on the page, 2026-11-30" status="active">
<title>Generation report</title>
<statement>After each web run, the web UI SHOULD show Stan Lee with a remark from him about the rows generated.</statement>
<verification>
<criterion>Given a completed web run, then Stan Lee is shown with a remark that states the numbers of rows requested and delivered.</criterion>
<criterion>Given a web run, then no model-service request is made for the remark.</criterion>
</verification>
</requirement>

<requirement id="R-032" priority="should" source="user: L-058, 2026-11-30" status="active">
<title>Errors in character</title>
<statement>When a model-service failure or a quota refusal stops a web run, the web UI SHOULD show the error as a message from the character whose step failed.</statement>
<verification>
<criterion>Given a web run stopped by a failed or refused generation request, then Stan Lee delivers the error.</criterion>
<criterion>Given a web run stopped by a failed or refused judging or repair request, then Comic Book Guy delivers the error.</criterion>
<criterion>Given such a message, then the page also names the cause in plain words, and no model-service request is made for the message.</criterion>
<criterion>Given a web run that completes, including one that recovered under R-024, then no error message is shown.</criterion>
<criterion>Given an error in the form input, then it is shown without a character.</criterion>
</verification>
</requirement>

<requirement id="R-033" priority="should" source="user: telemetry, 2026-11-30" status="active">
<title>Token usage report</title>
<statement>After each web run, the web UI SHOULD show Mr. Burns with a report of the tokens the run used, as counted by the model service.</statement>
<verification>
<criterion>Given a web run, then the report shows for generating, judging, and repairing, and for the run as a whole, the requests made and the input, output, thinking, and total tokens counted.</criterion>
<criterion>Given a reply that cannot be used (blocked, cut off, or unreadable) but carries token counts, then those tokens are included.</criterion>
<criterion>Given a request that returns no token count, such as a refused one, then it is counted as a request and adds no tokens.</criterion>
<criterion>Given a run stopped by a failure or a quota refusal, then the report shows the usage up to the stop.</criterion>
<criterion>Given two web runs, then each report shows only its own run's usage.</criterion>
<criterion>Given a web run, then Mr. Burns makes a remark that states the run's total tokens, and no model-service request is made for it.</criterion>
</verification>
</requirement>

<requirement id="R-034" priority="should" source="user: primary key fix, 2026-12-23" status="active">
<title>Primary key column</title>
<statement>The tool SHOULD support a primary_key schema type whose values are generated locally as contiguous integers starting at 1 across delivered rows, rather than by the language model.</statement>
<verification>
<criterion>Given a schema containing one primary_key field and N=120, when the run completes with 120 delivered rows, then the primary_key column holds 1 through 120 in order without resetting after batch boundaries.</criterion>
<criterion>Given a schema with more than one primary_key field or only a primary_key field, when the tool is run, then it exits non-zero, prints a message naming the field, and writes no CSV.</criterion>
<criterion>Given a run with a primary_key field where some rows are dropped or repaired, when the run completes, then the delivered rows carry contiguous 1..delivered primary_key values and no primary_key field is sent to the model service.</criterion>
<criterion>Given a run stopped by a quota refusal or recovered under R-024, when the run ends, then the delivered rows carry contiguous 1..delivered primary_key values.</criterion>
</verification>
</requirement>

<requirement id="R-035" priority="should" source="user: web column builder, 2026-12-23" status="active">
<title>Web UI column builder</title>
<statement>The web UI SHOULD accept schema columns through repeatable rows with a column name text field, a data type dropdown covering DC-01 types, and controls to add and remove columns.</statement>
<verification>
<criterion>Given the web UI loaded at /, then the form shows a column name input, a data type dropdown with every DC-01 type, a button to add another column, and a button to remove a column.</criterion>
<criterion>Given a submitted web form with blank column names, then the UI rejects it under R-002 with no model calls.</criterion>
<criterion>Given a submitted web form that fails validation, then the page preserves the entered description, column names, selected data types, and row count, escaped as text.</criterion>
<criterion>Given a submitted web form with multiple columns including primary_key and datetime, then the downloadable CSV uses those column names in order with contiguous primary_key values.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Schema: an ordered list of fields; each has a unique name (compared exactly, including letter case) and one type from {string, integer, decimal, boolean, date, datetime, primary_key}. At most one primary_key field is allowed, and at least one non-primary_key field is required. No ranges or distributions; those appear optionally in the domain description. Supplied as a file path or inline on the CLI, or via the column builder in the web UI; the printed suggestion (R-017) uses the inline form.</contract>
<contract id="DC-02">CSV output: header line of schema field names in schema order, then one line per row. Date as YYYY-MM-DD; datetime as YYYY-MM-DDTHH:MM:SS; boolean as true/false; decimal as a plain number with no thousands separator; primary_key as sequential integers starting at 1 across delivered rows. Overwritten on each run to the same path.</contract>
<contract id="DC-03">Run report: rows requested; rows delivered; failure counts for schema validation and realism checks (a), (b), (c), where a row failing several checks counts once under each; rows judged, rows rejected, sample rate. Plain text; file path derived from the CSV path, overwritten each run.</contract>
</data_contracts>

<non_goals>
<item>Hosted synthetic-data service (F-16): build chosen over buy.</item>
<item>Cross-table relationship check (d) (F-18): single table this run.</item>
<item>External data sources as input (F-19): rows come from the model only.</item>
<item>Replacement rows for dropped rows, other than the R-024 regeneration: a run may deliver fewer than N.</item>
<item>Repair of rows that fail schema validation: they are dropped; the fixer handles judge rejections only.</item>
<item>Re-judging repaired rows: repaired rows get schema validation only.</item>
<item>Schema suggestion in the web UI: CLI only.</item>
<item>Checking where a web request comes from: the UI runs locally only, so the user accepts that another page in a browser on this machine may submit the form.</item>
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
<constraint basis="chosen" area="working">Agent persona names (Stan Lee, Comic Book Guy) stay in the public repo.</constraint>
<constraint basis="given" area="working">BRAINSTORM.md is archived: excluded from downstream stages and from publication.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Sample rate is fixed once, from the first 100 schema-valid rows.</assumption>
<assumption status="confirmed">Quota or rate-limit stop writes validated rows and exits non-zero.</assumption>
<assumption status="confirmed">Repaired rows get schema validation only; one repair attempt per rejected row.</assumption>
<assumption status="confirmed">Missing ranges fall back to the model's own knowledge.</assumption>
<assumption status="confirmed">Actors are the CLI developer, the local web UI developer, and the model service.</assumption>
<assumption status="confirmed">Schema suggestion is CLI-only.</assumption>
<assumption status="confirmed">Known limitation: an age may be one year high before the birthday is reached, and the judge may pass such a row.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Generated PII-shaped values may collide with real people's data. Is any guard needed at T1?</question>
<question blocks="design">R-012 and R-013 criteria depend on model verdicts; how tests supply fixed rows to the judge and fixer.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-11-29" r_ids="R-001 to R-022">Initial spec from kickoff handoff packet.</entry>
<entry version="0.2" date="2026-11-29">Appetite raised to 11 hours max, 5–6 sessions of about 2 hours; full plan sized at 5.5 sessions (design stage).</entry>
<entry version="0.3" date="2026-11-29">Design stage (D5): appended chosen technical constraint "Model client library is google-genai (Python SDK)." per DESIGN D-002.</entry>
<entry version="0.4" date="2026-11-30" r_ids="R-001, R-002, R-006, R-007, R-010, R-011, R-013 to R-017, R-019 to R-021, R-023 to R-026">After the trim review: stated behavior already built (R-023, R-026, and amended requirements); added regeneration after a failed judging request (R-024, with a tier deviation) and a single web server (R-025); recorded the age limitation and the unchecked web request origin.</entry>
<entry version="0.5" date="2026-11-30" r_ids="R-027 to R-030">Added the web UI comic book theme, the characters shown during a run, the data quality report, and the retcon report.</entry>
<entry version="0.6" date="2026-11-30" r_ids="R-028 to R-031">After a live run: the characters stay on the page instead of passing one over another; the reports show Comic Book Guy; added Stan Lee's generation report (R-031).</entry>
<entry version="0.7" date="2026-11-30" r_ids="R-023, R-032">L-058: an unreadable model response is a model-service failure (R-023); a stopped web run reports its error in a character's voice (R-032).</entry>
<entry version="0.8" date="2026-11-30" r_ids="R-033">Added the web token usage report delivered by Mr. Burns (R-033).</entry>
<entry version="0.9" date="2026-12-01" r_ids="R-028">Stated the web page scrolling already built.</entry>
<entry version="0.10" date="2026-12-23" r_ids="R-002, R-005, R-019, R-034, R-035">Added datetime and locally numbered primary_key types (DC-01, DC-02, R-034), and replaced the web UI schema textarea with a dynamic column builder (R-035).</entry>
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
