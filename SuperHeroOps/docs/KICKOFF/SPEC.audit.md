<requirements_spec source="codebase_audit" version="0.1" project="SuperHeroOps">
  <goal>
    <idea>A Blazor Server web application that pairs real trailing-90-day Chicago crime statistics with a seeded superhero dataset, a deterministic synthetic intervention-scoring model, and per-hero LLM narrative reports.</idea>
    <problem>Portfolio reviewers and local users browse real Chicago Police Department crime statistics across all 77 community areas and run clearly bounded, fictional superhero deployment comparisons without conflating real crime data with synthetic projections.</problem>
    <success>unknown</success>
    <actors>
      <actor>Web user (interactive browser session browsing neighborhoods, selecting heroes, and viewing modeled effects and reports)</actor>
      <actor>Local operator (runs Docker PostgreSQL, crime ingestion CLI, optional hero ingestion CLI, and Blazor Server app)</actor>
      <actor>Chicago Data Portal Socrata SODA API (external source of trailing-90-day crime incidents, dataset ijzp-q8t2)</actor>
      <actor>SuperheroAPI (external build-time source of hero powerstats and biographical data)</actor>
      <actor>Google Gemini OpenAI-compatible chat completions API (external LLM generating structured JSON hero reports)</actor>
    </actors>
  </goal>
  <tier>unset</tier>
  <requirements>
    <requirement id="FR-001" priority="unset" source="codebase" confidence="confirmed">
      <title>Categorize raw IUCR primary crime types into six scoring buckets</title>
      <statement>Given a raw IUCR primary crime type string, the system maps BATTERY, ASSAULT, and ROBBERY to Violent; THEFT, BURGLARY, and MOTOR VEHICLE THEFT to Property; CRIMINAL DAMAGE to CriminalDamage; NARCOTICS to Narcotics; WEAPONS VIOLATION to WeaponsViolation; and DECEPTIVE PRACTICE to DeceptivePractice, case-insensitively.</statement>
      <evidence kind="doc" ref="README.md:84-91"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:91-98"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:15-36"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:8-22"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:36-41"/>
    </requirement>
    <requirement id="FR-002" priority="unset" source="codebase" confidence="confirmed">
      <title>Exclude sexual-violence and unmapped crime types from scoring</title>
      <statement>Given an unmapped primary crime type (including CRIMINAL SEXUAL ASSAULT, SEX OFFENSE, OTHER OFFENSE, CRIMINAL TRESPASS, PUBLIC PEACE VIOLATION, or unknown strings), the categorizer returns null so those incidents remain counted in neighborhood breakdowns without receiving a hero-effect projection.</statement>
      <evidence kind="doc" ref="README.md:93-98"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:99-105"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:35-36"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:136-138"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/CrimeTypeCategorizerTests.cs:24-34"/>
    </requirement>
    <requirement id="FR-003" priority="unset" source="codebase" confidence="confirmed">
      <title>Compute category-weighted raw hero scores from powerstats</title>
      <statement>Given a hero and a scored crime category, the system computes a raw score by summing that category's configured powerstats (Violent: strength+combat+durability; Property: speed+intelligence; CriminalDamage: speed+power; Narcotics: intelligence+power; WeaponsViolation: combat+strength; DeceptivePractice: intelligence).</statement>
      <evidence kind="doc" ref="README.md:84-91"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/CrimeCategoryWeights.cs:10-19"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:15-16"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:29-75"/>
    </requirement>
    <requirement id="FR-004" priority="unset" source="codebase" confidence="confirmed">
      <title>Normalize raw hero scores 0-100 relative to the seeded roster</title>
      <statement>Given a hero roster and a crime category, the system normalizes each hero's raw score to 0-100 by dividing by the highest raw score achieved in the roster (returning 0 for all heroes if the maximum is non-positive, and an empty map for an empty roster).</statement>
      <evidence kind="doc" ref="README.md:100-102"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:101"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:22-36"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:77-143"/>
    </requirement>
    <requirement id="FR-005" priority="unset" source="codebase" confidence="confirmed">
      <title>Map normalized scores linearly to a capped 40% projected effect</title>
      <statement>Given a normalized score, the system clamps it to [0, 100] and maps it linearly onto an illustrative projected effect percentage capped at 40.0%.</statement>
      <evidence kind="doc" ref="README.md:102-103"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:101"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:11"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:40-41"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/InterventionScoringTests.cs:145-162"/>
    </requirement>
    <requirement id="FR-006" priority="unset" source="codebase" confidence="confirmed">
      <title>Inject fixed fiction disclaimer into every generated report narrative</title>
      <statement>Given a generated report narrative (including null, empty, or whitespace-only text), the system appends the fixed modeling-exercise disclaimer text via code before persisting or returning the report.</statement>
      <evidence kind="doc" ref="README.md:29"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:145"/>
      <evidence kind="code" ref="src/SuperHeroOps.Core/Reports/HeroReportDisclaimer.cs:9-14"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:67"/>
      <evidence kind="test" ref="src/SuperHeroOps.Core.Tests/HeroReportDisclaimerTests.cs:8-26"/>
    </requirement>
    <requirement id="FR-007" priority="unset" source="codebase" confidence="code_only">
      <title>Snapshot superhero roster from SuperheroAPI to seed-data/heroes.json</title>
      <statement>Given SUPERHERO_API_TOKEN in the environment, the hero ingestion CLI fetches IDs 1-731 from SuperheroAPI paced at 1.1s per request with up to 4 retry attempts and exponential backoff, drops records missing any integer powerstat, normalizes biographical fields and leading-hyphen missing markers, sets ImagePath to null, and writes the ID-sorted JSON array to seed-data/heroes.json (exiting 1 if the token is unset).</statement>
      <evidence kind="doc" ref="README.md:52-68"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:17-99"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:32-120"/>
    </requirement>
    <requirement id="FR-008" priority="unset" source="codebase" confidence="code_only">
      <title>Ingest trailing 90 days of Chicago crime incidents into PostgreSQL</title>
      <statement>When the crime ingestion CLI runs, it fetches Socrata dataset ijzp-q8t2 for dates &gt;= UTC today minus 90 days in pages of 5000 (up to 4 retries, optional SOCRATA_APP_TOKEN header), drops records with missing required fields, unparseable dates, or invalid community area IDs, applies EF Core migrations, idempotently seeds all 77 fixed Chicago community areas, deletes all existing crime_incidents rows, and inserts the fresh incidents in batches of 2000.</statement>
      <evidence kind="doc" ref="README.md:72-77"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:20-150"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/ChicagoCommunityAreas.cs:10-89"/>
    </requirement>
    <requirement id="FR-009" priority="unset" source="codebase" confidence="code_only">
      <title>Load repo-root .env variables without overriding shell environment</title>
      <statement>When the web app or either ingestion CLI starts, it walks upward from the binary directory to find SuperHeroOps.sln or SuperHeroOps.slnx and loads KEY=VALUE entries from .env into the process environment only for variables not already set.</statement>
      <evidence kind="doc" ref="README.md:116-117"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:9-58"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:150-190"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:7"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:18"/>
    </requirement>
    <requirement id="FR-010" priority="unset" source="codebase" confidence="code_only">
      <title>Apply database migrations and idempotently seed heroes on web startup</title>
      <statement>When the web application starts, it applies pending EF Core migrations and, if the heroes table is empty, deserializes seed-data/heroes.json into the heroes table.</statement>
      <evidence kind="doc" ref="README.md:134-135"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:20-26"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:33-49"/>
    </requirement>
    <requirement id="FR-011" priority="unset" source="codebase" confidence="code_only">
      <title>Display sortable table of all 77 Chicago community areas</title>
      <statement>Given a request to /, the web app displays all seeded community areas with total incident count, arrest count, and arrest rate (0.0% when incidents equal zero), defaulting to total incidents descending and toggling ascending/descending sort by name, total incidents, arrests, or arrest rate on header click.</statement>
      <evidence kind="doc" ref="README.md:11-12"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/Home.razor:1-104"/>
    </requirement>
    <requirement id="FR-012" priority="unset" source="codebase" confidence="code_only">
      <title>Display neighborhood crime-type breakdown and deploy link</title>
      <statement>Given a request to /neighborhoods/{Id}, the web app displays a not-found message for invalid area IDs, or shows the area's total incidents, arrests, arrest rate, a link to /heroes/{Id}, and a table of all raw IUCR primary crime types ordered by incident count descending with percentage of area total and arrest counts.</statement>
      <evidence kind="doc" ref="README.md:11-12"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor:1-111"/>
    </requirement>
    <requirement id="FR-013" priority="unset" source="codebase" confidence="code_only">
      <title>Select heroes via autocomplete search or paginated full checklist</title>
      <statement>Given a request to /heroes/{AreaId}, the web app defaults to a hero search view matching case-insensitive substrings against Name, FullName, Aliases, and Publisher with up to 8 live autocomplete suggestions (submitting to /heroes/{AreaId}/results?q=...), and provides a mode toggle to a 30-per-page paginated full roster checklist with cross-page multi-select navigating to /deploy/{AreaId}/details?heroIds=....</statement>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:1-309"/>
      <evidence kind="git" ref="94c5be1"/>
    </requirement>
    <requirement id="FR-014" priority="unset" source="codebase" confidence="code_only">
      <title>Display filtered hero search results with multi-select deployment</title>
      <statement>Given a request to /heroes/{AreaId}/results?q=..., the web app displays matching heroes with powerstats and multi-select checkboxes (or empty-query / no-match alerts) and navigates selected hero IDs to /deploy/{AreaId}/details?heroIds=....</statement>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor:1-184"/>
      <evidence kind="git" ref="94c5be1"/>
    </requirement>
    <requirement id="FR-015" priority="unset" source="codebase" confidence="code_only">
      <title>Display Step 1 hero biographical detail cards prior to synthetic boundary</title>
      <statement>Given a request to /deploy/{AreaId}/details?heroIds=..., the web app displays side-by-side cards of 13 biographical fields per selected hero (rendering an em-dash for missing values) and navigates to /deploy/{AreaId}/compare?heroIds=....</statement>
      <evidence kind="doc" ref="docs/EngineeringLog.md:141"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:161"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:1-109"/>
    </requirement>
    <requirement id="FR-016" priority="unset" source="codebase" confidence="conflict">
      <title>Display real-to-synthetic banner and auto-compute/persist scores on Step 2 load</title>
      <statement>Given a request to /deploy/{AreaId}/compare?heroIds=..., the web app renders the "Simulated Intervention Model" banner, automatically computes roster-normalized scores and projected effect percentages for each scoreable crime category present in that area's real crime window, upserts InterventionScore rows to PostgreSQL on load (without a separate confirmation button), and displays the comparison table.</statement>
      <evidence kind="doc" ref="README.md:14-18"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:163"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:1-193"/>
    </requirement>
    <requirement id="FR-017" priority="unset" source="codebase" confidence="conflict">
      <title>Auto-generate and persist per-hero LLM reports via Gemini on Step 3</title>
      <statement>Given a request to /deploy/{AreaId}/reports?heroIds=... with GEMINI_API_KEY set, the web app automatically invokes Gemini sequentially per selected hero in OnAfterRenderAsync using the area's real crime summary (top 5 types) and that hero's persisted InterventionScore rows, validates strict three-field JSON with one corrective retry, appends the fixed disclaimer, upserts each HeroReport row to PostgreSQL, and displays side-by-side cards (or a per-hero failure notice) plus a "Start New Analysis" link.</statement>
      <evidence kind="doc" ref="README.md:19-20"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:163"/>
      <evidence kind="doc" ref="docs/HANDOFF.md:101-108"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:1-205"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:16-155"/>
    </requirement>
    <requirement id="FR-018" priority="unset" source="codebase" confidence="code_only">
      <title>Guard report generation when GEMINI_API_KEY is unset</title>
      <statement>Given a request to /deploy/{AreaId}/reports?heroIds=... when GEMINI_API_KEY is unset or whitespace, the UI displays an explicit missing-key error message and skips calling Gemini.</statement>
      <evidence kind="doc" ref="docs/EngineeringLog.md:148"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:183"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:32-35"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:115-116"/>
    </requirement>
    <requirement id="FR-019" priority="unset" source="codebase" confidence="code_only">
      <title>Render initial-letter placeholder badges instead of remote hero portraits</title>
      <statement>Given any hero whose ImagePath is null or empty (all 566 seeded heroes), the UI renders a circular initial-letter placeholder badge rather than an img element.</statement>
      <evidence kind="doc" ref="README.md:64-68"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:72"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:140-147"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor:83-90"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:38-45"/>
    </requirement>
    <requirement id="FR-020" priority="unset" source="codebase" confidence="code_only">
      <title>Render persistent app banner, workflow disclaimer, sidebar nav, and error pages</title>
      <statement>On every page rendered in MainLayout, the web app displays the title banner linking to /, an introductory modeling-exercise disclaimer summarizing the workflow, a sidebar link to Neighborhoods (/), and fallback routing to /not-found and /Error.</statement>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor:1-42"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Layout/NavMenu.razor:1-18"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/NotFound.razor:1-5"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/Error.razor:1-36"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:29-35"/>
    </requirement>
    <requirement id="FR-021" priority="unset" source="codebase" confidence="doc_only">
      <title>Generate cross-hero comparison synthesis report</title>
      <statement>Given multiple selected heroes and their computed effect numbers, the system generates a single combined trade-off narrative comparing all selected heroes.</statement>
      <evidence kind="doc" ref="README.md:155-157"/>
      <evidence kind="doc" ref="docs/HANDOFF.md:109-111"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:254"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">
      Chicago Data Portal Socrata SODA API (https://data.cityofchicago.org/resource/ijzp-q8t2.json): JSON array of objects with string fields case_number, date (naive Chicago wall-clock timestamp), primary_type, community_area (numeric string), latitude (numeric string), longitude (numeric string), and boolean arrest; queried with $where=date &gt;= '{cutoff}', $order=date,case_number, $limit=5000, $offset, optional X-App-Token header.
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/SocrataCrimeRecord.cs:SocrataCrimeRecord"/>
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:BuildPageUrl"/>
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
      Seed file seed-data/heroes.json: indented JSON array of 566 PascalCase hero objects (Id, Name, ImagePath [all null], Publisher, Alignment, 6 integer powerstats, 11 nullable biographical strings), sorted by Id ascending (IDs 1-731); checked into repo and retained as static build-time snapshot.
      <evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/HeroSeedRecord.cs:HeroSeedRecord"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:LoadIfEmptyAsync"/>
    </contract>
    <contract id="DC-05" external="false">
      PostgreSQL table community_areas: id integer PK (non-generated, 1-77), name text NOT NULL; seeded idempotently from ChicagoCommunityAreas.All and retained across crime reloads.
      <evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:25-40"/>
    </contract>
    <contract id="DC-06" external="false">
      PostgreSQL table crime_incidents: id bigint PK identity, case_number text NOT NULL, occurred_at timestamp without time zone NOT NULL, primary_type text NOT NULL, arrest boolean NOT NULL, latitude double precision, longitude double precision, community_area_id integer NOT NULL FK-&gt;community_areas(id) RESTRICT; indexed on community_area_id, primary_type, occurred_at; deleted and reloaded in full per 90-day crime ingestion run.
      <evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:OnModelCreating"/>
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:42-94"/>
    </contract>
    <contract id="DC-07" external="false">
      PostgreSQL table heroes: id integer PK (non-generated SuperheroAPI ID), name text NOT NULL, image_path text, publisher text, alignment text, intelligence/strength/speed/durability/power/combat integer NOT NULL, plus 11 nullable text biographical columns; loaded once when empty.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:96-191"/>
    </contract>
    <contract id="DC-08" external="false">
      PostgreSQL table intervention_scores: id integer PK identity, community_area_id integer FK RESTRICT, hero_id integer FK RESTRICT, crime_category text NOT NULL, normalized_score double precision NOT NULL, projected_effect_percent double precision NOT NULL, computed_at timestamp with time zone NOT NULL; non-unique indexes on (community_area_id, hero_id) and (hero_id); upserted on /deploy/{AreaId}/compare, retained indefinitely across crime reloads.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:241-285"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:ComputeAndPersistScoresAsync"/>
    </contract>
    <contract id="DC-09" external="false">
      PostgreSQL table hero_reports: id integer PK identity, community_area_id integer FK RESTRICT, hero_id integer FK RESTRICT, risk_assessment text NOT NULL, predicted_impact_narrative text NOT NULL (includes appended disclaimer), recommendation text NOT NULL, generated_at timestamp with time zone NOT NULL; non-unique indexes on (community_area_id, hero_id) and (hero_id); upserted on /deploy/{AreaId}/reports, never read back for UI display.
      <evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:193-239"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:GenerateReports"/>
    </contract>
    <contract id="DC-10" external="false">
      Blazor Web URL and query-parameter routes: /, /neighborhoods/{Id:int}, /heroes/{AreaId:int}?q=..., /heroes/{AreaId:int}/results?q=..., /deploy/{AreaId:int}/details?heroIds=..., /deploy/{AreaId:int}/compare?heroIds=..., /deploy/{AreaId:int}/reports?heroIds=..., /not-found, /Error; multi-hero selection travels as repeated integer heroIds query parameters.
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:GoToDeploy"/>
      <evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor:HeroIds"/>
    </contract>
  </data_contracts>
  <components>
    <component class="required" requirement="FR-001, FR-002" ref="src/SuperHeroOps.Core/Scoring/CrimeTypeCategorizer.cs:CrimeTypeCategorizer">Maps raw IUCR primary crime types to six scoring buckets or null.<evidence>Called at DeployCompare.razor:137; tested by CrimeTypeCategorizerTests.cs (17 test cases).</evidence></component>
    <component class="required" requirement="FR-001, FR-003" ref="src/SuperHeroOps.Core/Scoring/CrimeCategory.cs:CrimeCategory">Scoring bucket enum and ToLabel() display formatter.<evidence>Referenced by CrimeTypeCategorizer.cs, CrimeCategoryWeights.cs, InterventionScoring.cs, and DeployCompare.razor:56,154.</evidence></component>
    <component class="required" requirement="FR-003" ref="src/SuperHeroOps.Core/Scoring/CrimeCategoryWeights.cs:CrimeCategoryWeights">Static map of crime categories to Hero powerstat selector functions.<evidence>Referenced by InterventionScoring.cs:16.</evidence></component>
    <component class="required" requirement="FR-003, FR-004, FR-005" ref="src/SuperHeroOps.Core/Scoring/InterventionScoring.cs:InterventionScoring">Deterministic raw scoring, roster normalization, and 40%-capped projected effect math.<evidence>Called at DeployCompare.razor:75,153,159; tested by InterventionScoringTests.cs (17 test cases).</evidence></component>
    <component class="required" requirement="FR-006" ref="src/SuperHeroOps.Core/Reports/HeroReportDisclaimer.cs:HeroReportDisclaimer">Fixed disclaimer text constant and AppendTo() helper.<evidence>Called at GeminiHeroReportService.cs:67; tested by HeroReportDisclaimerTests.cs (4 test cases).</evidence></component>
    <component class="required" requirement="FR-008, FR-011, FR-012" ref="src/SuperHeroOps.Core/CommunityArea.cs:CommunityArea">Domain entity representing a Chicago community area (1-77).<evidence>Mapped in SuperHeroOpsDbContext.cs:8,16-20; queried by all Web pages and Ingestion.Crime.</evidence></component>
    <component class="required" requirement="FR-008, FR-011, FR-012, FR-016, FR-017" ref="src/SuperHeroOps.Core/CrimeIncident.cs:CrimeIncident">Domain entity representing a single CPD crime incident.<evidence>Written by Ingestion.Crime/Program.cs:102-111; queried by Home, NeighborhoodDetail, DeployCompare, DeployReports.</evidence></component>
    <component class="speculative" requirement="none" ref="src/SuperHeroOps.Core/CrimeIncident.cs:Latitude,Longitude">Nullable coordinate columns stored for future v2.0 map/GIS.<evidence>Grep across src/ shows writes only in Ingestion.Crime/Program.cs:95-109 and zero reads.</evidence></component>
    <component class="incidental" requirement="FR-008" ref="src/SuperHeroOps.Core/CrimeIncident.cs:CaseNumber,OccurredAt">Incident identifiers and timestamp stored and indexed (OccurredAt) during ingestion but never read by Web or Core.<evidence>Grep shows references only in SuperHeroOpsDbContext.cs:32,36 and Ingestion.Crime/Program.cs:73,81,104-105.</evidence></component>
    <component class="required" requirement="FR-010, FR-013, FR-014, FR-015, FR-016, FR-017" ref="src/SuperHeroOps.Core/Hero.cs:Hero">Domain entity holding hero powerstats and 11 biographical fields.<evidence>Seeded by HeroSeedLoader.cs:43-46; queried by HeroRoster, HeroSearchResults, DeployDetails, DeployCompare, DeployReports.</evidence></component>
    <component class="speculative" requirement="none" ref="src/SuperHeroOps.Core/Hero.cs:ImagePath">Nullable local portrait path and conditional img rendering branches wired for future portrait support.<evidence>Hardcoded null at HeroSeedRecord.cs:58; 0 of 566 non-null entries in seed-data/heroes.json; img branches at HeroRoster.razor:140-143, HeroSearchResults.razor:83-86, DeployDetails.razor:38-41 never execute.</evidence></component>
    <component class="required" requirement="FR-016, FR-017" ref="src/SuperHeroOps.Core/InterventionScore.cs:InterventionScore">Domain entity for persisted area-hero-category scores.<evidence>Upserted at DeployCompare.razor:162-182; read at DeployReports.razor:149-151.</evidence></component>
    <component class="incidental" requirement="FR-017" ref="src/SuperHeroOps.Core/HeroReport.cs:HeroReport">Domain entity persisted on report generation but never queried for UI display.<evidence>Grep shows db.HeroReports referenced only for upsert check/write at DeployReports.razor:157-162.</evidence></component>
    <component class="required" requirement="FR-008, FR-010, FR-011, FR-012, FR-016, FR-017" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:SuperHeroOpsDbContext">EF Core DbContext defining schema, FKs, column types, and indexes.<evidence>Used by Web/Program.cs:23, Ingestion.Crime/Program.cs:123, and all Web pages.</evidence></component>
    <component class="incidental" requirement="FR-008, FR-010" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:SuperHeroOpsDbContextOptionsFactory">Connection string resolver and DbContextOptions builder.<evidence>Called by SuperHeroOpsDbContextFactory.cs:10, ServiceCollectionExtensions.cs:17, Ingestion.Crime/Program.cs:122.</evidence></component>
    <component class="incidental" requirement="FR-010" ref="src/SuperHeroOps.Data/ServiceCollectionExtensions.cs:AddSuperHeroOpsDbContext">Single-caller DI extension registering IDbContextFactory and duplicating Npgsql/snake_case configuration.<evidence>Grep shows single caller at src/SuperHeroOps.Web/Program.cs:15.</evidence></component>
    <component class="incidental" requirement="FR-008" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextFactory.cs:SuperHeroOpsDbContextFactory">EF Core design-time context factory for dotnet ef migrations.<evidence>Grep shows zero runtime callers; implements IDesignTimeDbContextFactory.</evidence></component>
    <component class="required" requirement="FR-008" ref="src/SuperHeroOps.Data/ChicagoCommunityAreas.cs:ChicagoCommunityAreas">Hardcoded reference list of 77 Chicago community areas.<evidence>Referenced at Ingestion.Crime/Program.cs:67,131,155.</evidence></component>
    <component class="required" requirement="FR-010" ref="src/SuperHeroOps.Data/HeroSeedLoader.cs:HeroSeedLoader">Idempotent JSON-to-Postgres hero roster seed loader.<evidence>Called at src/SuperHeroOps.Web/Program.cs:25.</evidence></component>
    <component class="required" requirement="FR-009" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:EnvFileLoader">Repo-root .env file parser loading unset env vars.<evidence>Called at Web/Program.cs:7 and Ingestion.Crime/Program.cs:18.</evidence></component>
    <component class="required" requirement="FR-007" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs">Standalone CLI tool pulling SuperheroAPI IDs 1-731 into seed-data/heroes.json (with HeroSeedRecord and SuperheroApiResponse).<evidence>Exe project in SuperHeroOps.slnx:7; produced seed-data/heroes.json.</evidence></component>
    <component class="incidental" requirement="FR-009" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:LoadEnvFileIfPresent">Duplicate .env loader copied from EnvFileLoader because project has no solution references.<evidence>Lines 150-190 duplicate EnvFileLoader.cs:9-58; single caller at Program.cs:23.</evidence></component>
    <component class="required" requirement="FR-008" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs">CLI tool pulling trailing 90-day Socrata crime incidents into PostgreSQL (with SocrataCrimeRecord).<evidence>Exe project in SuperHeroOps.slnx:6.</evidence></component>
    <component class="incidental" requirement="FR-008" ref="src/SuperHeroOps.Ingestion.Crime/SuperHeroOps.Ingestion.Crime.csproj:9">Redundant direct Npgsql.EntityFrameworkCore.PostgreSQL package reference already supplied by SuperHeroOps.Data.<evidence>Grep shows zero direct Npgsql namespace references in src/SuperHeroOps.Ingestion.Crime/*.cs.</evidence></component>
    <component class="required" requirement="FR-010, FR-020" ref="src/SuperHeroOps.Web/Program.cs">Blazor Server host startup, DI setup, startup migrations/seeding, and HTTP pipeline.<evidence>Web application entry point for SuperHeroOps.Web.csproj.</evidence></component>
    <component class="required" requirement="FR-011" ref="src/SuperHeroOps.Web/Components/Pages/Home.razor">Interactive sortable neighborhood crime summary table.<evidence>Route "/" defined at Home.razor:1.</evidence></component>
    <component class="required" requirement="FR-012" ref="src/SuperHeroOps.Web/Components/Pages/NeighborhoodDetail.razor">Single-neighborhood crime-type breakdown page.<evidence>Route "/neighborhoods/{Id:int}" linked from Home.razor:34.</evidence></component>
    <component class="required" requirement="FR-013" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor">Dual-mode hero selection page (autocomplete search and 30/page paginated checklist).<evidence>Route "/heroes/{AreaId:int}" linked from NeighborhoodDetail.razor:30.</evidence></component>
    <component class="required" requirement="FR-014" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor">Filtered hero search results table with multi-select deployment (duplicates matching/selection helpers from HeroRoster.razor).<evidence>Route "/heroes/{AreaId:int}/results" navigated from HeroRoster.razor:266.</evidence></component>
    <component class="required" requirement="FR-015" ref="src/SuperHeroOps.Web/Components/Pages/DeployDetails.razor">Step 1 side-by-side hero biographical detail cards.<evidence>Route "/deploy/{AreaId:int}/details" navigated from HeroRoster.razor:294 and HeroSearchResults.razor:172.</evidence></component>
    <component class="required" requirement="FR-016" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor">Step 2 synthetic banner, deterministic score calculation/upsert, and comparison table.<evidence>Route "/deploy/{AreaId:int}/compare" navigated from DeployDetails.razor:107.</evidence></component>
    <component class="required" requirement="FR-017, FR-018" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor">Step 3 auto-triggered per-hero Gemini report generation and upsert page.<evidence>Route "/deploy/{AreaId:int}/reports" navigated from DeployCompare.razor:191.</evidence></component>
    <component class="required" requirement="FR-017, FR-006" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:GeminiHeroReportService">Typed HttpClient service calling Gemini OpenAI-compatible API with one-retry JSON validation and disclaimer injection (with GeminiChatModels and CrimeSummary).<evidence>Registered at Web/Program.cs:16; injected at DeployReports.razor:8,153.</evidence></component>
    <component class="required" requirement="FR-020" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor">App shell layout, title banner, intro disclaimer, NavMenu, ReconnectModal, Error, and NotFound pages.<evidence>Wired by App.razor:18-19, Routes.razor:1-3, and Web/Program.cs:31,35.</evidence></component>
    <component class="incidental" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor:28-30">Default Blazor template "About" link pointing to learn.microsoft.com/aspnet/core/.<evidence>Rendered in top-row at MainLayout.razor:28-30; unmentioned in docs or requirements.</evidence></component>
    <component class="dead" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/NavMenu.razor.css:41-47">Unused Blazor template CSS icon classes (.bi-plus-square-fill-nav-menu, .bi-list-nested-nav-menu).<evidence>Grep across src/ shows zero references to either class.</evidence></component>
    <component class="dead" requirement="none" ref="src/SuperHeroOps.Web/Components/Layout/MainLayout.razor.css:126-130">Unused Blazor template .top-row.auth CSS rule.<evidence>App has no authentication and no element uses class "auth" in MainLayout.razor.</evidence></component>
    <component class="required" requirement="FR-007" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:29">SUPERHERO_API_TOKEN environment variable authenticating SuperheroAPI requests.<evidence>Read at Ingestion.Heroes/Program.cs:29; listed in .env.example:9.</evidence></component>
    <component class="required" requirement="FR-017, FR-018" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:29">GEMINI_API_KEY environment variable authenticating Gemini requests and gating Step 3 UI.<evidence>Read at GeminiHeroReportService.cs:29 and DeployReports.razor:115,134; listed in .env.example:12.</evidence></component>
    <component class="required" requirement="FR-017" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:35">GEMINI_MODEL optional environment variable overriding default model gemini-3.1-flash-lite.<evidence>Read at GeminiHeroReportService.cs:35; documented at README.md:111.</evidence></component>
    <component class="required" requirement="FR-008" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:24">SOCRATA_APP_TOKEN optional environment variable adding X-App-Token header on Socrata pulls.<evidence>Read at Ingestion.Crime/Program.cs:24,33; listed in .env.example:16.</evidence></component>
    <component class="required" requirement="FR-008, FR-010" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:9">SUPERHEROOPS_DB_CONNECTION optional environment variable overriding local PostgreSQL connection string.<evidence>Read at SuperHeroOpsDbContextOptionsFactory.cs:16; listed in .env.example:21.</evidence></component>
    <component class="required" requirement="FR-008, FR-010" ref="docker-compose.yml:1-15">Local PostgreSQL 16 Docker service definition on host port 5433.<evidence>Matches default connection string in SuperHeroOpsDbContextOptionsFactory.cs:12-13.</evidence></component>
  </components>
  <constraints>
    <constraint basis="observed" area="technical">All 6 projects target .NET 10 (net10.0) in C# with nullable reference types enabled and no frontend JS framework beyond Bootstrap CSS and Blazor Server runtime.<evidence kind="code" ref="src/SuperHeroOps.Web/SuperHeroOps.Web.csproj:4-6"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/App.razor:9-20"/></constraint>
    <constraint basis="observed" area="technical">PostgreSQL 16 is accessed via EF Core 10 (Npgsql 10.0.3, EFCore.NamingConventions 10.0.1, EF Core Design pinned to 10.0.4) using IDbContextFactory for Blazor Server circuits.<evidence kind="code" ref="docker-compose.yml:3"/><evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOps.Data.csproj:8-13"/><evidence kind="code" ref="src/SuperHeroOps.Data/ServiceCollectionExtensions.cs:15"/></constraint>
    <constraint basis="observed" area="technical">Data volume bounds: crime ingestion pulls only the trailing 90 days (5000 rows/page, 300ms inter-page delay, 2000-row insert batches); hero snapshot holds 566 characters (IDs 1-731 fetched at 1100ms pacing for SuperheroAPI's 60 req/min free tier).<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:20-22"/><evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:17-27"/></constraint>
    <constraint basis="observed" area="environment">Local PostgreSQL binds host port 5433; local web dev server binds http://localhost:5246 (https://localhost:7274 in https profile); no cloud deployment configuration exists yet.<evidence kind="code" ref="docker-compose.yml:10"/><evidence kind="code" ref="src/SuperHeroOps.Web/Properties/launchSettings.json:8-17"/></constraint>
    <constraint basis="observed" area="environment">No authentication, authorization, or rate limiting is implemented; AllowedHosts is "*" and HSTS/exception handler activate only outside Development.<evidence kind="code" ref="src/SuperHeroOps.Web/appsettings.json:8"/><evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:29-38"/></constraint>
    <constraint basis="observed" area="environment">Monorepo CI (.github/workflows/mirror.yml) mirrors SuperHeroOps/** to a standalone repository on main pushes; no CI build or test workflow runs for SuperHeroOps.<evidence kind="code" ref=".github/workflows/mirror.yml:14,67"/></constraint>
    <constraint basis="observed" area="technical">Automated test coverage consists of 38 passing xUnit tests in SuperHeroOps.Core.Tests covering only SuperHeroOps.Core; Data, Ingestion.*, and Web have zero automated tests.<evidence kind="code" ref="src/SuperHeroOps.Core.Tests/SuperHeroOps.Core.Tests.csproj:22"/></constraint>
    <constraint basis="observed" area="working">Secret files (.env, *.env, apikey.md, apikeys.md) and draft docs (docs/handoff.md, docs/schema.md) are gitignored; public repo must contain no employer or client references.<evidence kind="code" ref=".gitignore:1-21"/><evidence kind="doc" ref="docs/HANDOFF.md:14-15"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="io">GeminiHeroReportService silently swallows HTTP errors, empty responses, HttpRequestException, TaskCanceledException, and JsonException with zero logging, and blindly retries every null failure (including 401/403/404/timeouts) with a JSON-format correction prompt.<evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:47-63"/><evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:85-106"/></debt>
    <debt severity="high" area="state">Crime ingestion runs ExecuteDeleteAsync() followed by batched SaveChangesAsync() inserts outside a database transaction; mid-run failure leaves crime_incidents empty or partially populated.<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:141-150"/></debt>
    <debt severity="high" area="io">DeployReports.razor accepts an unbounded heroIds query array and automatically fires sequential paid Gemini API calls on render without user confirmation or an upper limit.<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:79-81"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:119-153"/></debt>
    <debt severity="medium" area="io">GeminiHeroReportService sets no explicit HttpClient.Timeout, inheriting .NET's 100-second default per attempt (up to 200s per hero with retry).<evidence kind="code" ref="src/SuperHeroOps.Web/Program.cs:16"/><evidence kind="code" ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:24-36"/></debt>
    <debt severity="medium" area="state">DeployReports.GenerateReports() is called from OnAfterRenderAsync and sets generatingReports = false after the loop without calling StateHasChanged(), leaving the status text stuck on "Generating hero reports..." after completion.<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:38-40"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:183-188"/></debt>
    <debt severity="medium" area="concurrency">Neither intervention_scores(community_area_id, hero_id, crime_category) nor hero_reports(community_area_id, hero_id) has a UNIQUE constraint; DeployCompare.razor also runs score upserts in OnParametersSetAsync under default InteractiveServer prerendering, executing writes twice per navigation.<evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContext.cs:57,72"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:2,101-187"/></debt>
    <debt severity="medium" area="state">Navigating directly to /deploy/{AreaId}/reports?heroIds=... bypasses Step 2 score persistence, sending empty (or stale post-crime-reload) InterventionScore lists to Gemini.<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:149-153"/></debt>
    <debt severity="medium" area="io">Hero ingestion unconditionally overwrites seed-data/heroes.json in place even if all or many fetches fail (fetchErrors &gt; 0 or heroes.Count == 0), and does not catch JsonException during deserialization.<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:82-88"/><evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:114-123"/></debt>
    <debt severity="medium" area="auth">Default local PostgreSQL connection string with embedded credentials is hardcoded in source and docker-compose.yml as fallback when SUPERHEROOPS_DB_CONNECTION is unset.<evidence kind="code" ref="src/SuperHeroOps.Data/SuperHeroOpsDbContextOptionsFactory.cs:12-13"/><evidence kind="code" ref="docker-compose.yml:6-8"/></debt>
    <debt severity="medium" area="auth">SUPERHERO_API_TOKEN is interpolated directly into HttpClient.BaseAddress (per SuperheroAPI URL design); any exception or log printing the request URI risks leaking the token.<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:38"/></debt>
    <debt severity="low" area="io">Crime ingestion FetchWithRetryAsync does not catch JsonException, retries non-transient 4xx responses, and sleeps after the final failed attempt.<evidence kind="code" ref="src/SuperHeroOps.Ingestion.Crime/Program.cs:203-224"/></debt>
    <debt severity="low" area="state">DeployCompare executes N+1 FirstOrDefaultAsync queries across (categories x selected heroes) and loads all 566 heroes on every visit; HeroRoster and HeroSearchResults load the entire heroes table into memory per parameter set for string filtering.<evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:146,162-163"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:223"/><evidence kind="code" ref="src/SuperHeroOps.Web/Components/Pages/HeroSearchResults.razor:145"/></debt>
    <debt severity="low" area="io">Custom .env parser (duplicated in two places) does not strip single quotes or inline # comments.<evidence kind="code" ref="src/SuperHeroOps.Data/Configuration/EnvFileLoader.cs:37-43"/><evidence kind="code" ref="src/SuperHeroOps.Ingestion.Heroes/Program.cs:182-188"/></debt>
    <debt severity="low" area="schema">HeroReport.RiskAssessment is stored as plain text rather than jsonb despite code comments and schema documentation claiming jsonb.<evidence kind="code" ref="src/SuperHeroOps.Core/HeroReport.cs:9"/><evidence kind="code" ref="src/SuperHeroOps.Data/Migrations/20260911160807_InitialCreate.cs:81"/></debt>
  </assumptions_and_debt>
  <discrepancies>
    <discrepancy id="X-01">
      <doc ref="docs/EngineeringLog.md:163,235,255">Claims Step 3 (/reports) keeps an explicit "Generate Hero Reports" button so paid LLM calls stay deliberate, has no terminal button, and requires manual regeneration.</doc>
      <code ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:70-72,119-130">Automatically invokes GenerateReports() in OnAfterRenderAsync on page load with no "Generate Hero Reports" button, and renders a "Start New Analysis" link to /.</code>
    </discrepancy>
    <discrepancy id="X-02">
      <doc ref="README.md:13">Describes hero selection only as browsing a seeded roster and selecting heroes; docs/EngineeringLog.md:120,161 describes only a 30/page paginated checklist.</doc>
      <code ref="src/SuperHeroOps.Web/Components/Pages/HeroRoster.razor:26-100">Defaults /heroes/{AreaId} to an autocomplete search view navigating to /heroes/{AreaId}/results (HeroSearchResults.razor), with a toggle to switch to the paginated full checklist.</code>
    </discrepancy>
    <discrepancy id="X-03">
      <doc ref="README.md:14-15">Describes an explicit "Confirm a deployment" step at the real-to-synthetic pivot (also docs/HANDOFF.md:118).</doc>
      <code ref="src/SuperHeroOps.Web/Components/Pages/DeployCompare.razor:101-123">Has no confirmation button; navigating from Step 1 (/details) to /compare automatically computes and persists InterventionScore rows on load.</code>
    </discrepancy>
    <discrepancy id="X-04">
      <doc ref="docs/HANDOFF.md:28,35,101">Specifies Groq as the LLM provider and SuperHeroOps.sln as the solution file.</doc>
      <code ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:18,27,29">Uses Google Gemini (gemini-3.1-flash-lite) via generativelanguage.googleapis.com/v1beta/openai/ with GEMINI_API_KEY, and solution file SuperHeroOps.slnx.</code>
    </discrepancy>
    <discrepancy id="X-05">
      <doc ref="docs/SCHEMA.md:75,140">Claims hero_reports.risk_assessment is stored as PostgreSQL jsonb (repeated in HeroReport.cs:9 comment).</doc>
      <code ref="src/SuperHeroOps.Data/Migrations/20260911160807_InitialCreate.cs:81">Defines risk_assessment as PostgreSQL text storing a plain string.</code>
    </discrepancy>
    <discrepancy id="X-06">
      <doc ref="docs/SCHEMA.md:38,112,130,143">Specifies heroes.image_url text NOT NULL with no biographical columns, and computed_at/generated_at as timestamp NOT NULL DEFAULT now().</doc>
      <code ref="src/SuperHeroOps.Data/Migrations/SuperHeroOpsDbContextModelSnapshot.cs:96-285">Uses nullable image_path plus 11 nullable biographical text columns, and timestamp with time zone with no SQL default (set in C# via DateTime.UtcNow).</code>
    </discrepancy>
    <discrepancy id="X-07">
      <doc ref="README.md:111">Documents GEMINI_MODEL as an optional environment variable, while .env.example serves as the local config template.</doc>
      <code ref=".env.example:1-21">Omits GEMINI_MODEL even though GeminiHeroReportService.cs:35 reads it.</code>
    </discrepancy>
    <discrepancy id="X-08">
      <doc ref="README.md:155-157">Documents a comparison synthesis report (single trade-off narrative across all selected heroes) as a stretch goal (also docs/HANDOFF.md:109-111).</doc>
      <code ref="src/SuperHeroOps.Web/Components/Pages/DeployReports.razor:147-185">Not implemented; only per-hero reports are generated.</code>
    </discrepancy>
    <discrepancy id="X-09">
      <doc ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:14">Class comment claims external-call resilience follows "log and move on".</doc>
      <code ref="src/SuperHeroOps.Web/Services/GeminiHeroReportService.cs:85-106">Injects no ILogger and logs nothing when API calls fail or return malformed JSON.</code>
    </discrepancy>
    <discrepancy id="X-10">
      <doc ref="docs/HANDOFF.md:108">Specifies disclaimer text using an em-dash ("characters — not a policy forecast.", repeated in docs/EngineeringLog.md:145).</doc>
      <code ref="src/SuperHeroOps.Core/Reports/HeroReportDisclaimer.cs:9">Uses an ASCII hyphen ("characters - not a policy forecast.").</code>
    </discrepancy>
  </discrepancies>
  <open_questions>
    <question blocks="FR-017">Should Step 3 (/deploy/{AreaId}/reports) trigger paid Gemini API calls automatically on render (current code) or require an explicit "Generate Hero Reports" click (EngineeringLog decision), and what maximum cap should apply to heroIds?<option>Restore an explicit Generate button and cap selectable heroes (e.g. 5)</option><option>Keep auto-generation on load but enforce a strict heroIds cap and recall cached HeroReport rows first</option><option>Keep current auto-generation behavior unchanged and update EngineeringLog.md</option></question>
    <question blocks="FR-016">How should InterventionScore and HeroReport persistence handle unique constraints, Blazor SSR prerender double-writes on /compare, and staleness after a crime ingestion reload?<option>Add composite UNIQUE indexes, guard /compare writes against prerendering, and invalidate/clear scores and reports on crime reload</option><option>Add composite UNIQUE indexes and prerender guards only, keeping manual staleness regeneration</option><option>Stop persisting HeroReport rows until a report-recall feature is built</option></question>
    <question blocks="FR-017">How should GeminiHeroReportService handle failures, timeouts, and non-retryable HTTP status codes (currently swallowed silently with a blind JSON retry and 100s default timeout)?<option>Set an explicit timeout, log sanitized status/exception info via ILogger, and retry only on malformed JSON or transient 5xx/429</option><option>Surface categorized error messages (auth, quota, timeout, invalid JSON) in DeployReports.razor</option><option>Keep silent null-on-failure as-is</option></question>
    <question blocks="FR-021">Should the unbuilt comparison synthesis report and speculative v2.0 scaffolding (Hero.ImagePath UI branches, CrimeIncident.Latitude/Longitude, GCP e2-micro deploy) stay in scope or be trimmed?<option>Keep speculative schema/UI hooks for v2.0 and implement the synthesis report</option><option>Remove unused ImagePath img branches and dead template CSS/About link while keeping DB columns for v2.0</option><option>Trim all speculative fields and drop the synthesis report from docs</option></question>
    <question blocks="FR-008">Should crime ingestion wrap its delete-and-reload in a PostgreSQL transaction, and should hero ingestion guard against overwriting seed-data/heroes.json on partial or failed pulls?<option>Wrap crime delete+insert in a transaction and use atomic temp-file swap with minimum-hero guard for heroes.json</option><option>Keep current CLI behavior as local dev scripts and document manual recovery</option><option>Add automated integration tests for both ingestion CLIs alongside transactional writes</option></question>
    <question blocks="FR-017">Because this read-only audit could not execute mutating DB or live Gemini runs, has the current Gemini path (including the missing StateHasChanged() after generatingReports = false at DeployReports.razor:187) been verified end-to-end in a live browser?<option>Fix the missing StateHasChanged() and run a live browser E2E walkthrough on Gemini</option><option>Add an automated Web integration test with a stubbed GeminiHeroReportService</option><option>Defer live verification until deployment</option></question>
    <question blocks="nothing">Should gitignored local draft docs (docs/HANDOFF.md, docs/SCHEMA.md) be updated or removed, and should README.md and .env.example be updated to reflect hero search, auto-generated reports, and GEMINI_MODEL?<option>Update README.md, .env.example, and EngineeringLog.md to match code and archive/remove stale HANDOFF.md and SCHEMA.md</option><option>Revert code to match EngineeringLog.md (manual Generate button) and update SCHEMA.md to text</option><option>Leave historical docs frozen as point-in-time records and treat SPEC.md as canonical</option></question>
    <question blocks="nothing">What measurable success criteria define completion for SuperHeroOps (currently unstated in all project docs)?<option>Define explicit verification gates (test coverage across Data/Web, browser E2E, live cloud deploy)</option><option>Define local portfolio demo readiness as the sole success criterion</option></question>
  </open_questions>
  <gate_report stage="requirements_code" date="2026-12-12">
    <check n="1" result="pass">All 21 FRs have path+line/symbol evidence; all 6 confirmed FRs cite doc, code, and passing xUnit tests.</check>
    <check n="2" result="pass">All 43 components have a class (required/incidental/speculative/dead) and grep or call-graph evidence.</check>
    <check n="3" result="pass">Both conflict FRs (FR-016, FR-017) and the doc_only FR (FR-021) appear in discrepancies and open_questions.</check>
    <check n="4" result="pass">.env was not read; zero API keys, tokens, or database passwords appear in output (file:line citations only).</check>
    <check n="5" result="pass">git status -- SuperHeroOps shows only docs/KICKOFF/SPEC.audit.md added (unrelated edits exist outside SuperHeroOps/).</check>
    <summary>Audited SuperHeroOps (.NET 10 Blazor Server, EF Core/PostgreSQL, two ingestion CLIs, 38 passing Core unit tests) against README.md, EngineeringLog.md, HANDOFF.md, and SCHEMA.md. Extracted 21 requirements (6 confirmed, 12 code_only, 2 conflict, 1 doc_only), 10 data contracts, 43 components, 8 constraints, 14 debt items, 10 doc-vs-code discrepancies, and 8 open questions. Major findings: Step 3 auto-triggers unbounded paid Gemini calls on render (contradicting EngineeringLog), GeminiHeroReportService silently swallows errors with blind JSON retries and no timeout, DeployReports omits StateHasChanged() after finishing, crime reload is non-transactional, and score/report tables lack unique constraints while /compare double-writes on prerender. Live DB/Gemini runs were not executed (read-only rule X2) and measurable success criteria remain unknown.</summary>
  </gate_report>
</requirements_spec>