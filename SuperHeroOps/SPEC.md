<requirements_spec source="reconciled_truth" version="1.5" project="SuperHeroOps">
  <goal>
    <idea>A Blazor Server portfolio web application that pairs real trailing-90-day Chicago crime statistics with a seeded superhero dataset, a deterministic synthetic intervention-scoring model, and per-hero LLM narrative reports.</idea>
    <problem>Portfolio reviewers and local users browse verifiable Chicago Police Department crime statistics across all 77 community areas and explore clearly separated, fictional superhero deployment scenarios without conflating real crime data with synthetic projections.</problem>
    <success>Clean local stack run (docker compose up, crime ingestion, web startup, full 3-step browser walkthrough on Gemini with working completion state and cached recall), all automated unit tests passing across Core and Data/Web services, and zero dead template artifacts or undocumented discrepancies.</success>
    <actors>
      <actor>Web user (interactive browser session browsing neighborhoods, selecting heroes, and viewing modeled effects and reports)</actor>
      <actor>Local operator (runs Docker PostgreSQL, crime ingestion CLI, optional hero ingestion CLI, and Blazor Server app)</actor>
      <actor>Chicago Data Portal Socrata SODA API (external source of trailing-90-day crime incidents, dataset ijzp-q8t2)</actor>
      <actor>SuperheroAPI (external build-time source of hero powerstats and biographical data)</actor>
      <actor>Google Gemini OpenAI-compatible chat completions API (external LLM generating structured JSON hero reports)</actor>
    </actors>
  </goal>
  <tier visibility="public">T1; tier rules apply by reference. <deviation>Bounded retries retained for Socrata, SuperheroAPI, and single 2xx-only malformed-JSON retry for Gemini (DEC-2, DEC-4, DEC-5); repo-root .env file loading retained for local setup ergonomics (DEC-10).</deviation></tier>
  <requirements>
    <requirement id="R-001" priority="must" source="FR-001" status="active" origin="code">
      <title>Categorize raw IUCR primary crime types into six scoring buckets</title>
      <statement>The system MUST map BATTERY, ASSAULT, and ROBBERY to Violent; THEFT, BURGLARY, and MOTOR VEHICLE THEFT to Property; CRIMINAL DAMAGE to CriminalDamage; NARCOTICS to Narcotics; WEAPONS VIOLATION to WeaponsViolation; and DECEPTIVE PRACTICE to DeceptivePractice, case-insensitively.</statement>
      <verification>
        <criterion>Given each of the 10 mapped IUCR primary crime types in any letter casing, when categorized, then the system returns the corresponding CrimeCategory enum value.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#the-intervention-scoring-model"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:Categorize"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:Categorize_R001_MapsKnownPrimaryTypesToExpectedCategory"/>
    </requirement>
    <requirement id="R-002" priority="must" source="FR-002" status="active" origin="code">
      <title>Exclude sexual-violence and unmapped crime types from scoring</title>
      <statement>The system MUST return null from categorization for unmapped primary crime types—including CRIMINAL SEXUAL ASSAULT, SEX OFFENSE, OTHER OFFENSE, CRIMINAL TRESPASS, PUBLIC PEACE VIOLATION, and unknown strings—so they remain counted in real neighborhood breakdowns without receiving a projected hero effect.</statement>
      <verification>
        <criterion>Given CRIMINAL SEXUAL ASSAULT, SEX OFFENSE, OTHER OFFENSE, CRIMINAL TRESPASS, PUBLIC PEACE VIOLATION, or an unknown string, when categorized, then the categorizer returns null and the category is omitted from projected-effect scoring while still counted in area totals.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#the-intervention-scoring-model"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:Categorize"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/DeploymentScores.cs:ComputeAsync"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:Categorize_R002_ReturnsNullForUnmappedPrimaryTypes"/>
    </requirement>
    <requirement id="R-003" priority="must" source="FR-003" status="active" origin="code">
      <title>Compute category-weighted raw hero scores from powerstats</title>
      <statement>The system MUST compute a hero's raw score for a scored crime category by summing that category's configured powerstats (Violent: strength+combat+durability; Property: speed+intelligence; CriminalDamage: speed+power; Narcotics: intelligence+power; WeaponsViolation: combat+strength; DeceptivePractice: intelligence).</statement>
      <verification>
        <criterion>Given a hero with known powerstats and any of the six scored crime categories, when RawScore is computed, then the result equals the exact sum of the stats configured for that category and ignores all other stats.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#the-intervention-scoring-model"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:WeightsByCategory"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:RawScore"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:RawScore_R003_SumsConfiguredPowerstatsPerCategory"/>
    </requirement>
    <requirement id="R-004" priority="must" source="FR-004" status="active" origin="code">
      <title>Normalize raw hero scores 0-100 relative to the seeded roster</title>
      <statement>The system MUST normalize each hero's raw category score to 0-100 by dividing by the highest raw score in the full seeded roster, returning 0 for all heroes if the roster maximum is non-positive and an empty map for an empty roster.</statement>
      <verification>
        <criterion>Given a hero roster and a crime category, when NormalizeRoster runs, then the top-scoring hero (and any ties) scores 100.0, lower heroes scale proportionally to the roster maximum, an all-zero roster returns 0.0 without divide-by-zero, and an empty roster returns an empty dictionary.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#the-intervention-scoring-model"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:NormalizeRoster"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:NormalizeRoster_R004_ScalesToRosterBest"/>
    </requirement>
    <requirement id="R-005" priority="must" source="FR-005" status="active" origin="code">
      <title>Map normalized scores linearly to a capped 40% projected effect</title>
      <statement>The system MUST clamp normalized scores to [0, 100] and map them linearly onto an illustrative projected effect percentage capped at 40.0%.</statement>
      <verification>
        <criterion>Given normalized scores of -10, 0, 50, 100, and 150, when ProjectedEffectPercent runs, then the outputs are 0.0, 0.0, 20.0, 40.0, and 40.0 respectively.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#the-intervention-scoring-model"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:MaxEffectCeilingPercent"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:ProjectedEffectPercent"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:ProjectedEffectPercent_R005_IsLinearUpToCeiling"/>
    </requirement>
    <requirement id="R-006" priority="must" source="FR-006" status="active" origin="code">
      <title>Inject fixed fiction disclaimer into every generated report narrative</title>
      <statement>The system MUST append the fixed ASCII-hyphen disclaimer ("This is a modeling exercise using fictional characters - not a policy forecast.") via code to every generated report narrative (including null or blank text) before persisting or returning it.</statement>
      <verification>
        <criterion>Given any non-empty, empty, whitespace, or null narrative string, when HeroReportDisclaimer.AppendTo runs, then the returned text ends verbatim with HeroReportDisclaimer.Text.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#designarchitecture"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Reports/HeroReportDisclaimer.cs:AppendTo"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GenerateAsync"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/HeroReportDisclaimerTests.cs:AppendTo_R006_EndsEveryNarrativeWithDisclaimer"/>
    </requirement>
    <requirement id="R-007" priority="should" source="FR-007" status="active" origin="code">
      <title>Snapshot superhero roster safely from SuperheroAPI to seed-data/heroes.json</title>
      <statement>Given SUPERHERO_API_TOKEN in the environment, the hero ingestion CLI SHOULD fetch IDs 1-731 from SuperheroAPI paced at 1.1s/request with bounded retry, drop records missing integer powerstats, normalize biographical fields and leading-hyphen markers, and write seed-data/heroes.json only when fetchErrors equals 0 and at least one hero was kept; otherwise it names the cause, leaves seed-data/heroes.json untouched, and exits non-zero (as it also does when the token is unset).</statement>
      <verification>
        <criterion>Given an unset SUPERHERO_API_TOKEN or a failed/partial fetch run, when hero ingestion runs, then it exits non-zero and leaves the existing seed-data/heroes.json untouched.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#heroes-a-build-time-snapshot-not-a-runtime-dependency"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:FetchHeroRosterAsync"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:TryFromApiResponse"/>
    </requirement>
    <requirement id="R-008" priority="must" source="FR-008" status="active" origin="code">
      <title>Transactionally ingest trailing 90 days of Chicago crime data and clear stale synthetic rows</title>
      <statement>The crime ingestion CLI MUST fetch trailing-90-day records from Socrata dataset ijzp-q8t2 (5000/page, bounded retry on transient errors only with JsonException handled and no trailing sleep, optional SOCRATA_APP_TOKEN), drop rows missing required fields or valid community area IDs, apply migrations, idempotently seed all 77 fixed community areas, and inside a single database transaction clear intervention_scores, hero_reports, and crime_incidents before inserting the fresh incidents in 2000-row batches.</statement>
      <verification>
        <criterion>Given a valid Socrata pull, when crime ingestion runs against PostgreSQL, then all 77 community areas exist, crime_incidents contains only the newly fetched trailing-90-day rows, and stale intervention_scores and hero_reports rows are cleared atomically.</criterion>
        <criterion>Given a database write failure during batch insertion, when the transaction rolls back, then prior crime_incidents rows remain intact rather than deleted or partially populated.</criterion>
        <criterion>Given mocked Socrata responses (a 503 then a 200, malformed JSON then a 200, and a 404), when a page is fetched with retry, then the 503 and the malformed JSON are retried and succeed on the second call, and the 404 returns no page after a single call.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#crime-a-bounded-real-pull-into-postgres"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:FetchAllPagesAsync"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:ReloadIncidentsAsync"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/ChicagoCommunityAreas.cs:All"/>
    </requirement>
    <requirement id="R-009" priority="must" source="FR-009" status="active" origin="code">
      <title>Load repo-root .env variables without overriding shell environment and document all env vars</title>
      <statement>At startup of the web app and both ingestion CLIs, the system MUST locate the repo root by walking upward from AppContext.BaseDirectory until SuperHeroOps.slnx is found (returning silently if no root or .env file exists) so .env loads regardless of current working directory, load KEY=VALUE pairs from that .env file without overriding variables already set in the process environment, and .env.example MUST document all supported environment variables including GEMINI_MODEL.</statement>
      <verification>
        <criterion>Given a .env file containing a key both set and unset in the process environment, when EnvFileLoader runs in unit tests, then the unset variable is loaded and the pre-set shell variable retains its original value.</criterion>
        <criterion>Given .env.example in the project root, when inspected, then SUPERHERO_API_TOKEN, GEMINI_API_KEY, GEMINI_MODEL, SOCRATA_APP_TOKEN, and SUPERHEROOPS_DB_CONNECTION are all documented.</criterion>
        <criterion>Given an entry point launched from a working directory outside the repo root, when EnvFileLoader.LoadFromRepoRootIfPresent runs, then it resolves .env upward from AppContext.BaseDirectory via SuperHeroOps.slnx rather than the current working directory.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#configuration"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:LoadFromRepoRootIfPresent"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:LoadEnvFileIfPresent"/>
      <evidence kind="code" ref=".env.example"/>
    </requirement>
    <requirement id="R-010" priority="must" source="FR-010" status="active" origin="code">
      <title>Apply database migrations and idempotently seed heroes on web startup</title>
      <statement>When the web application starts, it MUST apply pending EF Core migrations and, if the heroes table is empty, locate seed-data/heroes.json by walking upward from AppContext.BaseDirectory rather than relying on the current working directory (throwing an explicit error if not found) and deserialize it into the heroes table without duplicating rows on subsequent restarts.</statement>
      <verification>
        <criterion>Given an empty PostgreSQL database, when SuperHeroOps.Web starts twice in succession, then migrations apply cleanly and the heroes table contains exactly 566 rows after both startups.</criterion>
        <criterion>Given an empty PostgreSQL database and a working directory outside the repo root, when HeroSeedLoader.LoadIfEmptyAsync runs, then it locates seed-data/heroes.json upward from AppContext.BaseDirectory and seeds all 566 heroes.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#quick-start"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:LoadIfEmptyAsync"/>
    </requirement>
    <requirement id="R-011" priority="must" source="FR-011" status="active" origin="code">
      <title>Display sortable table of all 77 Chicago community areas</title>
      <statement>Given a request to /, the web app MUST display all 77 seeded community areas with total incident count, arrest count, and arrest rate (0.0% when incidents equal zero), defaulting to total incidents descending and toggling ascending/descending sort on column header click.</statement>
      <verification>
        <criterion>Given seeded community areas and crime incidents, when a user loads / and clicks each column header, then all 77 rows render (including zero-incident areas at 0.0%) and re-sort ascending/descending by Name, Total Incidents, Arrests, and Arrest Rate.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#description"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/Home.razor"/>
    </requirement>
    <requirement id="R-012" priority="must" source="FR-012" status="active" origin="code">
      <title>Display neighborhood crime-type breakdown and deploy link</title>
      <statement>Given a request to /neighborhoods/{Id}, the web app MUST display a not-found notice for unknown IDs, or show the area's total incidents, arrests, arrest rate, a link to /heroes/{Id}, and a table of all raw IUCR primary crime types ordered by incident count descending.</statement>
      <verification>
        <criterion>Given a valid community area ID and an invalid ID (e.g., 999), when a user visits /neighborhoods/{Id}, then the valid area shows all raw primary types summing to the area total with a link to /heroes/{Id}, and the invalid ID displays the not-found message.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#description"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor"/>
    </requirement>
    <requirement id="R-013" priority="must" source="FR-013" status="active" origin="code">
      <title>Select heroes via autocomplete search, full checklist, and persistent deployment cart</title>
      <statement>Given a request to /heroes/{AreaId}, the web app MUST display a Deployment Cart (capped at 4 heroes, carried via heroIds query parameters across searches and views, with a per-hero remove control on each cart entry and a Clear action that empties the cart), default to a case-insensitive substring search across Name, FullName, Aliases, and Publisher with up to 8 live autocomplete suggestions (clicking a suggestion or submitting navigates to /heroes/{AreaId}/results?q=... while preserving cart heroes), and provide a Browse Full Checklist toggle beside the Search button that shows or hides, below the always-visible search field, a 30-per-page paginated full roster checklist with Add to Deployment / Remove controls navigating selected cart hero IDs to /deploy/{AreaId}/details?heroIds=....</statement>
      <verification>
        <criterion>Given a valid area ID on /heroes/{AreaId}, when a user types a query and clicks an autocomplete suggestion or submits, or opens Browse Full Checklist and adds/removes heroes up to the 4-hero cap, then search preserves the cart in /heroes/{AreaId}/results?q=... and checklist deployment navigates to /deploy/{AreaId}/details?heroIds=....</criterion>
      </verification>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor"/>
      <evidence kind="git" ref="94c5be1"/>
    </requirement>
    <requirement id="R-014" priority="must" source="FR-014" status="active" origin="code">
      <title>Display filtered hero search results with persistent deployment cart</title>
      <statement>Given a request to /heroes/{AreaId}/results?q=..., the web app MUST display the active Deployment Cart (up to 4 heroes), matching heroes with powerstats and Add to Deployment / Remove buttons (or empty-query / no-match alerts), links back to search preserving cart heroIds so users can combine multiple searches, and Deploy Selected Heroes navigation to /deploy/{AreaId}/details?heroIds=....</statement>
      <verification>
        <criterion>Given matching, non-matching, and blank query strings on /heroes/{AreaId}/results with existing cart heroIds, when heroes are added to the cart, then alerts render for blank/no-match queries, Search More Heroes preserves the cart, and Deploy Selected Heroes navigates to /deploy/{AreaId}/details with the combined heroIds.</criterion>
      </verification>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor"/>
      <evidence kind="git" ref="94c5be1"/>
    </requirement>
    <requirement id="R-015" priority="must" source="FR-015" status="active" origin="code">
      <title>Display Step 1 hero biographical detail cards prior to synthetic boundary</title>
      <statement>Given a request to /deploy/{AreaId}/details?heroIds=..., the web app MUST enforce the maximum 4-hero cap, display side-by-side cards of 13 biographical fields per selected hero that share the page width equally (full width for 1 hero, 1/2 for 2, 1/3 for 3, 1/4 for 4, wrapping to fewer columns on narrow screens), rendering "—" for missing values, prior to any synthetic output, and provide navigation to /deploy/{AreaId}/compare?heroIds=....</statement>
      <verification>
        <criterion>Given one or more valid heroIds on /deploy/{AreaId}/details, when rendered, then up to 4 hero cards display all 13 biographical fields with "—" for null values, in the column layout class matching the hero count, and Next navigates to /deploy/{AreaId}/compare with the same heroIds.</criterion>
      </verification>
      <evidence kind="doc" ref="docs/EngineeringLog.md"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor"/>
    </requirement>
    <requirement id="R-016" priority="must" source="FR-016" status="active" origin="code">
      <title>Display synthetic boundary and safely upsert intervention scores on Step 2</title>
      <statement>Given a request to /deploy/{AreaId}/compare?heroIds=..., the web app MUST enforce the maximum 4-hero cap, display the "Simulated Intervention Model" banner, compute roster-normalized scores and projected effect percentages for scoreable categories present in the area, upsert InterventionScore rows once per interactive load (guarded against SSR prerender double-writes, backed by a composite UNIQUE index on (community_area_id, hero_id, crime_category), and using a batched lookup rather than N+1 queries), and render the comparison table. When the area has zero incidents in any scoreable crime category, display an explicit "No scoreable crime categories" notice instead of an empty table and persist zero InterventionScore rows.</statement>
      <verification>
        <criterion>Given a fresh navigation to /deploy/{AreaId}/compare?heroIds=70&amp;heroIds=1, when the page loads, then the synthetic banner and exact roster-normalized percentages render, InterventionScore rows are written once without prerender duplication, and the database rejects duplicate (community_area_id, hero_id, crime_category) rows.</criterion>
        <criterion>Given a community area whose 90-day incidents fall only in unmapped crime types (or zero incidents), when /deploy/{AreaId}/compare?heroIds=... loads, then the synthetic banner and "No scoreable crime categories" notice render with no comparison table and zero InterventionScore rows persisted.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#description"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/>
    </requirement>
    <requirement id="R-017" priority="must" source="FR-017" status="active" origin="code">
      <title>Recall cached reports, automatically generate uncached Gemini reports, and render dynamic-width columns on Step 3</title>
      <statement>Given a request to /deploy/{AreaId}/reports?heroIds=..., the web app MUST enforce a maximum cap of 4 heroIds, ensure InterventionScore rows exist before generation, load any cached HeroReport rows from PostgreSQL (backed by a composite UNIQUE index on (community_area_id, hero_id)) with zero LLM calls, automatically generate reports via GeminiHeroReportService for any uncached selected heroes after interactive rendering starts (guarded against SSR prerender double-calls) with no manual Regenerate button, and render report cards in a dynamic grid (full width for 1 hero, 1/2 for 2, 1/3 for 3, 1/4 for 4)—where GeminiHeroReportService MUST short-circuit when GEMINI_API_KEY is unset, enforce a 30-second HttpClient timeout, log sanitized status/exception details via ILogger without key or prompt leakage, retry once only on malformed/incomplete JSON from a 2xx response, append the fixed disclaimer, upsert the text-typed HeroReport, and re-render the finished status banner cleanly. The page MUST also render a "Start New Analysis" link to / at the bottom of the page.</statement>
      <verification>
        <criterion>Given a URL with more than 4 heroIds or direct navigation without persisted InterventionScores, when /deploy/{AreaId}/reports loads interactively, then selection is capped at 4, no Regenerate button renders, cached HeroReports display immediately without calling Gemini, uncached reports auto-generate after ensuring scores, and the report grid applies the 1/2/3/4-column layout class matching the hero count.</criterion>
        <criterion>Given mocked HTTP responses (200 valid JSON, 200 malformed JSON then valid retry, 401/403/404, timeout, missing key), when GeminiHeroReportService.GenerateAsync runs in unit tests, then 4xx/missing-key calls do not retry, malformed 2xx retries once, disclaimer is appended, and errors are logged without exposing GEMINI_API_KEY.</criterion>
        <criterion>Given a live browser walkthrough navigating from Step 2 to Step 3, when uncached selected heroes finish auto-generating, then each card displays its report (or per-hero error) across equal fractional columns and the status banner transitions from generating to completed.</criterion>
        <criterion>Given a valid area and one or more selected heroes on /deploy/{AreaId}/reports, when rendered, then a "Start New Analysis" link pointing to / is displayed.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#description"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GeminiHeroReportService"/>
    </requirement>
    <requirement id="R-018" priority="must" source="FR-018" status="active" origin="code">
      <title>Guard report generation when GEMINI_API_KEY is unset</title>
      <statement>Given a request to /deploy/{AreaId}/reports?heroIds=... when GEMINI_API_KEY is unset or whitespace, the UI MUST display an explicit missing-key error message and MUST NOT call Gemini.</statement>
      <verification>
        <criterion>Given GEMINI_API_KEY unset in the environment, when a user visits /deploy/{AreaId}/reports?heroIds=70, then the missing-key message renders and zero outbound HTTP requests are made to Gemini.</criterion>
      </verification>
      <evidence kind="doc" ref="docs/EngineeringLog.md"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:OnParametersSetAsync"/>
    </requirement>
    <requirement id="R-019" priority="should" source="FR-019" status="active" origin="code">
      <title>Render initial-letter placeholder badges instead of remote hero portraits</title>
      <statement>The UI SHOULD render a circular initial-letter placeholder badge for every hero rather than hotlinking remote portrait images or rendering unreachable img tags.</statement>
      <verification>
        <criterion>Given any hero rendered in autocomplete suggestions, checklist rows, search results, or Step 1 detail cards, when inspected, then a circular initial-letter placeholder renders with zero broken or unreachable img tags.</criterion>
      </verification>
      <evidence kind="doc" ref="README.md#heroes-a-build-time-snapshot-not-a-runtime-dependency"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/HeroSelectionTable.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/DeploymentCartPanel.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor"/>
    </requirement>
    <requirement id="R-020" priority="must" source="FR-020" status="active" origin="code">
      <title>Render persistent app banner, workflow disclaimer, sidebar nav, and error pages</title>
      <statement>On every page rendered in MainLayout, the web app MUST display the title banner linking to /, the introductory modeling-exercise workflow disclaimer, the sidebar Neighborhoods link (/), and fallback routing to /not-found and /Error, with no leftover ASP.NET template About link or dead template CSS.</statement>
      <verification>
        <criterion>Given any valid route and an unknown route, when rendered in MainLayout, then the title banner, workflow disclaimer, and Neighborhoods nav appear without the learn.microsoft.com About link, and unknown routes render /not-found.</criterion>
      </verification>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Layout/NavMenu.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/NotFound.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/Error.razor"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">
      Chicago Data Portal Socrata SODA API (https://data.cityofchicago.org/resource/ijzp-q8t2.json): JSON array of objects with string fields case_number, date (naive Chicago wall-clock timestamp), primary_type, community_area (numeric string), latitude (numeric string), longitude (numeric string), and boolean arrest; queried with $where=date &gt;= '{cutoff}', $order=date,case_number, $limit=5000, $offset, optional X-App-Token header.
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/SocrataCrimeRecord.cs:SocrataCrimeRecord"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:BuildPageUrl"/>
    </contract>
    <contract id="DC-02" external="true">
      SuperheroAPI character endpoint (https://superheroapi.com/api.php/{token}/{id}): JSON object with response, error, id, name, powerstats (6 stringified integers or literal "null"), biography (full-name, aliases[], place-of-birth, first-appearance, publisher, alignment), appearance (height[2], weight[2], eye-color, hair-color), work (occupation, base), connections (group-affiliation); missing bio values marked by leading "-".
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/SuperheroApiResponse.cs:SuperheroApiResponse"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:TryFromApiResponse"/>
    </contract>
    <contract id="DC-03" external="true">
      Google Gemini OpenAI-compatible chat completions API (https://generativelanguage.googleapis.com/v1beta/openai/chat/completions): Bearer GEMINI_API_KEY auth; JSON request { model, messages[{role, content}], response_format: { type: "json_object" }, temperature: 0.7 }; expects choices[0].message.content to deserialize to { risk_assessment, predicted_impact_narrative, recommendation } with three non-empty strings.
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiChatModels.cs:GeminiChatRequest"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:CallModelAsync"/>
    </contract>
    <contract id="DC-04" external="false">
      Seed file seed-data/heroes.json: indented JSON array of 566 PascalCase hero objects (Id, Name, ImagePath [null], Publisher, Alignment, 6 integer powerstats, 11 nullable biographical strings), sorted by Id ascending (IDs 1-731); checked into repo and rewritten in place only on clean ingestion runs (R-007; the atomic swap is in later).
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:HeroSeedRecord"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:LoadIfEmptyAsync"/>
    </contract>
    <contract id="DC-05" external="false">
      PostgreSQL table community_areas: id integer PK (non-generated, 1-77), name text NOT NULL; seeded idempotently from ChicagoCommunityAreas.All and retained across crime reloads.
      <evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:BuildModel"/>
    </contract>
    <contract id="DC-06" external="false">
      PostgreSQL table crime_incidents: id bigint PK identity, case_number text NOT NULL, occurred_at timestamp without time zone NOT NULL, primary_type text NOT NULL, arrest boolean NOT NULL, latitude double precision, longitude double precision, community_area_id integer NOT NULL FK-&gt;community_areas(id) RESTRICT; indexed on community_area_id, primary_type, occurred_at; replaced transactionally per 90-day crime ingestion run.
      <evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:BuildModel"/>
    </contract>
    <contract id="DC-07" external="false">
      PostgreSQL table heroes: id integer PK (non-generated SuperheroAPI ID), name text NOT NULL, image_path text NULL, publisher text, alignment text, intelligence/strength/speed/durability/power/combat integer NOT NULL, plus 11 nullable text biographical columns; loaded once when empty.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:BuildModel"/>
    </contract>
    <contract id="DC-08" external="false">
      PostgreSQL table intervention_scores: id integer PK identity, community_area_id integer FK RESTRICT, hero_id integer FK RESTRICT, crime_category text NOT NULL, normalized_score double precision NOT NULL, projected_effect_percent double precision NOT NULL, computed_at timestamp with time zone NOT NULL (UTC set in C#); composite UNIQUE index on (community_area_id, hero_id, crime_category); upserted on Step 2 and cleared on crime reload.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:BuildModel"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/DeploymentScores.cs:UpsertAsync"/>
    </contract>
    <contract id="DC-09" external="false">
      PostgreSQL table hero_reports: id integer PK identity, community_area_id integer FK RESTRICT, hero_id integer FK RESTRICT, risk_assessment text NOT NULL, predicted_impact_narrative text NOT NULL (includes code-appended ASCII-hyphen disclaimer), recommendation text NOT NULL, generated_at timestamp with time zone NOT NULL (UTC set in C#); composite UNIQUE index on (community_area_id, hero_id); recalled on Step 3, upserted when Step 3 automatically generates a report for an uncached hero, and cleared on crime reload.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:BuildModel"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:UpsertHeroReportAsync"/>
    </contract>
    <contract id="DC-10" external="false">
      Blazor Web URL and query-parameter routes: /, /neighborhoods/{Id:int}, /heroes/{AreaId:int}?q=..., /heroes/{AreaId:int}/results?q=..., /deploy/{AreaId:int}/details?heroIds=..., /deploy/{AreaId:int}/compare?heroIds=..., /deploy/{AreaId:int}/reports?heroIds=... (all three deploy steps capped at 4 heroIds), /not-found, /Error.
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:GoToDeploy"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:HeroIds"/>
    </contract>
  </data_contracts>
  <non_goals>
    <item>Employer or client references: public portfolio repo must read as unambiguously personal prior work.</item>
    <item>Mental health dataset: excluded to avoid tone-deaf modeling against fictional characters.</item>
    <item>Hero-effect projections for sexual-violence or catch-all IUCR crime types: real counts remain visible, fictional effect layer is excluded.</item>
    <item>Fabricated superhero abilities or powers: only real structured SuperheroAPI fields and computed percentages are shown or sent to the LLM.</item>
    <item>Runtime SuperheroAPI calls: hero roster is strictly a committed build-time snapshot.</item>
    <item>User authentication, accounts, or multi-tenant isolation: out of scope for T1 local/portfolio build.</item>
  </non_goals>
  <later>
    <item priority="later">Cross-hero comparison synthesis report (single trade-off narrative across selected heroes; FR-021 / DEC-7).</item>
    <item priority="later">Cloud migration and deployment to GCP e2-micro (including fail-fast DB connection string validation outside Development).</item>
    <item priority="later">Map/GIS neighborhood visualization using stored CrimeIncident.Latitude and Longitude (v2.0).</item>
    <item priority="later">Real hero portrait rendering using Hero.ImagePath if a compliant non-hotlinked asset pipeline is added (v2.0).</item>
    <item priority="later">Nationwide disaster dataset as a second vertical (v2.0).</item>
    <item priority="later">Hero ingestion hardening split out of R-007 in v1.1: temporary-file write with atomic swap of seed-data/heroes.json, JsonException handling, no retry on non-transient 4xx, no sleep after the final attempt, and HeroSeedRecord.TryFromApiResponse unit tests (null powerstats dropped, "- lb" markers normalized to null).</item>
    <item priority="could">Automated dotnet test GitHub Actions CI workflow alongside mirror.yml.</item>
  </later>
  <constraints>
    <constraint basis="observed" area="technical">All 7 projects target .NET 10 (net10.0) in C# with nullable reference types enabled and no frontend JS framework beyond Bootstrap CSS and Blazor Server runtime.<evidence kind="code" ref="src/SuperHeroOps.Web/SuperHeroOps.Web.csproj"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/App.razor"/></constraint>
    <constraint basis="observed" area="technical">PostgreSQL 16 is accessed via EF Core 10 (Npgsql 10.0.3, EFCore.NamingConventions 10.0.1, EF Core Design pinned to 10.0.4) using IDbContextFactory for Blazor Server circuits.<evidence kind="code" ref="docker-compose.yml"/><evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOps.Data.csproj"/><evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:AddDbContextFactory"/></constraint>
    <constraint basis="observed" area="technical">Data volume bounds: crime ingestion pulls only the trailing 90 days (5000 rows/page, 300ms inter-page delay, 2000-row insert batches); hero snapshot holds 566 characters (IDs 1-731 fetched at 1100ms pacing for SuperheroAPI's 60 req/min free tier).<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs"/><evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs"/></constraint>
    <constraint basis="observed" area="environment">Local PostgreSQL binds host port 5434; local web dev server binds http://localhost:5246 (https://localhost:7274 in https profile).<evidence kind="code" ref="docker-compose.yml"/><evidence kind="code" ref="src/SuperHeroOps.Web/Properties/launchSettings.json"/></constraint>
    <constraint basis="observed" area="environment">Monorepo CI (.github/workflows/mirror.yml) mirrors SuperHeroOps/** to a standalone public repository on main pushes.<evidence kind="code" ref=".github/workflows/mirror.yml"/></constraint>
    <constraint basis="observed" area="working">Secret files (.env, *.env, apikey.md, apikeys.md) and legacy draft docs (docs/handoff.md, docs/schema.md) are gitignored; no secrets or employer/client references may enter the repo.<evidence kind="code" ref=".gitignore"/><evidence kind="doc" ref="docs/HANDOFF.md"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <assumption status="confirmed">Local Docker PostgreSQL default connection fallback in SuperHeroOpsDbContextOptionsFactory.cs remains acceptable for T1 local development; production fail-fast moves to cloud migration (Later).</assumption>
    <assumption status="confirmed">User will manually remove/rotate any stale GROQ_API_KEY entry from their local gitignored .env file.</assumption>
    <assumption status="confirmed">README.md will be updated to match the final UX (hero search + cached/automatic Step 3 reports), HeroReport.cs:9's stale JSONB comment will be corrected to text, and gitignored HANDOFF.md/SCHEMA.md remain frozen historical notes.</assumption>
    <debt severity="high" area="io">GeminiHeroReportService swallows HTTP/network/JSON errors with zero logging, sets no explicit timeout, and blindly retries all null failures (addressed by R-017).<evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GenerateAsync"/></debt>
    <debt severity="high" area="state">Crime ingestion runs ExecuteDeleteAsync() and batched inserts outside a transaction (addressed by R-008).<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:ReloadIncidentsAsync"/></debt>
    <debt severity="high" area="io">DeployReports.razor auto-fires unbounded sequential paid Gemini calls on render without user confirmation or heroIds cap (addressed by R-017).<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:OnAfterRenderAsync"/></debt>
    <debt severity="medium" area="state">DeployReports.GenerateReports() omits StateHasChanged() after setting generatingReports = false (addressed by R-017).<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:GenerateUncachedReportsAsync"/></debt>
    <debt severity="medium" area="concurrency">intervention_scores and hero_reports lack composite UNIQUE constraints, and DeployCompare double-writes during SSR prerendering (addressed by R-016 and R-017).<evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:OnAfterRenderAsync"/></debt>
    <debt severity="medium" area="state">Direct navigation to /deploy/{AreaId}/reports bypasses Step 2 score persistence (addressed by R-017).<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:GenerateSelectedReportsAsync"/></debt>
    <debt severity="medium" area="io">Hero ingestion overwrites seed-data/heroes.json unconditionally on partial/failed runs and omits JsonException handling (addressed by R-007).<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:WriteSeedFileAsync"/></debt>
    <debt severity="medium" area="auth">SUPERHERO_API_TOKEN is interpolated into HttpClient.BaseAddress per SuperheroAPI's URL format; error logs must never print full request URIs.<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs"/></debt>
    <debt severity="low" area="io">Crime ingestion FetchWithRetryAsync omits JsonException handling, retries non-transient 4xx responses, and sleeps after the final failed attempt (addressed by R-008).<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/CrimeIngestion.cs:FetchWithRetryAsync"/></debt>
    <debt severity="low" area="state">DeployCompare runs N+1 FirstOrDefaultAsync queries per (category x hero) (addressed by R-016).<evidence kind="code" ref="src/SuperHeroOps.Web/Services/DeploymentScores.cs:UpsertAsync"/></debt>
    <debt severity="low" area="io">Custom .env parser (duplicated in Ingestion.Heroes) does not strip single quotes or inline # comments; optional cleanup.<evidence kind="code" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:LoadFromFile"/><evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:LoadEnvFileIfPresent"/></debt>
  </assumptions_and_debt>
  <components>
    <component class="required" requirement="R-001, R-002" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:CrimeTypeCategorizer">Maps raw IUCR primary crime types to six scoring buckets or null.<evidence>Called at DeployCompare.razor:137; tested by CrimeTypeCategorizerTests.cs (17 test cases).</evidence></component>
    <component class="required" requirement="R-001, R-003" ref="src/SuperHeroOps.Core/Scoring/CrimeCategory.cs:CrimeCategory">Scoring bucket enum and ToLabel() display formatter.<evidence>Referenced by CrimeTypeCategorizer.cs, InterventionScoring.cs, DeploymentScores.cs, and DeployCompare.razor.</evidence></component>
    <component class="required" requirement="R-003" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:WeightsByCategory">Static map of crime categories to Hero powerstat selector functions (inlined from the former CrimeCategoryWeights.cs by trim T-006).<evidence>Read by InterventionScoring.RawScore.</evidence></component>
    <component class="required" requirement="R-003, R-004, R-005" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:InterventionScoring">Deterministic raw scoring, roster normalization, and 40%-capped projected effect math.<evidence>Called at DeployCompare.razor:75,153,159; tested by InterventionScoringTests.cs (17 test cases).</evidence></component>
    <component class="required" requirement="R-006" ref="src/SuperHeroOps.Core/Reports/HeroReportDisclaimer.cs:HeroReportDisclaimer">Fixed disclaimer text constant and AppendTo() helper.<evidence>Called at GeminiHeroReportService.cs:67; tested by HeroReportDisclaimerTests.cs (4 test cases).</evidence></component>
    <component class="required" requirement="R-008, R-011, R-012" ref="src/SuperHeroOps.Core/CommunityArea.cs:CommunityArea">Domain entity representing a Chicago community area (1-77).<evidence>Mapped in SuperHeroOpsDbContext.cs:8,16-20; queried by all Web pages and Ingestion.Crime.</evidence></component>
    <component class="required" requirement="R-008, R-011, R-012, R-016, R-017" ref="src/SuperHeroOps.Core/CrimeIncident.cs:CrimeIncident">Domain entity representing a single CPD crime incident.<evidence>Written by Ingestion.Crime/Program.cs:102-111; queried by Home, NeighborhoodDetail, DeployCompare, DeployReports.</evidence></component>
    <component class="speculative" requirement="none" ref="src/SuperHeroOps.Core/CrimeIncident.cs:Latitude,Longitude">Nullable coordinate columns retained for v2.0 map/GIS per DEC-8.<evidence>Writes only in Ingestion.Crime/Program.cs:95-109; zero runtime reads.</evidence></component>
    <component class="incidental" requirement="R-008" ref="src/SuperHeroOps.Core/CrimeIncident.cs:CaseNumber,OccurredAt">Incident identifiers and timestamp stored and indexed (OccurredAt) during ingestion.<evidence>Referenced in SuperHeroOpsDbContext.cs:32,36 and Ingestion.Crime/Program.cs:73,81,104-105.</evidence></component>
    <component class="required" requirement="R-010, R-013, R-014, R-015, R-016, R-017" ref="src/SuperHeroOps.Core/Hero.cs:Hero">Domain entity holding hero powerstats and 11 biographical fields.<evidence>Seeded by HeroSeedLoader.cs:43-46; queried by HeroRoster, HeroSearchResults, DeployDetails, DeployCompare, DeployReports.</evidence></component>
    <component class="speculative" requirement="none" ref="src/SuperHeroOps.Core/Hero.cs:ImagePath">Nullable DB column retained for v2.0 portraits per DEC-8; unreachable Razor img branches marked for deletion.<evidence>Hardcoded null at HeroSeedRecord.cs:58; 0 of 566 non-null entries in seed-data/heroes.json.</evidence></component>
    <component class="required" requirement="R-016, R-017" ref="src/SuperHeroOps.Core/InterventionScore.cs:InterventionScore">Domain entity for persisted area-hero-category scores.<evidence>Upserted at DeployCompare.razor:162-182; read at DeployReports.razor:149-151.</evidence></component>
    <component class="required" requirement="R-017" ref="src/SuperHeroOps.Core/HeroReport.cs:HeroReport">Domain entity persisted and recalled on Step 3 (promoted from write-only per DEC-2).<evidence>Upserted and recalled in DeployReports.razor; stored in hero_reports table.</evidence></component>
    <component class="required" requirement="R-008, R-010, R-011, R-012, R-016, R-017" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:SuperHeroOpsDbContext">EF Core DbContext defining schema, FKs, column types, and indexes.<evidence>Used by Web/Program.cs:23, Ingestion.Crime/Program.cs:123, and all Web pages.</evidence></component>
    <component class="incidental" requirement="R-008, R-010" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:SuperHeroOpsDbContextOptionsFactory">Connection string resolver and DbContextOptions builder.<evidence>Called by SuperHeroOpsDbContextFactory.cs, Web/Program.cs (ResolveConnectionString), and Ingestion.Crime/Program.cs.</evidence></component>
    <component class="incidental" requirement="R-010" ref="src/SuperHeroOps.Web/Program.cs:AddDbContextFactory">IDbContextFactory registration (inlined from the former ServiceCollectionExtensions.cs by trim T-005).<evidence>Web app startup.</evidence></component>
    <component class="incidental" requirement="R-008" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextFactory.cs:SuperHeroOpsDbContextFactory">EF Core design-time context factory for dotnet ef migrations.<evidence>Implements IDesignTimeDbContextFactory; zero runtime callers.</evidence></component>
    <component class="required" requirement="R-008" ref="src/SuperHeroOps.Data/ChicagoCommunityAreas.cs:ChicagoCommunityAreas">Hardcoded reference list of 77 Chicago community areas.<evidence>Referenced at Ingestion.Crime/Program.cs:67,131,155.</evidence></component>
    <component class="required" requirement="R-010" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:HeroSeedLoader">Idempotent JSON-to-Postgres hero roster seed loader.<evidence>Called at src/SuperHeroOps.Web/Program.cs:25.</evidence></component>
    <component class="required" requirement="R-009" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:EnvFileLoader">Repo-root .env file parser loading unset env vars.<evidence>Called at Web/Program.cs:7 and Ingestion.Crime/Program.cs:18.</evidence></component>
    <component class="required" requirement="R-007" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs">Standalone CLI tool pulling SuperheroAPI IDs 1-731 into seed-data/heroes.json (with HeroSeedRecord and SuperheroApiResponse).<evidence>Exe project in SuperHeroOps.slnx:7; produced seed-data/heroes.json.</evidence></component>
    <component class="incidental" requirement="R-009" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:LoadEnvFileIfPresent">Duplicate .env loader inside standalone hero ingestion CLI.<evidence>Lines 150-190 duplicate EnvFileLoader.cs:9-58; single caller at Program.cs:23.</evidence></component>
    <component class="required" requirement="R-008" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs">CLI tool pulling trailing 90-day Socrata crime incidents into PostgreSQL (with SocrataCrimeRecord).<evidence>Exe project in SuperHeroOps.slnx:6.</evidence></component>
    <component class="incidental" requirement="none" ref="src/SuperHeroOps.Ingestion.Crime/SuperHeroOps.Ingestion.Crime.csproj:Npgsql.EntityFrameworkCore.PostgreSQL">Redundant direct Npgsql.EntityFrameworkCore.PostgreSQL package reference marked for deletion per DEC-8.<evidence>Zero direct Npgsql namespace references in src/SuperHeroOps.Ingestion.Crime/*.cs.</evidence></component>
    <component class="required" requirement="R-010, R-020" ref="src/SuperHeroOps.Web/Program.cs">Blazor Server host startup, DI setup, startup migrations/seeding, and HTTP pipeline.<evidence>Web application entry point for SuperHeroOps.Web.csproj.</evidence></component>
    <component class="required" requirement="R-011" ref="src/SuperHeroOps.Web/Components/Pages/Home.razor">Interactive sortable neighborhood crime summary table.<evidence>Route "/" defined at Home.razor:1.</evidence></component>
    <component class="required" requirement="R-012" ref="src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor">Single-neighborhood crime-type breakdown page.<evidence>Route "/neighborhoods/{Id:int}" linked from Home.razor:34.</evidence></component>
    <component class="required" requirement="R-013" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor">Dual-mode hero selection page (autocomplete search and 30/page paginated checklist).<evidence>Route "/heroes/{AreaId:int}" linked from NeighborhoodDetail.razor:30.</evidence></component>
    <component class="required" requirement="R-014" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor">Filtered hero search results table with multi-select deployment.<evidence>Route "/heroes/{AreaId:int}/results" navigated from HeroRoster.razor:266.</evidence></component>
    <component class="required" requirement="R-015" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor">Step 1 side-by-side hero biographical detail cards.<evidence>Route "/deploy/{AreaId:int}/details" navigated from HeroRoster.razor:294 and HeroSearchResults.razor:172.</evidence></component>
    <component class="required" requirement="R-016" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor">Step 2 synthetic banner, deterministic score calculation/upsert, and comparison table.<evidence>Route "/deploy/{AreaId:int}/compare" navigated from DeployDetails.razor:107.</evidence></component>
    <component class="required" requirement="R-017, R-018" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor">Step 3 cached recall and automatic per-hero Gemini report generation page.<evidence>Route "/deploy/{AreaId:int}/reports" navigated from DeployCompare.razor:191.</evidence></component>
    <component class="required" requirement="R-017, R-006" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GeminiHeroReportService">Typed HttpClient service calling Gemini OpenAI-compatible API with 30s timeout, sanitized logging, 2xx-only JSON retry, and disclaimer injection.<evidence>Registered at Web/Program.cs:16; injected at DeployReports.razor:8,153.</evidence></component>
    <component class="required" requirement="R-013, R-014, R-015, R-016, R-017" ref="src/SuperHeroOps.Web/Services/DeploymentSelection.cs:DeploymentSelection">4-hero cap, heroIds normalization, hero search matching, selection and deploy-step URL building, and deploy-page loading.<evidence>Used by HeroRoster, HeroSearchResults, DeployDetails, DeployCompare, and DeployReports.</evidence></component>
    <component class="required" requirement="R-013, R-014" ref="src/SuperHeroOps.Web/Services/DeploymentCart.cs:DeploymentCart">Capped cart state loaded from the heroIds query parameters.<evidence>Used by HeroRoster and HeroSearchResults (trim TC-011).</evidence></component>
    <component class="required" requirement="R-013, R-014" ref="src/SuperHeroOps.Web/Components/DeploymentCartPanel.razor">Deployment Cart panel with per-hero remove, Clear, and Deploy actions.<evidence>Rendered by HeroRoster and HeroSearchResults (L-015).</evidence></component>
    <component class="required" requirement="R-013, R-014, R-019" ref="src/SuperHeroOps.Web/Components/HeroSelectionTable.razor">Hero powerstat table with Add to Deployment / Remove controls and initial-letter placeholders.<evidence>Rendered by HeroRoster (checklist page) and HeroSearchResults (trim TC-011).</evidence></component>
    <component class="required" requirement="R-016, R-017" ref="src/SuperHeroOps.Web/Services/DeploymentScores.cs:DeploymentScores">Roster-normalized score computation, batched upsert, and the Step 3 missing-score guard.<evidence>Called by DeployCompare and DeployReports (L-010).</evidence></component>
    <component class="required" requirement="R-011, R-012, R-016, R-017" ref="src/SuperHeroOps.Web/Services/CrimeStats.cs:CrimeStats">Shared per-area crime-type totals query (sorted by count descending) and arrest-rate percentage helper.<evidence>Used by Home, NeighborhoodDetail, DeploymentScores, DeployReports, and CrimeSummary (L-026).</evidence></component>
    <component class="required" requirement="R-020" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor">App shell layout, title banner, intro disclaimer, NavMenu, ReconnectModal, Error, and NotFound pages.<evidence>Wired by App.razor:18-19, Routes.razor:1-3, and Web/Program.cs:31,35.</evidence></component>
    <component class="incidental" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor:AboutLink">Leftover Blazor template "About" link marked for deletion per DEC-8.<evidence>Rendered in top-row at MainLayout.razor:28-30; unrelated to SuperHeroOps.</evidence></component>
    <component class="dead" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/NavMenu.razor.css:TemplateNavIcons">Unused Blazor template icon CSS classes marked for deletion per DEC-8.<evidence>Grep across src/ shows zero references.</evidence></component>
    <component class="dead" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor.css:TopRowAuth">Unused Blazor template .top-row.auth CSS rule marked for deletion per DEC-8.<evidence>No authentication or "auth" class exists in MainLayout.razor.</evidence></component>
    <component class="required" requirement="R-007" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:SUPERHERO_API_TOKEN">SUPERHERO_API_TOKEN environment variable authenticating SuperheroAPI requests.<evidence>Read at Ingestion.Heroes/Program.cs:29; listed in .env.example:9.</evidence></component>
    <component class="required" requirement="R-017, R-018" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GEMINI_API_KEY">GEMINI_API_KEY environment variable authenticating Gemini requests and gating Step 3 UI.<evidence>Read at GeminiHeroReportService.cs:29 and DeployReports.razor:115,134; listed in .env.example:12.</evidence></component>
    <component class="required" requirement="R-017, R-009" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GEMINI_MODEL">GEMINI_MODEL optional environment variable overriding default model gemini-3.1-flash-lite.<evidence>Read at GeminiHeroReportService.cs:35; documented at README.md#configuration.</evidence></component>
    <component class="required" requirement="R-008" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:SOCRATA_APP_TOKEN">SOCRATA_APP_TOKEN optional environment variable adding X-App-Token header on Socrata pulls.<evidence>Read at Ingestion.Crime/Program.cs:24,33; listed in .env.example:16.</evidence></component>
    <component class="required" requirement="R-008, R-010" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:ConnectionStringEnvVar">SUPERHEROOPS_DB_CONNECTION optional environment variable overriding local PostgreSQL connection string.<evidence>Read at SuperHeroOpsDbContextOptionsFactory.cs:16; listed in .env.example:21.</evidence></component>
    <component class="required" requirement="R-008, R-010" ref="docker-compose.yml">Local PostgreSQL 16 Docker service definition on host port 5434.<evidence>Matches default connection string in SuperHeroOpsDbContextOptionsFactory.cs:12-13.</evidence></component>
  </components>
  <decisions>
    <decision id="DEC-1" bucket="DIRECT_CONFLICT" choice="CUSTOM" refs="R-016, FR-016, X-03">Keep auto-compute on /compare load (no separate confirm button), add SSR prerender write guard, composite UNIQUE index on (community_area_id, hero_id, crime_category), batched score lookup, and clear scores/reports on crime reload.</decision>
    <decision id="DEC-2" bucket="DIRECT_CONFLICT" choice="CUSTOM" refs="R-017, FR-017, X-01, X-04, X-09">Keep Gemini provider and Start New Analysis link; add cached HeroReport recall with composite UNIQUE index, explicit Generate/Regenerate button, max-5 heroIds cap, missing-score guard, StateHasChanged() fix, 30s timeout, sanitized ILogger logging, key short-circuit, 2xx-only malformed-JSON retry, and unit tests + browser E2E. Superseded in part on 2026-12-13 by user instruction (L-014, L-015): reports now generate automatically with no Generate/Regenerate button, and the heroIds cap is 4.</decision>
    <decision id="DEC-3" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="DC-07, DC-09, R-006, X-05, X-06, X-10">Keep PostgreSQL text for risk_assessment, nullable image_path + 11 biographical columns, C# UTC timestamps, and ASCII-hyphen disclaimer; fix stale JSONB comment in HeroReport.cs:9 and leave gitignored HANDOFF.md/SCHEMA.md frozen.</decision>
    <decision id="DEC-4" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-007, FR-007, DC-02">Keep hero ingestion CLI as SHOULD with atomic temp-file swap, non-empty/zero-error overwrite guard, JsonException handling, no 4xx retry, and no trailing retry sleep. Superseded in part on 2026-12-14 by user decision (L-016): only the overwrite guard is required; the atomic swap, JsonException handling, 4xx, and retry-sleep changes are in later.</decision>
    <decision id="DEC-5" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-008, FR-008, DC-01">Keep crime ingestion CLI as MUST with single DB transaction wrapping delete+reload (also clearing intervention_scores and hero_reports), JsonException handling, no 4xx retry, and no trailing retry sleep.</decision>
    <decision id="DEC-6" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-018, FR-018, DC-03">Keep explicit missing GEMINI_API_KEY guard on Step 3 as MUST.</decision>
    <decision id="DEC-7" bucket="MISSING_IN_CODE" choice="LATER" refs="FR-021, X-08">Defer cross-hero comparison synthesis report (and all cloud/GCP migration work) to Later / v2.0.</decision>
    <decision id="DEC-8" bucket="UNDOCUMENTED_IN_CODE" choice="PARTIAL DELETE" refs="DC-06, DC-07, R-019, R-020">Keep CrimeIncident.Latitude/Longitude and Hero.ImagePath DB columns for v2.0; delete the 3 unreachable ImagePath img branches, dead NavMenu/MainLayout CSS rules, template About link, and redundant Ingestion.Crime Npgsql package ref.</decision>
    <decision id="DEC-9" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-001, R-002, R-003, R-004, R-005, R-006, FR-001, FR-002, FR-003, FR-004, FR-005, FR-006">Keep all six tested Core scoring and disclaimer requirements as MUST invariants.</decision>
    <decision id="DEC-10" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-009, R-010, FR-009, FR-010, X-07">Keep repo-root .env loading and startup migrations/hero seeding as MUST, and add GEMINI_MODEL to .env.example.</decision>
    <decision id="DEC-11" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-011, R-012, R-013, R-014, R-015, FR-011, FR-012, FR-013, FR-014, FR-015, X-02">Keep neighborhood list/detail, hero autocomplete search + checklist, search results, and Step 1 biographical cards as MUST, and update README.md to reflect hero search.</decision>
    <decision id="DEC-12" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST / KEEP-SHOULD" refs="R-019, R-020, FR-019, FR-020">Keep MainLayout shell/disclaimer/error routing as MUST (R-020) and initial-letter avatar placeholders as SHOULD (R-019).</decision>
  </decisions>
  <execution_directives>
    <to_build/>
    <to_delete>
      <item ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:ImagePathBranch" evidence="ImagePath is null for all 566 heroes in seed-data/heroes.json and hardcoded null at HeroSeedRecord.cs:58.">Unreachable ImagePath img rendering branch in checklist table.</item>
      <item ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor:ImagePathBranch" evidence="ImagePath is null for all 566 heroes in seed-data/heroes.json and hardcoded null at HeroSeedRecord.cs:58.">Unreachable ImagePath img rendering branch in search results table.</item>
      <item ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:ImagePathBranch" evidence="ImagePath is null for all 566 heroes in seed-data/heroes.json and hardcoded null at HeroSeedRecord.cs:58.">Unreachable ImagePath img rendering branch in hero detail cards.</item>
      <item ref="src/SuperHeroOps.Web/Components/Layout/NavMenu.razor.css:TemplateNavIcons" evidence="Grep across src/ shows zero references to .bi-plus-square-fill-nav-menu or .bi-list-nested-nav-menu.">Dead Blazor template icon CSS rules.</item>
      <item ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor.css:TopRowAuth" evidence="App has no authentication and no element uses class auth in MainLayout.razor.">Dead Blazor template .top-row.auth CSS rule.</item>
      <item ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor:AboutLink" evidence="Rendered in top-row pointing to learn.microsoft.com/aspnet/core/; unmentioned in docs or requirements.">Leftover Blazor template About link.</item>
      <item ref="src/SuperHeroOps.Ingestion.Crime/SuperHeroOps.Ingestion.Crime.csproj:Npgsql.EntityFrameworkCore.PostgreSQL" evidence="Zero direct Npgsql namespace references in src/SuperHeroOps.Ingestion.Crime/*.cs; already supplied transitively by SuperHeroOps.Data.">Redundant direct Npgsql.EntityFrameworkCore.PostgreSQL package reference.</item>
    </to_delete>
    <invariants_to_preserve>
      <ref id="R-001"/>
      <ref id="R-002"/>
      <ref id="R-003"/>
      <ref id="R-004"/>
      <ref id="R-005"/>
      <ref id="R-006"/>
      <ref id="R-007"/>
      <ref id="R-008"/>
      <ref id="R-009"/>
      <ref id="R-010"/>
      <ref id="R-011"/>
      <ref id="R-012"/>
      <ref id="R-013"/>
      <ref id="R-014"/>
      <ref id="R-015"/>
      <ref id="R-016"/>
      <ref id="R-017"/>
      <ref id="R-018"/>
      <ref id="R-019"/>
      <ref id="R-020"/>
      <ref id="DC-01"/>
      <ref id="DC-02"/>
      <ref id="DC-03"/>
      <ref id="DC-04"/>
      <ref id="DC-05"/>
      <ref id="DC-06"/>
      <ref id="DC-07"/>
      <ref id="DC-08"/>
      <ref id="DC-09"/>
      <ref id="DC-10"/>
    </invariants_to_preserve>
  </execution_directives>
  <open_questions>
    <question blocks="design">Should shared hero matching/selection logic between HeroRoster.razor and HeroSearchResults.razor be extracted into a shared helper during design, or left duplicated while unchanged? Resolved 2026-12-14 (user decision): extracted into DeploymentCart, DeploymentSelection.MatchesQuery, and HeroSelectionTable (trim TC-011).</question>
  </open_questions>
  <change_log>
    <entry version="1.0" date="2026-12-12" r_ids="R-001..R-020">Initial reconciled specification from audit-only reconciliation of docs/KICKOFF/SPEC.audit.md with Tier T1 (public) and decisions DEC-1 through DEC-12.</entry>
    <entry version="1.1" date="2026-12-14" r_ids="R-007, R-013, R-014, R-017">R-007 narrowed to the write guard (no write and non-zero exit on fetch errors or zero heroes kept); its atomic swap, retry hardening, and HeroSeedRecord tests moved to later (user decision 2026-12-14). Records the in-place R-013, R-014, and R-017 statement revisions made on 2026-12-13 for the deployment cart and automatic Step 3 reports (L-014, L-015).</entry>
    <entry version="1.2" date="2026-12-14" r_ids="R-002, R-003, R-008, R-013">R-008 gains a retry criterion for the bounded Socrata retry kept by DEC-5. R-013 names the cart's per-hero remove control and Clear action (user decision 2026-12-14). DC-09, DC-10, DEC-2, and the DeployReports component now describe automatic Step 3 generation and the 4-hero cap. Evidence refs for files removed or moved by trim T-005, T-006, and the deploy-score extraction now point at their current code, and the open question on shared hero selection logic is resolved by TC-011.</entry>
    <entry version="1.3" date="2026-12-14" r_ids="R-007">DC-04 and DEC-4 no longer describe an atomic swap of seed-data/heroes.json as current behavior, matching R-007 as narrowed in 1.1. No code or requirement changed.</entry>
    <entry version="1.4" date="2026-12-14" r_ids="R-013, R-015">R-013 keeps the search field visible and moves Browse Full Checklist beside the Search button, replacing the two-button mode switch. R-015 cards share the page width by hero count (user instruction 2026-12-14).</entry>
    <entry version="1.5" date="2026-12-15" r_ids="R-007, R-008, R-009, R-010, R-016, R-017, R-019">Promoted existing behaviors into R-009/R-010 (upward repo-root resolution from AppContext.BaseDirectory), R-016 (zero-scoreable-categories empty state), and R-017 (Start New Analysis link); updated project-count constraint to 7, added CrimeStats to components, moved built R-007/R-008/R-009/R-016/R-017 from to_build to invariants_to_preserve, and replaced all 101 line-number refs with File:Symbol or file/section refs (FU-004..FU-010, L-024).</entry>
  </change_log>
  <gate_report stage="reconciler" date="2026-12-12">
    <check n="1" result="pass">All 12 decisions (DEC-1..DEC-12) were explicitly answered by the user.</check>
    <check n="2" result="pass">Tier is set to T1 (visibility=public) with explicit deviations recorded for bounded retries and .env loading.</check>
    <check n="3" result="pass">All 20 active requirements (R-001..R-020) have priority (must/should), matching MUST/SHOULD statement, and observable verification criteria.</check>
    <check n="4" result="pass">All 21 audit FRs, 10 data contracts, 43 components, 10 discrepancies, and audit open questions appear in requirements, later, decisions, or execution_directives.</check>
    <check n="5" result="pass">Every ref in to_build (5 R-IDs) and invariants_to_preserve (15 R-IDs, 10 DC-IDs) resolves inside this SPEC.md.</check>
    <check n="6" result="na">Audit-only reconciliation (no SPEC.chat.md input).</check>
    <summary>Reconciled SPEC.audit.md into T1 public SPEC.md (v1.0) across 12 user decisions. Preserved 15 existing behaviors and 10 data contracts (including all 6 tested Core scoring/disclaimer rules and the full neighborhood-to-hero-search browsing flow). Targeted 5 requirements for hardening/fixes: Step 3 cached HeroReport recall, explicit Generate button, max-5 cap, timeout/logging/2xx-only retry, missing-score guard, and StateHasChanged fix (R-017); Step 2 prerender guard, composite UNIQUE index, and batched score upsert (R-016); transactional crime reload clearing stale scores/reports (R-008); atomic hero snapshot guard (R-007); and .env.example/doc sync (R-009). Marked 7 dead/unreachable UI/CSS/csproj items for deletion and deferred synthesis report, cloud/GCP deploy, map/GIS, portraits, and disaster vertical to Later.</summary>
  </gate_report>
</requirements_spec>