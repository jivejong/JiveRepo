# Engineering Log: ELIZA // Through the Eras

## Entry 001 — Core Architecture & Footprint Strategy
* **Decision:** Build with vanilla ES6 modules and zero build tooling rather than React/Vite or an external NLP library.
* **Rationale:** Keeps total payload around `~40 KB` (well under the `200 KB` target), eliminates cold-start/API-key failure modes for portfolio visitors, and demonstrates raw DOM and state-machine fundamentals.
* **Trade-off:** Native `<script type="module">` requires an HTTP server (`npx serve` or `python3 -m http.server`) during local development due to browser CORS restrictions on `file://` module imports.

---

## Entry 002 — Multi-Clause Global Scoring vs. 1966 First-Match Behavior
* **Context:** Weizenbaum’s 1966 algorithm split sentences on delimiters and stopped on the *first* clause that matched any keyword—meaning `"I got coffee today, but my mother is furious with me"` would often latch onto low-priority words in the first clause.
* **Implementation:** `ElizaEngine.processInput()` now evaluates *all* clauses first, collects candidate matches, sorts globally by `rule.weight`, executes the highest-priority match, and pushes secondary `memorize: true` candidates onto `this.memoryStack`.
* **Result:** High-value emotional or relational disclosures in subordinate clauses always take precedence while preserving conversational context for later turns.

---

## Entry 003 — Punctuation Stripping & Interrogative Pattern Anchoring
* **Bug Caught During Rule Expansion:** `#normalize()` strips all characters matching `[^a-z0-9\s']`, which removes trailing question marks (`?`). Any regex relying on `\?$` would silently fail to match.
* **Fix:** Standardized all question-catching rules (weight `60`) to anchor on leading interrogative tokens (`^(?:why|how|what|do you|can you|are you) (.+)`) instead of trailing punctuation, and kept their weight below domain rules (`68–95`) so substantive keywords always win over generic question deflections.

---

## Entry 004 — Cross-Era Synonym Normalization
* **Context:** Users frequently test personas using out-of-era slang (e.g., typing `"I'm tweaked about my hustle"` into the `1966 // Boomer` terminal).
* **Implementation:** Two-layer dictionary merge (`{ ...BASE_SYNONYMS, ...ruleset.synonyms }`) where each era maps both contemporary and cross-generational slang into its own canonical rule keywords (`tweaking` $\rightarrow$ `anxious` in Boomer; `hustle` $\rightarrow$ `grind` in Gen Z).
* **Note for Future Rules:** Ensure every canonical target word in `synonyms` corresponds to an active regex token in that era's `rules` array; otherwise normalization maps a word to a dead-end trigger.

---

## Entry 005 — Known Limitations & Next-Step Refactor Candidates
1. **Multi-Word Synonym Matching:** `#normalize()` currently splits on whitespace (`clean.split(/\s+/)`) and looks up single tokens in `this.synonyms`. Multi-word phrases like `"freaking out"` or `"burned out"` work as regex targets, but multi-word *keys* in `synonyms` (e.g., `"quiet quitting": "hustle"`) will not match unless `#normalize()` runs a pre-pass regex replacement for multi-word keys.
2. **Typewriter Race Condition on Rapid Submit:** In `app.js`, `typewriteText()` uses an un-tracked `setInterval`. If a user submits two messages within `< 250ms` or clicks **Reset** mid-stream, an old interval could briefly finish writing to a detached node (harmless, since `chatLog.innerHTML = ""` detaches it, though storing active interval IDs for explicit cleanup is cleaner).
3. **Entity False Positives:** `#extractEntities()` captures any mid-sentence capitalized word (`\b[A-Z][a-z]{2,}\b`), which can occasionally capture `"Monday"` or `"God"` alongside people/brands. Acceptable for V1, or filter against a small stoplist of days/months in V2.