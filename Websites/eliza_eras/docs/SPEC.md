# Technical & Product Specification: ELIZA // Through the Eras

## 1. Overview & Constraints
* **Project Name:** ELIZA // Through the Eras
* **Goal:** A client-side, deterministic conversational state machine inspired by Joseph Weizenbaum’s 1966 `DOCTOR` script, upgraded with multi-clause scoring, session memory, real-time telemetry, and hot-swappable generational personas.
* **Hard Constraints:**
  * **Zero external runtime dependencies** (no npm packages, frameworks, or LLM API calls).
  * **Total bundle budget:** `< 200 KB` uncompressed (currently `~40 KB` across all 5 files).
  * **Native ES Modules (`type="module"`)** served over standard HTTP/HTTPS.

---

## 2. System Architecture

```text
┌───────────────────┐      select / input       ┌───────────────────┐
│     index.html    │ ────────────────────────► │      app.js       │
│   & styles.css    │ ◄──────────────────────── │  (UI Controller)  │
└───────────────────┘   DOM updates + telemetry └─────────┬─────────┘
                                                          │
                                       processInput(text) │ setRuleset(era)
                                                          ▼
┌───────────────────┐       imports schema      ┌───────────────────┐
│      eras.js      │ ────────────────────────► │     engine.js     │
│  (Data / Rules)   │                           │  (State Machine)  │
└───────────────────┘                           └───────────────────┘
```

### Separation of Concerns
1. **`engine.js` (`ElizaEngine`):** Pure, DOM-agnostic JavaScript class. Holds all mutable conversation state (`turnCount`, `memoryStack`, `usedResponses`, `topicCounts`, `entities`) and executes the NLP-lite pipeline.
2. **`eras.js` (`BASE_SYNONYMS`, `ERAS`):** Pure declarative data module exporting generational personas. Contains zero control-flow logic.
3. **`app.js`:** Thin DOM orchestration layer handling event listeners, typewriter rendering, `data-era` theme switching, and Inspector telemetry binding.
4. **`styles.css`:** Tokenized CSS custom properties scoped to `body[data-era="<id>"]`.
5. **`index.html`:** Semantic split-pane shell (Chat Terminal + Collapsible Telemetry Inspector).

---

## 3. Data Contracts & Schemas

### 3.1 Era Ruleset Schema (`eras.js`)
Every entry in `ERAS[id]` must conform to:

```ts
interface EraRuleset {
  id: string;                          // Matches <option value="..."> and [data-era="..."]
  name: string;                        // Display sender label in chat log
  greeting: string;                    // Initial message rendered on boot/reset
  synonyms: Record<string, string>;    // Era-specific slang -> canonical trigger word
  reflections: Record<string, string>; // First-person <-> second-person pronoun map
  rules: Rule[];                       // Unsorted array (engine sorts descending by weight)
  fallbacks: string[];                 // Non-repeating fallback prompts
}

interface Rule {
  keyword: string;                     // Telemetry identifier
  weight: number;                      // Priority score (recommended range: 50–100)
  memorize: boolean;                   // If true, pushes match onto memoryStack
  patterns: Pattern[];
}

interface Pattern {
  regex: string;                       // Case-insensitive regex string matched against normalized clause
  responses: string[];                 // Templates supporting {1}, {2}... 1-indexed capture groups
}
```

### 3.2 Engine Telemetry Output (`engine.processInput()`)
`processInput(rawInput: string)` returns `null` on empty input, or:

```ts
interface EngineResult {
  reply: string;
  trace: {
    turn: number;
    clauses: string[];
    matchedKeyword: string | null;
    weight: number;
    captured: string[];
    source: "pattern_match" | "memory_recall" | "theme_synthesis" | "entity_recall" | "fallback";
    topicCounts: Record<string, number>;
    entities: string[];
    memoryQueueSize: number;
  };
}
```

### 3.3 CSS Theme Token Contract (`styles.css`)
Any new persona theme must define these custom properties under `[data-era="<id>"]`:
* `--bg`, `--surface`, `--surface-alt`
* `--fg`, `--fg-muted`
* `--accent`, `--accent-fg`
* `--border`, `--font`, `--radius`, `--shadow`, `--scanlines`

---

## 4. Processing Pipeline (`ElizaEngine.processInput`)
1. **Entity Extraction (`#extractEntities`):** Scans raw, cased input for mid-sentence capitalized tokens (`(?<!^|\.\s+)\b[A-Z][a-z]{2,}\b`) and stores unique values in `this.entities`.
2. **Clause Segmentation (`#splitClauses`):** Splits input on terminal punctuation (`[.!?;]+`) and contrast conjunctions (`but`, `however`, `although`, `yet`).
3. **Normalization (`#normalize`):** Lowercases each clause, strips punctuation (preserving apostrophes), and maps tokens through `{ ...BASE_SYNONYMS, ...ruleset.synonyms }`.
4. **Topic Tracking (`#trackTopics`):** Increments counters for canonical themes (`family`, `work`, `emotion`).
5. **Global Rule Ranking (`#matchBestRule`):** Evaluates all clauses against rules sorted by `weight` descending; executes the single highest-weighted match globally and pushes secondary `memorize: true` matches onto `this.memoryStack`.
6. **Reflection & Reassembly (`#reflect`, `#assembleResponse`):** Swaps pronouns in captured groups, selects an unused response template where available, and interpolates `{1}`, `{2}`, etc.
7. **Fallback Hierarchy:** If no rule matches:
   * **Even turns with non-empty `memoryStack`:** Pops oldest queued memory (`memory_recall`).
   * **Topic count `>= 3`:** Synthesizes recurring theme and resets that topic's counter (`theme_synthesis`).
   * **Random entity check (`45%` chance if entities exist):** Prompts about most recent proper noun (`entity_recall`).
   * **Default:** Selects random era fallback (`fallback`).

---

## 5. Planned Backlog (V2)
* [ ] **URL Hash Routing:** Sync `eraSelect.value` with `location.hash` (`#boomer`, `#genx`, `#millennial`, `#genz`).
* [ ] **Live Rule Sandbox:** Allow editing a rule's regex/weight directly inside the Inspector drawer without reloading.
* [ ] **Transcript Export:** Download current session + telemetry trace as `.json` or `.md`.
* [ ] **Audio Toggle:** Optional Web Audio API keystroke clicks / modem tones per era (zero external `.mp3` assets).