# Blockbuster vs. Hollywood Video — 1945–2010 Store Inventory Lookup Terminal

A zero-dependency, client-side relational data engine and retro split-screen lookup terminal built with semantic HTML, modern CSS Grid, and pure Vanilla JavaScript.

On page load, the application concurrently fetches two separate company inventory catalogs (`blockbuster.csv` and `hollywood.csv` — ~20,414 rows each, ~2.9 MB combined), parses them with a custom RFC-4180 state-machine parser, executes an $O(N + M)$ `Map`-based hash join in the browser, and lets users search head-to-head shelf inventory from **1945 through 2010**.

---

## Key Features

- **Zero-Dependency Vanilla Stack:** No frameworks, no build tools, no bundlers, and no external CSV/data libraries.
- **Custom RFC-4180 CSV Parser:** Character-by-character state machine that safely handles quoted fields, escaped quotes, and embedded commas inside movie titles and taglines.
- **Client-Side $O(N + M)$ Hash Join:** Indexes both catalogs into native JavaScript `Map` structures keyed by `normalized(title) + '|' + isoDate` to keep remakes (e.g., multiple versions of *Hamlet*) distinct while avoiding $O(N \times M)$ nested loops.
- **Dirty-Data Resilience:** Gracefully handles real-world production quirks—collapsing duplicate rows, normalizing mixed date formats (`M/D/YYYY` and `YYYY-MM-DD`), flagging missing IDs as `UNASSIGNED`, and surfacing `0`-stock shelves.
- **2010 Store-Closure Cutoff:** Hollywood Video liquidated in May 2010 and Blockbuster filed for Chapter 11 in September 2010. Queries targeting years or titles after 2010 return zero inventory records and trigger a retro **STORE CLOSED — 2010 CUTOFF** notice.
- **Split-Screen 90s Brand UI:** CSS Grid split comparison stage contrasting Blockbuster Video's Royal Blue / Ticket Yellow motif against Hollywood Video's Cinema Red / Marquee Gold motif, paired with a high-contrast CRT/terminal results table.
- **Live ETL Telemetry Strip:** Displays real-time parse + join execution time (`performance.now()`), total joined titles, collapsed duplicates, missing IDs, and zero-stock flags.

---

## Data Schema

The two CSV catalogs intentionally use mismatched schemas to reflect real-world multi-vendor data integration:

| Field | `blockbuster.csv` | `hollywood.csv` | Join / Normalization Behavior |
| :--- | :--- | :--- | :--- |
| **Store ID** | `BB_ID` | `HW_ID` | Independent ID spaces; missing values flagged as `UNASSIGNED` |
| **Title** | `title` | `title` | Trimmed, lowercased, whitespace-normalized (part 1 of composite key) |
| **Release Date** | `release_date` | `release_date` | Normalized to ISO `YYYY-MM-DD` (part 2 of composite key) |
| **Runtime** | `runtime` | `runtime` | Parsed to integer minutes; `0` or blank rendered as `N/A` |
| **Tagline** | `tagline` | `tagline` | Coalesced across both sources; blank rendered as *No tagline on file* |
| **Inventory** | `Blockbuster_qty` | `Quantity` | Mapped to side-by-side shelf counts and relative share bars |

---

## Running Locally

Because browsers block `fetch()` requests over the `file://` protocol (CORS), serve the project folder over a local HTTP server:

```bash
# Python 3 (macOS / Linux)
python3 -m http.server 8000

# Python (Windows)
python -m http.server 8000
```

Then open **`http://localhost:8000`** in your browser. Ensure `index.html`, `blockbuster.csv`, and `hollywood.csv` sit in the same directory.

> **Fallback Mode:** If opened directly via `file://` or in a static preview sandbox without the CSVs, the app automatically falls back to an embedded 25-row sample dataset (preserving all dirty-data edge cases) and provides a **Load Local CSVs** modal in the footer to test full files via the `FileReader` API.

---

## Project Structure

```text
blockbuster-vs-hollywood/
├── index.html          # Self-contained HTML, CSS Grid theming, and Vanilla JS ETL engine
├── blockbuster.csv     # 20,414-row Blockbuster Video inventory catalog (1945–2010)
├── hollywood.csv       # 20,414-row Hollywood Video inventory catalog (1945–2010)
├── README.md           # Project overview and usage guide
└── ENGINEERING_LOG.md  # Architecture decisions, data audits, and performance notes
```