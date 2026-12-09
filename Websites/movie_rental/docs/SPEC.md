<requirements_spec source="user_chat" version="1.0" project="Blockbuster vs. Hollywood Video">

<goal>
<idea>A retro 1990s/2000s split-screen video store inventory lookup terminal that joins two separate company CSV catalogs in the browser.</idea>
<problem>The owner wants a standout portfolio piece demonstrating both front-end craft and client-side data engineering (RFC-4180 CSV parsing, dirty-data handling, and an O(N+M) hash join) in pure HTML, CSS, and Vanilla JavaScript without frameworks or libraries.</problem>
<success>Every active requirement is verified in modern desktop and mobile browsers served over HTTP; both 1.4 MB CSV catalogs (~20,414 rows each) load, parse, and join cleanly with zero third-party JavaScript.</success>
<actors>
<actor>The owner, showcasing the app in a developer portfolio.</actor>
<actor>Hiring managers, engineers, and visitors exploring the published site.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="user" status="active">
<title>Boot-time catalog loading</title>
<statement>The application MUST automatically load both company CSV catalogs on launch without requiring the user to upload files.</statement>
<verification>
<criterion>Given the app is served over HTTP alongside blockbuster.csv and hollywood.csv, when the page loads, then both files are fetched and joined automatically.</criterion>
<criterion>Given both CSVs load successfully, when initialization finishes, then the telemetry strip displays LIVE CSV mode.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Quote-aware CSV parsing</title>
<statement>The parser MUST correctly read RFC-4180 CSV fields containing embedded commas, double quotes, and CRLF or LF line endings.</statement>
<verification>
<criterion>Given a row with a comma inside a quoted title (e.g., "Nana, the True Key of Pleasure"), when parsed, then the title remains a single field and subsequent columns do not shift.</criterion>
<criterion>Given a row with a comma inside a quoted tagline (e.g., Forrest Gump), when parsed, then the tagline and quantity columns align accurately.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>Natural-key hash join across mismatched schemas</title>
<statement>The application MUST join the two catalogs in memory using normalized movie title and release date rather than company-specific IDs.</statement>
<verification>
<criterion>Given blockbuster.csv (BB_ID, Blockbuster_qty) and hollywood.csv (HW_ID, Quantity), when joined, then matching movies display both chains' IDs and quantities side by side.</criterion>
<criterion>Given two different movies sharing a title across different years (e.g., Hamlet 1969 and Hamlet 1980), when joined, then both remain distinct records in the catalog.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Dirty-data resilience</title>
<statement>The ETL pipeline MUST handle duplicate rows, missing IDs, missing or zero runtimes, blank taglines, and zero-stock rows without failing or displaying undefined/NaN.</statement>
<verification>
<criterion>Given duplicate (title, release_date) rows in either CSV, when joined, then duplicates are collapsed and counted in the telemetry strip.</criterion>
<criterion>Given a row with a blank HW_ID or BB_ID, when displayed, then the ID badge shows UNASSIGNED.</criterion>
<criterion>Given a row with a blank or 0 runtime, when displayed, then runtime shows N/A.</criterion>
<criterion>Given a row with a blank tagline, when selected, then the stage shows "No tagline on file".</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>2010 store-closure cutoff</title>
<statement>The application MUST exclude movies released after 2010 and return zero inventory records for post-2010 queries.</statement>
<verification>
<criterion>Given a year filter greater than 2010 (e.g., 2014), when entered, then zero records are returned and the STORE CLOSED — 2010 CUTOFF notice appears.</criterion>
<criterion>Given a search query for a post-2010 year or well-known post-2010 title (e.g., Interstellar, Barbie), when entered, then zero records are returned and the STORE CLOSED — 2010 CUTOFF notice appears.</criterion>
<criterion>Given a query for a 2010 title (e.g., Inception), when entered, then matching inventory records are returned normally.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Unified search and year filtering</title>
<statement>The user MUST be able to search by movie title or tagline and filter by release year.</statement>
<verification>
<criterion>Given a loaded catalog, when I type "The Matrix" in the search bar, then matching rows appear in the results table and the top match populates the comparison stage.</criterion>
<criterion>Given a loaded catalog, when I enter "1994" in the year field, then only 1994 releases appear.</criterion>
<criterion>Given active search or filter inputs, when I click Reset, then all inputs clear and the full catalog view returns.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Catalog filter pills</title>
<statement>The application MUST provide one-click filter pills for inventory status and era.</statement>
<verification>
<criterion>Given the catalog is loaded, when I select "Blockbuster Only (HW Out)", then only titles with Blockbuster_qty > 0 and Hollywood Quantity = 0 appear.</criterion>
<criterion>Given the catalog is loaded, when I select "Out of Stock", then only titles with 0 stock at one or both chains appear.</criterion>
<criterion>Given the catalog is loaded, when I select "1990s", then only titles released from 1990 through 1999 appear.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="should" source="user" status="active">
<title>Quick-try search chips</title>
<statement>The search console SHOULD provide quick-try chips to let visitors immediately test key scenarios (remakes, exclusives, commas, and the 2010 cutoff).</statement>
<verification>
<criterion>Given the search console, when I click the "Hamlet" chip, then multiple Hamlet releases appear in the results table.</criterion>
<criterion>Given the search console, when I click the "2014" chip, then the 2010 store-closure cutoff banner appears.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="user" status="active">
<title>Split-screen brand comparison stage</title>
<statement>The selected movie MUST be displayed in a split-screen head-to-head stage using Blockbuster Video's blue/yellow visual identity on the left and Hollywood Video's red/gold visual identity on the right.</statement>
<verification>
<criterion>Given a selected movie on a desktop viewport, when viewed, then Blockbuster appears on the left (blue/yellow ticket-stub motif) and Hollywood Video appears on the right (red/gold marquee motif) separated by a VS badge.</criterion>
<criterion>Given a selected movie, when viewed, then each side shows its store ID, shelf quantity, stock status badge (IN STOCK, LOW STOCK, or OUT OF STOCK), and relative share bar.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="user" status="active">
<title>Interactive results terminal</title>
<statement>Matching movies MUST be listed in a high-contrast results table where clicking any row updates the split comparison stage.</statement>
<verification>
<criterion>Given multiple search matches, when I click a row in the table, then that row highlights as selected and the split comparison stage updates to that movie.</criterion>
<criterion>Given more than 50 matches, when rendered, then the table caps DOM output at the top 50 rows while reporting the total match count in the header.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="user" status="active">
<title>Live ETL telemetry strip</title>
<statement>The footer MUST display live ETL metrics from the most recent parse and join run.</statement>
<verification>
<criterion>Given the catalog has loaded, when I inspect the footer strip, then I see the data mode, total joined titles, collapsed duplicates, missing IDs handled, zero-stock flags, and parse+join duration in milliseconds.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="user" status="active">
<title>Graceful offline / file:// fallback</title>
<statement>If automatic CSV fetching fails (such as over file:// or in a sandbox), the application MUST fall back to an embedded sample dataset and offer a local file loader.</statement>
<verification>
<criterion>Given index.html is opened directly via file://, when the page loads, then it falls back to the 25-row sample dataset and displays PREVIEW SAMPLE in the telemetry strip.</criterion>
<criterion>Given I click "Load Local CSVs" and choose blockbuster.csv and hollywood.csv, when I run the join, then the full datasets load and the telemetry strip switches to LIVE CSV.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="must" source="user" status="active">
<title>Responsive layout</title>
<statement>The split-screen comparison stage and search controls MUST adapt cleanly to narrow viewports without horizontal page overflow.</statement>
<verification>
<criterion>Given a viewport narrower than 820 px, when viewed, then the Blockbuster and Hollywood panels stack vertically and the results table scrolls horizontally within its own container.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">blockbuster.csv: UTF-8 CSV with columns BB_ID, title, release_date, runtime, tagline, Blockbuster_qty (20,414 rows, 1945–2010).</contract>
<contract id="DC-02">hollywood.csv: UTF-8 CSV with columns HW_ID, title, release_date, runtime, tagline, Quantity (20,414 rows, 1945–2010, rescaled to match Blockbuster's inventory distribution while preserving 32 zero-stock rows and dirty-data quirks).</contract>
<contract id="DC-03">Joined in-memory record: composite key normalized(title) + '|' + isoDate, coalesced title/tagline/runtime, and paired store fields (bbId, bbQty, hwId, hwQty).</contract>
</data_contracts>

<non_goals>
<item>Backend server or database: all CSV parsing, joining, and filtering happen client-side.</item>
<item>Post-2010 catalog support: movies after 2010 are intentionally excluded to match both chains' historical 2010 closures.</item>
<item>Full plot overviews: excluded to keep CSV payloads around 1.4 MB each (~2.9 MB combined) rather than 8 MB+.</item>
<item>User accounts, rentals, or checkout flows: read-only inventory lookup only.</item>
</non_goals>

<later>
<item priority="could">Split single-file index.html into separate index.html, styles.css, and native ES module JS files for GitHub readability.</item>
<item priority="could">Add column sorting and CSV export for filtered search results.</item>
<item priority="could">Offload CSV parsing to a Web Worker if catalog size ever exceeds 10 MB.</item>
</later>

<constraints>
<constraint basis="given" area="technical">Pure HTML, CSS, and Vanilla JavaScript only. No frameworks, bundlers, or third-party JavaScript libraries.</constraint>
<constraint basis="given" area="technical">Single self-contained index.html for the current build, alongside blockbuster.csv and hollywood.csv.</constraint>
<constraint basis="chosen" area="technical">Join complexity MUST be O(N + M) using native JavaScript Map indexing; nested O(N * M) loops are forbidden.</constraint>
<constraint basis="chosen" area="technical">Search input is debounced (100 ms) and table rendering uses DocumentFragment capped at 50 rows to prevent main-thread jank.</constraint>
<constraint basis="chosen" area="technical">CSV payloads stay under ~2 MB per file so boot-time fetch and parse remain fast on desktop and mobile.</constraint>
<constraint basis="chosen" area="environment">Local development serves the project folder via python -m http.server (or VS Code Live Server) to avoid file:// CORS blocks.</constraint>
<constraint basis="chosen" area="environment">Static hosting compatible (e.g., GitHub Pages, Netlify, or Vercel) with zero server-side code.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Dirty production data (9 duplicate rows, 5 missing HW_IDs, 1 missing runtime, 32 zero-stock Hollywood rows) is intentionally kept in the CSVs to demonstrate defensive ETL.</assumption>
<assumption status="confirmed">External Google Fonts (Anton, Limelight, Space Mono, Inter) are used for retro brand styling with local system fallbacks.</assumption>
<assumption status="confirmed">Hollywood Video's quantities are rescaled (hollywood_v2.csv -> hollywood.csv) so head-to-head shelf comparisons are balanced rather than 0–30 vs. 0–14,075.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="nothing">Whether to split index.html into modular files (index.html, styles.css, app.js) before publishing to GitHub.</question>
<question blocks="nothing">Whether to self-host the display fonts locally for full offline resilience.</question>
</open_questions>

<change_log>
<entry version="1.0" date="2026-12-09" r_ids="R-001 to R-013">Initial approved specification capturing the front-loaded 1945–2010 Blockbuster vs. Hollywood Video lookup terminal, dirty-data-resilient O(N+M) hash join, and 2010 store-closure cutoff.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-09">
<check n="1" result="pass">Derived directly from the owner's requirements, data audits, and implemented application.</check>
<check n="2" result="pass">All verification criteria follow Given / when / then structure.</check>
<check n="3" result="pass">All criteria use observable UI and data outcomes.</check>
<check n="4" result="pass">Implementation details are scoped to constraints and data contracts.</check>
<check n="5" result="pass">Four explicit non-goals defined.</check>
<check n="6" result="pass">All discussed features, data quirks, and trade-offs are placed in requirements, constraints, non_goals, later, or open_questions.</check>
<check n="7" result="pass">Every constraint has a recorded basis and area.</check>
<check n="8" result="pass">No open question blocks an active requirement.</check>
<check n="9" result="pass">Assumptions match owner decisions from the build session.</check>
<summary>13 requirements: 12 must, 1 should. T1, public. Musts cover boot-time CSV loading, RFC-4180 parsing, O(N+M) natural-key hash joining, dirty-data resilience, the 2010 store-closure cutoff, search/filtering, split-screen brand UI, interactive results terminal, ETL telemetry, file:// fallback, and responsive layout. Quick-try chips are should. Backends, post-2010 catalogs, 8 MB plot overviews, and checkout flows are excluded.</summary>
</gate_report>

</requirements_spec>