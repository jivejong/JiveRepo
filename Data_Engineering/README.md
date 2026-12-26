# Databricks Portfolio Notebooks

Five Databricks notebooks in costume. The themes are cosmetic; the engineering underneath (medallion architecture, keeping deterministic logic apart from LLM calls, retry handling, retrieval) is the point.

## Description

| Notebook | What it demonstrates |
| --- | --- |
| [`Gringotts_Financial.ipynb`](#gringotts-complaint-triage) | Bronze→Silver→Gold pipeline with LLM-as-judge evaluation, separate generation and scoring calls, and per-row diagnostics |
| [`Spinal_Tap.ipynb`](#spinal-tap-unstructured-documents-to-semantic-search) | PDF library → chunked, metadata-tagged knowledge base → vector search retrieval |
| [`wayne_stark.ipynb`](#project-wayne-stark) | EAV-to-dimensional data modeling, composite scoring, multi-step LLM synthesis |
| [`Spiderman_Karen.ipynb`](#project-karen) | Deterministic pre-filtering to cut LLM token cost, concurrent API calls with backoff, geospatial visualization |
| [`zork.ipynb`](#zork-the-unofficial-python-edition) | Data-driven state machine in plain Python |

## Design and architecture

Four of the notebooks are data pipelines. Three of those call Gemini (Gringotts, Wayne-Stark, K.A.R.E.N.); Spinal Tap calls no LLM, and Zork is a game.

**Shared by the three Gemini notebooks:**

- **Deterministic logic and LLM inference stay separate.** Routing, scoring weights and composite indices are computed in Spark or SQL. The LLM gets the work that needs language: sentiment, summaries, persona writing and qualitative synthesis.
- **Retries with backoff.** Calls that return structured data retry on 429, 500, 502, 503, 504 and on request failures, with jittered exponential backoff. The final synthesis calls in Wayne-Stark and K.A.R.E.N. are single requests with no retry.
- **JSON for anything parsed downstream.** Those calls request `responseMimeType: application/json`. The two synthesis calls return prose for a person to read.

**Where they differ:**

| Notebook | How calls run | Calls per run, not counting retries |
| --- | --- | --- |
| Gringotts | One at a time | Grows with the sample: up to three per complaint |
| Wayne-Stark | Three concurrent, then one synthesis | 4 |
| K.A.R.E.N. | Three concurrent, then one synthesis | 4 |

Each pipeline notebook writes to its own Unity Catalog schema, so you can drop one without touching the others.

## Quick start

Zork needs nothing: import `zork.ipynb` into any notebook environment that supports `input()` and run it.

For a Gemini notebook (K.A.R.E.N. shown):

1. Import `Spiderman_Karen.ipynb` into your Databricks workspace.
2. Get the `us_crime_data` share from Databricks Marketplace.
3. Create the schema:

   ```sql
   CREATE SCHEMA IF NOT EXISTS workspace.spidey;
   ```

4. Add your Gemini API key as a secret named `gemini_api_key` in that schema. In Catalog Explorer, open the schema, click **Create > Secret**, then enter the name and value.
5. Run the notebook from top to bottom.

For the other notebooks, use the share and schema listed under [Configuration](#configuration). Spinal Tap has [extra setup](#spinal-tap-unstructured-documents-to-semantic-search).

## Requirements

- A Databricks workspace with Unity Catalog.
- To read the secret: serverless environment version 4 or above, or Databricks Runtime 17.3 LTS or above ([Unity Catalog secrets](https://docs.databricks.com/aws/en/security/secrets/unity-catalog-secrets)).
- A Gemini API key, for Gringotts, Wayne-Stark and K.A.R.E.N.
- Databricks Marketplace shares: `consumer_complaints`, `us_cities_demographics`, `us_crime_data`.
- A Databricks AI Search index and your own PDFs, for Spinal Tap.

The notebooks install their own Python packages with `%pip`.

## Configuration

Settings are constants near the top of each notebook's code cells.

| Notebook | Schema | Model | Marketplace share | Size and limits |
| --- | --- | --- | --- | --- |
| Gringotts | `workspace.gringotts` | `gemini-3.5-flash-lite` | `consumer_complaints` | 20 complaints, 4 attempts per call |
| Wayne-Stark | `workspace.wayne_stark` | `gemini-3.1-flash-lite` | `us_cities_demographics` | Top 3 cities, 4 attempts per extraction call |
| K.A.R.E.N. | `workspace.spidey` | `gemini-3.5-flash-lite` | `us_crime_data` | Top 3 schools, 4 attempts per extraction call |
| Spinal Tap | `workspace.spinal_tap` | none | none | 900-character chunks, 150 overlap, top 5 results |
| Zork | none | none | none | none |

Each Gemini notebook reads its key from its own schema:

```python
dbutils.secrets.get(catalog="workspace", schema="<schema>", key="gemini_api_key")
```

You can also create the secret with the Databricks CLI, whose `secrets-uc` commands are in Public Preview. The value is a command-line argument, so it can end up in your shell history.

```bash
databricks secrets-uc create-secret gemini_api_key workspace <schema> <your-key>
```

## Usage

### Gringotts Complaint Triage

**`Gringotts_Financial.ipynb`**

A medallion pipeline on the CFPB Consumer Complaint Database that uses an LLM as judge. The four Hogwarts "Houses" are four response personas (advocacy, analysis, practical resolution, strategy), and "Dumbledore" is the evaluator.

| Layer | What happens |
| --- | --- |
| Bronze | Pulls 20 complaints with narrative text from the Marketplace share |
| Silver | Routes each complaint to a House by its CFPB `Issue`, balancing unmapped issues, then adds Gemini sentiment and summary |
| Responses | The House persona writes a response; a separate call scores it on 7 dimensions; Spark computes the weighted composite |
| Gold | Business-friendly names, keeping status, retry count, latency and model version |
| Dashboard views | 9 presentation-only views, with no inference |

- Routing is a fixed lookup table. The prompt tells the model the routing is final.
- The evaluator scores relevance, grounding, complaint-addressed, actionability, professionalism, persona fidelity and completeness. Its anchors reserve 9s and 10s for exceptional cases, because unconstrained LLM judges cluster near the top.
- Each enrichment row records an error type, HTTP status, retry count, model version and latency, so you can diagnose a run without calling the API again.
- The row limit keeps the demo cheap to re-run. It is not production sizing guidance.

**Stack:** PySpark, Spark SQL, Delta Lake, Gemini via REST, Unity Catalog.

### Spinal Tap: Unstructured Documents to Semantic Search

**`Spinal_Tap.ipynb`**

Turns 14 PDF books (music theory, music business, copyright, marketing, business law, entrepreneurship, filmmaking) into something you can question in plain English.

- **Bronze:** PyMuPDF extracts text page by page, strips header noise, normalizes whitespace and skips pages under 150 characters.
- **Silver:** 900-character chunks with 150 characters of overlap and punctuation-aware boundaries. Each keeps its book, page and sequence, and a guard stops the cursor from looping.
- **Gold:** a domain tag assigned by book title, not inferred by an LLM.
- **Retrieval:** Databricks AI Search indexes the Gold table. The last cell is a question loop that returns the closest chunks with book, page, domain and text.

Retrieval is deliberately generation-free: it shows the evidence instead of writing an answer. A persona layer, such as an LLM answering as the band's manager, could sit on top without changing the layers below.

**Setup.** The notebook does not contain the books or create the search index:

1. Run the first cell to create the schema and the `raw_books` volume.
2. Upload your PDFs to the volume. The Gold cell tags domains by exact book title, taken from the filename; any other title is tagged `unclassified`.
3. Run the cells through the one that enables change data feed on the Gold table.
4. In Databricks AI Search, create the index `workspace.spinal_tap.vector_search_index` on `workspace.spinal_tap.gold_chunks`, embedding the `text` column, with `chunk_id` as the key.
5. Run the remaining cells.

**Stack:** PyMuPDF, PySpark, Delta Lake, Databricks AI Search.

### Project Wayne-Stark

**`wayne_stark.ipynb`**

_Multi-dimensional urban triage._ Turns a long-format (EAV) city demographics dataset into a ranked intervention plan across two "philanthropic" domains: the Wayne Foundation (economy and education) and Stark Industries (health and infrastructure).

1. **Dimensional modeling:** pivots the rows into three wide Delta tables (economic distress, health deficits, vulnerable demographics), filtering to `Gender = 'Both'` and `Race_Ethnicity = 'All'` to avoid double counting.
2. **Composite scoring:** joins the tables and computes a weighted `Intervention_Priority_Score`. Graduation and preschool enrollment rates are inverted into deficits so every input points the same way, and `coalesce()` keeps missing values from inflating a score.
3. **Synthesis:** Gemini writes a structured brief for each of the top 3 cities, then a second pass turns the briefs into a 3-paragraph executive memo.

The interesting part is the scoring model: metrics where higher is worse and metrics where lower is worse have to meet in one index without quietly distorting the ranking.

**Stack:** Spark SQL, PySpark, Delta Lake, Gemini via REST, `concurrent.futures`.

### Project K.A.R.E.N.

**`Spiderman_Karen.ipynb`**

_AI-enriched threat analysis._ Raw datasets should not go straight to an LLM, so data engineering does the heavy lifting and the model only synthesizes.

1. **Filtering:** reads NYC public school crime data, fills null numbers with `coalesce()`, and computes a weighted `Spidey_Threat_Score` to pick the top 3 schools before any model is involved.
2. **Extraction:** three concurrent Gemini calls turn the rows into JSON tactical briefs.
3. **Map:** Folium draws the three locations on OpenStreetMap tiles, with attribution, custom popups and an auto-fit view.
4. **Recommendation:** a fourth call weighs student population against threat level.

**Stack:** PySpark, Unity Catalog, Gemini via REST, `concurrent.futures`, Folium.

### Zork: The Unofficial Python Edition

**`zork.ipynb`**

A notebook-safe rebuild of the text adventure, with no Spark and no APIs. It applies the same separation of data from logic to a game engine.

- Rooms, exits and actions are data in a `rooms` dict, so a new room is a new entry, not another `elif`.
- A `game_state` dict tracks inventory, the mailbox and the ogre.
- Exits are either a room name or a conditional entry (`required_item`, `target_room`, `fail_message`), for paths such as vines that need a machete.
- Named sentinels such as `__ATTACK_OGRE__` route special cases without putting code in the data.
- Dying or winning offers a respawn or replay instead of crashing the kernel.

**Stack:** plain Python and an `input()` loop.

## Layout

```text
Data_Engineering/
├── Gringotts_Financial.ipynb
├── Spinal_Tap.ipynb
├── Spiderman_Karen.ipynb
├── wayne_stark.ipynb
├── zork.ipynb
├── license
└── README.md
```

## Skills and technologies demonstrated

- **Data engineering:** PySpark, Spark SQL, Delta Lake, medallion architecture, EAV-to-dimensional modeling, Unity Catalog schemas and secrets.
- **LLM integration:** structured JSON output, LLM-as-judge evaluation, retry and backoff, concurrent calls.
- **Retrieval:** PDF extraction, chunking, deterministic metadata, vector search.
- **Presentation:** dashboard views and Folium maps.

## Notes

### On other platforms

The notebooks were built in a small, free or entry-level Databricks setup: limited samples, cells run by hand and hand-written retry code. This table is a sketch of how the same design would map elsewhere. None of it is built or tested.

| Platform | Orchestration | LLM calls | Retrieval and documents | Governance |
| --- | --- | --- | --- | --- |
| Paid Databricks | Lakeflow pipelines, Workflows, Asset Bundles | Model Serving | Vector Search with index sync | Unity Catalog access controls, MLflow tracking |
| Snowflake | Streams and Tasks, Snowpark | Cortex functions | Cortex Search | RBAC, object tagging |
| BigQuery | Dataform, Cloud Composer | `ML.GENERATE_TEXT()` | `VECTOR_SEARCH()`, Document AI | Dataplex |
| Microsoft Fabric | Data Factory pipelines, Fabric notebooks | Azure OpenAI | Azure AI Search | Purview |
| AWS | Glue or EMR, Step Functions or MWAA | Bedrock | Bedrock Knowledge Bases, Textract | Glue Data Catalog, Lake Formation |

## Attribution

Released under the [MIT License](license), Copyright (c) 2026 Jong Lee.

- Data comes from Databricks Marketplace shares: the CFPB Consumer Complaint Database, NYC public school crime data and US big-city demographic indicators.
- Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.
- The Spinal Tap source PDFs are not included.
- Pop-culture names are used as themes and belong to their respective owners.
