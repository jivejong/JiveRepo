# ELIZA // Through the Eras

A zero-dependency, client-side reimagining of Joseph Weizenbaum’s 1966 Rogerian psychotherapist chatbot—built in vanilla HTML, CSS, and ES6 JavaScript in under **200 KB**.

Instead of a single static script, **ELIZA // Through the Eras** decouples the pattern-matching state machine from swappable generational rulebooks and CSS custom-property skins, letting users switch seamlessly from a 1966 phosphor terminal to 1990s Windows 95, 2010s millennial therapy-speak, or 2020s Gen Z brainrot.

---

## Key Engineering Highlights

### 1. Upgrades Over the 1966 `DOCTOR` Engine

- **Cross-Clause Global Ranking:** Splits compound inputs on punctuation and conjunctions (`but`, `however`, `yet`), scores every clause independently, and executes the highest-weighted rule across the full input while queuing secondary clauses for delayed recall.
- **Two-Tier Synonym Normalization:** Merges a shared English canonical dictionary (`BASE_SYNONYMS`) with era-specific slang maps so cross-generational phrasing still triggers core rules without losing persona-specific vocabulary in captured groups.
- **Session Theme & Entity Memory:** Tracks recurring canonical topics (`family`, `work`, `emotion`) and mid-sentence proper nouns across turns, surfacing synthesis prompts when a user repeatedly circles back to the same subject.
- **Real-Time Telemetry ("Under the Hood" Inspector):** Every turn emits a structured trace object detailing the active matching strategy (`pattern_match`, `memory_recall`, `theme_synthesis`, `entity_recall`, or `fallback`), rule priority weights, reflected capture groups, and memory queue depth.

### 2. Generational Personas & UI Skins

Switching eras hot-swaps both the active `ElizaEngine` ruleset and a `data-era` attribute on `<body>`, cascading CSS variables without layout shifts:

| Era                    | Persona                       | Visual Theme                                        |
| :--------------------- | :---------------------------- | :-------------------------------------------------- |
| **1966 // Boomer**     | Stoic MIT mainframe analyst   | Phosphor green CRT with scanline overlay            |
| **1994 // Gen X**      | Deadpan latchkey slacker      | Windows 95 beveled chrome & teal desktop            |
| **2014 // Millennial** | Burnout-aware therapy-speak   | Soft pastel cards & rounded modern sans-serif       |
| **2026 // Gen Z**      | Terminally online lore-hunter | High-contrast OLED dark mode with neon lime accents |

---

## Project Structure

```text
eliza_eras/
├── index.html   # Split-pane workspace & live telemetry inspector
├── styles.css   # Era-driven CSS variables, CRT scanlines & responsive layout
├── eras.js      # Decoupled synonym maps, reflections, ranked rules & fallbacks
├── engine.js    # Pure state machine, regex parser & trace generator
└── app.js       # DOM bindings, era hot-swapping & typewriter renderer
```

---

## Running Locally

Because the app uses native ES Modules (`<script type="module">`), serve the directory over HTTP rather than opening `index.html` directly via `file://`:

```bash
# Using Node.js (npx)
npx serve .

# Or using Python 3
python3 -m http.server 8080
```

Then open `http://localhost:3000` (or `http://localhost:8080`) in your browser.

---

## Extending the Engine

To add a new persona, export a new object in `eras.js` following the standard schema (`id`, `name`, `greeting`, `synonyms`, `reflections`, `rules`, `fallbacks`, and optionally `memory`), add a corresponding `<option>` in `index.html`, and define a `[data-era="your-id"]` variable block in `styles.css`.
