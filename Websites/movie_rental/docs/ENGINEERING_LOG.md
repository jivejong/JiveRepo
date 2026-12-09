# Engineering Log — Blockbuster vs. Hollywood Video

This log documents the architectural pivots, data-engineering trade-offs, and debugging notes from building the **Blockbuster vs. Hollywood Video** client-side CSV join engine.

---

## 1. Architecture Pivot: Upload Tool → Front-Loaded Store Terminal

**Initial Concept:** A drag-and-drop CSV utility where users upload two files and toggle SQL join types (`INNER`, `LEFT ANTI`, `RIGHT ANTI`, `FULL OUTER`).

**Pivot:** While functional, requiring portfolio reviewers to hunt down and upload two matching CSVs creates friction. We pivoted to a **front-loaded lookup terminal** that fetches both catalogs concurrently on `DOMContentLoaded` via `Promise.all([fetch('./blockbuster.csv'), fetch('./hollywood.csv')])`.

**Result:** Zero-friction UX that feels like an actual 1990s/2000s store inventory terminal, while still running a genuine client-side ETL pipeline on every boot.

---

## 2. Dataset Sizing & Performance Budgeting

During data sourcing, we evaluated two versions of the 1945–2010 movie dataset (~20,414 rows):
- **Overview version (~8 MB raw):** Rejected. Holding 20,000+ multi-sentence plot overviews in UTF-16 JavaScript strings balloons memory usage (~30–50 MB) and adds noticeable main-thread parse latency on mobile devices.
- **Tagline version (~1.4 MB per file, ~2.9 MB combined):** Selected. Compresses well over Gzip/Brotli, fits the punchy retro terminal aesthetic, and parses + joins in a fraction of a second on the main thread without needing a Web Worker.

### Why Two Separate CSVs Instead of a Self-Join?
An earlier master file (`movies.csv`) contained both `Blockbuster_qty` and `Hollywood_qty` on the same row. Performing a self-join on a single file would have been artificial. Splitting the data into two distinct files with mismatched schemas (`BB_ID` / `Blockbuster_qty` vs. `HW_ID` / `Quantity`) made the client-side hash join authentic.

---

## 3. Data-Engineering Decisions & "Dirty Data" Resilience

Rather than sanitizing every edge case out of the CSVs beforehand, we intentionally preserved realistic production imperfections so the JavaScript engine could demonstrate defensive ETL handling:

1. **Composite Natural Join Key (`normalized(title) + '|' + isoDate`):**
   - Joining on IDs was impossible because two independent chains maintain separate primary key spaces (`BB_ID` vs. `HW_ID`).
   - Joining on `title` alone caused collisions for remakes (e.g., multiple versions of *Hamlet* across 1969, 1980, etc.).
   - Keying on `normalized(title) + '|' + isoDate` cleanly separates remakes while matching identical releases across both chains in $O(N + M)$ time.
2. **Custom RFC-4180 Parser:**
   - Naive `line.split(',')` broke on hundreds of rows containing commas inside titles (e.g., `"Nana, the True Key of Pleasure"`) and taglines (e.g., *Forrest Gump*).
   - Implemented a ~50-line character-by-character state machine supporting double-quoted fields, escaped `""` quotes, and both `\r\n` and `\n` line endings.
3. **Preserved Production Quirks:**
   - **9 duplicate `(title, release_date)` rows:** Collapsed during `Map` indexing and counted in the telemetry bar.
   - **5 missing `HW_ID`s & 1 missing `runtime`:** Handled without throwing `NaN` or `undefined` into the DOM (`UNASSIGNED` / `N/A` badges).
   - **32 zero-stock Hollywood rows (including 30 Blockbuster-only titles):** Preserved so users can filter for `Blockbuster Only (HW Out)` and see `OUT OF STOCK` badges in action.
4. **Inventory Rescaling (`hollywood_v2.csv` → `hollywood.csv`):**
   - The initial Hollywood quantity column sat on a `0–30` scale while Blockbuster ranged up to `14,075`, making visual head-to-head comparisons lopsided.
   - Rescaled Hollywood's quantities to match Blockbuster's distribution (mean `119.86` vs. `132.42`, Blockbuster leading on 51.4% of titles, Hollywood on 34.4%, and 14.2% ties) while preserving all 32 zero-stock rows and dirty-data quirks.

---

## 4. UI & DOM Performance Optimizations

- **Debounced Search (100ms):** Prevents redundant full-catalog scans on every keystroke across 20,000+ records.
- **Pre-Lowercased Search Fields:** `titleLower` and `taglineLower` are computed once during ETL so live filtering avoids allocating thousands of temporary strings per keystroke.
- **Single-Reflow Rendering (`DocumentFragment` + 50-Row Cap):** Rendering 20,000 `<tr>` nodes would lock the browser. The results terminal caps DOM output at the top 50 matches and appends them in a single `DocumentFragment` batch.
- **Event Delegation:** A single click listener on `<tbody>` handles row selection instead of attaching 50 individual listeners.
- **2010 Cutoff Easter Egg:** Enforced both at ETL time (`year > 2010` excluded) and at query time (detecting years `2011–2029` and well-known post-2010 titles to display the historical 2010 store-closure notice).

---

## 5. Local Dev & Deployment Notes

- **CORS on `file://`:** Opening `index.html` directly from disk triggers browser CORS blocks on `fetch()`. Solved by serving via `python -m http.server` during development and adding a graceful fallback (`PREVIEW SAMPLE` + `FileReader` modal) so the HTML file remains self-contained and testable anywhere.
- **Windows Port `8000` `TIME_WAIT`:** Encountered lingering socket reuse on port `8000` during local testing; verified clean behavior on alternate ports (`8888`) and confirmed `TIME_WAIT` release before returning to `8000`.