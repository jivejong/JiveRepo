# Blockbuster vs. Hollywood Video

Two video chains, one search box, and no late fees.

## Description

A store inventory terminal for 1945 to 2010. When the page loads, it fetches two company catalogs (`blockbuster.csv` and `hollywood.csv`, about 20,414 rows each and 2.9 MB combined), joins them in the browser, and lets you compare shelf stock title by title.

## Design/Architecture

```text
fetch(2 CSVs) -> CSV parser -> normalize -> Map-based hash join -> render + telemetry
```

- **Parser:** a character-by-character RFC-4180 state machine handles quoted fields, escaped quotes, and embedded commas.
- **Join:** both catalogs are indexed by normalized title plus ISO release date, so remakes stay distinct and the join is O(N + M).
- **Dirty data:** duplicate rows collapse, mixed date formats normalize, missing IDs show as `UNASSIGNED`, and zero-stock shelves stay visible.
- **Rendering:** search is debounced by 100 ms and the results table stops at 50 rows.

| Field | `blockbuster.csv` | `hollywood.csv` | Join behavior |
| :--- | :--- | :--- | :--- |
| Store ID | `BB_ID` | `HW_ID` | Separate ID spaces |
| Title | `title` | `title` | Trimmed and lowercased; first part of the key |
| Release date | `release_date` | `release_date` | ISO date; second part of the key |
| Runtime | `runtime` | `runtime` | Minutes; blank or `0` shows `N/A` |
| Tagline | `tagline` | `tagline` | Taken from either source |
| Inventory | `Blockbuster_qty` | `Quantity` | Shelf counts and share bars |

## Quick start

From this folder:

```sh
python -m http.server 8000
```

Open `http://localhost:8000`.

If you open `index.html` directly from disk, the page uses a built-in 25-row sample and offers **Load Local CSVs** for the full files.

## Requirements

- A modern browser.
- A static web server for the full catalogs.
- An internet connection for the Google Fonts typefaces.

## Usage

- Search by title or tagline, or filter by release year.
- Use the filter pills for inventory status and era, or the quick-try chips to see the edge cases.
- Click a result row to compare the two stores side by side.
- Search past 2010 to see the **STORE CLOSED** notice. Both chains closed stores that year, and the catalogs end there.

The footer shows parse and join time, joined titles, collapsed duplicates, missing IDs, and zero-stock counts.

## Layout

- `index.html`: the page, styles, and code
- `blockbuster.csv`, `hollywood.csv`: the two catalogs
- `movies.csv`: an earlier single-file catalog the page does not load
- `docs/`: [specification](docs/SPEC.md) and [engineering log](docs/ENGINEERING_LOG.md)

## Skills and Technologies Demonstrated

- Client-side ETL: parsing, normalizing, and joining data
- Handling imperfect data without dropping it
- Responsive split-screen layout with CSS Grid

## Attribution

Blockbuster and Hollywood Video are trademarks of their owners. Code is under the [MIT License](../../LICENSE).
