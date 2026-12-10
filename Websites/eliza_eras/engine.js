import { BASE_SYNONYMS, CONTRACTIONS } from "./eras.js";

// Capitalized words that are almost never the person or thing a user is talking about.
const ENTITY_STOPLIST = new Set([
  "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
  "January", "February", "March", "April", "May", "June", "July", "August",
  "September", "October", "November", "December",
  "God", "Okay", "Yeah", "Hey", "Thanks", "Sorry", "Whatever", "Eliza"
]);

// When "you" is followed by one of these (or opens the fragment) it is a subject ("I");
// otherwise it is an object ("me"): "you never listen" -> "I never listen",
// "she hates you" -> "she hates me".
const SUBJECT_FOLLOWERS = new Set([
  "am", "are", "was", "were", "do", "did", "does", "have", "had", "has", "will", "would",
  "can", "could", "should", "might", "must", "know", "think", "feel", "want", "need",
  "like", "love", "hate", "said", "say", "never", "always", "just", "really", "keep",
  "kept", "get", "got", "make", "made", "go", "went", "seem", "look", "understand"
]);

// Era-neutral wording, used when a ruleset leaves out its own `memory` block.
const DEFAULT_MEMORY = {
  recall: ["Earlier you brought up {subject}. How does that tie into what you just said?"],
  synthesis: ["We've circled back to {topic} three times now—that seems to be the real core of this."],
  entity: ["Where does {entity} fit into all of this?"],
  topicLabels: {}
};

export class ElizaEngine {
  constructor(ruleset) {
    this.regexCache = new WeakMap();
    this.setRuleset(ruleset);
  }

  setRuleset(ruleset) {
    this.ruleset = ruleset;
    this.synonyms = { ...BASE_SYNONYMS, ...ruleset.synonyms };
    this.reflections = ruleset.reflections;
    this.rules = [...ruleset.rules].sort((a, b) => b.weight - a.weight);
    this.fallbacks = ruleset.fallbacks;
    this.memoryText = { ...DEFAULT_MEMORY, ...ruleset.memory };
    this.reset();
  }

  reset() {
    this.memoryStack = [];
    this.usedResponses = new Set();
    this.lastResponse = null;
    this.ruleHits = {};
    this.topicCounts = {};
    this.entities = new Set();
    this.turnCount = 0;
  }

  processInput(rawInput) {
    this.turnCount++;
    const trimmed = rawInput.trim();
    if (!trimmed) return null;

    this.#extractEntities(trimmed);
    const clauses = this.#splitClauses(trimmed);
    const candidates = [];

    for (const clause of clauses) {
      const normalized = this.#normalize(clause);
      this.#trackTopics(normalized.text);

      const match = this.#matchBestRule(normalized);
      if (match) candidates.push(match);
    }

    candidates.sort((a, b) => b.rule.weight - a.rule.weight);

    let reply = "";
    const trace = {
      turn: this.turnCount,
      clauses,
      matchedKeyword: null,
      weight: 0,
      captured: [],
      source: "fallback",
      topicCounts: { ...this.topicCounts },
      entities: [...this.entities],
      memoryQueueSize: this.memoryStack.length
    };

    if (candidates.length > 0) {
      const primary = candidates[0];
      reply = this.#assembleResponse(primary);
      trace.matchedKeyword = primary.rule.keyword;
      trace.weight = primary.rule.weight;
      trace.captured = primary.captured;
      trace.source = "pattern_match";

      for (let i = 1; i < candidates.length; i++) {
        if (candidates[i].rule.memorize) this.#remember(candidates[i]);
      }
      if (primary.rule.memorize) this.#remember(primary);
      trace.memoryQueueSize = this.memoryStack.length;
    } else if (this.memoryStack.length > 0 && this.turnCount % 2 === 0) {
      const recalled = this.memoryStack.shift();
      reply = this.#render(this.#pick(this.memoryText.recall), [], { subject: recalled.subject });
      trace.source = "memory_recall";
      trace.matchedKeyword = recalled.rule.keyword;
      trace.memoryQueueSize = this.memoryStack.length;
    } else {
      const meta = this.#getMetaOrFallback();
      reply = meta.text;
      trace.source = meta.source;
    }

    return { reply, trace };
  }

  #splitClauses(text) {
    return text
      .split(/[.!?;]+|\b(?:but|however|although|yet)\b/i)
      .map(c => c.trim())
      .filter(Boolean);
  }

  // Lowercases, expands contractions and maps synonyms to canonical trigger words.
  // Each synonym swap is recorded so captured text can be given back in the user's own words.
  #normalize(clause) {
    // Capitalized words after the first are probably names: give them back their capitals.
    const proper = new Map();
    clause
      .split(/\s+/)
      .slice(1)
      .forEach(w => {
        const bare = w.replace(/[^A-Za-z']/g, "");
        if (/^[A-Z][a-z]+$/.test(bare)) proper.set(bare.toLowerCase(), bare);
      });
    const clean = clause
      .toLowerCase()
      .replace(/[‘’]/g, "'")
      .replace(/[^a-z0-9\s']/g, "");
    const subs = [];
    const words = clean
      .split(/\s+/)
      .filter(Boolean)
      .map(word => {
        if (CONTRACTIONS[word]) return CONTRACTIONS[word];
        const canon = this.synonyms[word];
        if (canon && canon !== word) {
          subs.push({ canon, orig: word });
          return canon;
        }
        return word;
      });
    return { text: words.join(" "), subs, proper };
  }

  #regexFor(pattern) {
    let rx = this.regexCache.get(pattern);
    if (!rx) {
      rx = new RegExp(pattern.regex, "i");
      this.regexCache.set(pattern, rx);
    }
    return rx;
  }

  #matchBestRule({ text, subs, proper }) {
    for (const rule of this.rules) {
      for (const pattern of rule.patterns) {
        const match = text.match(this.#regexFor(pattern));
        if (match) {
          const captured = match
            .slice(1)
            .map(g => this.#reflect(this.#restore((g || "").trim(), subs)))
            .map(g => g.replace(/[a-z']+/g, w => proper.get(w) ?? w));
          const subject = pattern.subject
            ? this.#render(pattern.subject, captured)
            : rule.keyword;
          return { rule, pattern, captured, subject };
        }
      }
    }
    return null;
  }

  // Puts the user's original words back in place of canonical synonyms ("corporate" -> "boss").
  #restore(fragment, subs) {
    let out = fragment;
    for (const { canon, orig } of subs) {
      const escaped = canon.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      out = out.replace(new RegExp(`\\b${escaped}\\b`), orig);
    }
    return out;
  }

  // Swaps first and second person, keeping the verb in agreement:
  // "i am" <-> "you are", "i was" <-> "you were", "am i" <-> "are you".
  #reflect(fragment) {
    const words = fragment.split(/\s+/).filter(Boolean);
    const out = [];
    for (let i = 0; i < words.length; i++) {
      const w = words[i].toLowerCase();
      const next = words[i + 1]?.toLowerCase();

      if (w === "i" && (next === "am" || next === "was")) {
        out.push("you", next === "am" ? "are" : "were");
        i++;
      } else if (w === "you" && (next === "are" || next === "were")) {
        out.push("I", next === "are" ? "am" : "was");
        i++;
      } else if ((w === "am" || w === "was") && next === "i") {
        out.push(w === "am" ? "are" : "were", "you");
        i++;
      } else if ((w === "are" || w === "were") && next === "you") {
        out.push(w === "are" ? "am" : "was", "I");
        i++;
      } else if (w === "you") {
        out.push(i === 0 || SUBJECT_FOLLOWERS.has(next) ? "I" : "me");
      } else {
        out.push(this.reflections[w] ?? words[i]);
      }
    }
    return out.join(" ");
  }

  #assembleResponse(matchObj) {
    const { rule, pattern, captured } = matchObj;
    const hits = this.ruleHits[rule.keyword] || 0;
    this.ruleHits[rule.keyword] = hits + 1;

    // A rule the user keeps returning to gets its "again" lines first, once each.
    let template = null;
    if (hits > 0 && pattern.again) {
      const fresh = this.#usable(pattern.again, captured).filter(t => !this.usedResponses.has(t));
      if (fresh.length) template = this.#pick(fresh);
    }
    if (!template) {
      const usable = this.#usable(pattern.responses, captured);
      template = this.#pick(usable.length ? usable : pattern.responses);
    }
    return this.#render(template, captured, { subject: matchObj.subject });
  }

  // Templates whose {n} placeholders all have non-empty captures.
  #usable(templates, captured) {
    return templates.filter(t =>
      [...t.matchAll(/\{(\d+)\}/g)].every(m => captured[Number(m[1]) - 1])
    );
  }

  // Picks without repeating until the whole pool has been used, and never twice in a row.
  #pick(pool) {
    let available = pool.filter(t => !this.usedResponses.has(t));
    if (available.length === 0) {
      pool.forEach(t => this.usedResponses.delete(t));
      available = pool.length > 1 ? pool.filter(t => t !== this.lastResponse) : pool;
    }
    const choice = available[Math.floor(Math.random() * available.length)];
    this.usedResponses.add(choice);
    this.lastResponse = choice;
    return choice;
  }

  #render(template, captured = [], vars = {}) {
    return template
      .replace(/\{(\d+)\}/g, (_, n) => captured[Number(n) - 1] || "")
      .replace(/\{([a-z]+)\}/g, (_, key) => vars[key] ?? "")
      .replace(/\s{2,}/g, " ")
      .replace(/\s+([?.!,;:])(?=\s|$)/g, "$1")
      .trim();
  }

  #remember(match) {
    if (!this.memoryStack.some(m => m.subject === match.subject)) {
      this.memoryStack.push(match);
    }
  }

  #trackTopics(normalized) {
    const topicMap = {
      family: /\b(family|mother|father|sibling|parent|sister|brother)\b/,
      work: /\b(career|corporate|cubicle|hustle|grind|boss|ops|code|project)\b/,
      emotion: /\b(sad|anxious|bummed|burned out|cooked|tweaking|pressed|triggered|freaking out|spiraling|crashing out|lonely)\b/
    };
    for (const [topic, rx] of Object.entries(topicMap)) {
      if (rx.test(normalized)) {
        this.topicCounts[topic] = (this.topicCounts[topic] || 0) + 1;
      }
    }
  }

  #extractEntities(rawText) {
    const matches = rawText.match(/(?<!^|\.\s+)\b[A-Z][a-z]{2,}\b/g);
    if (matches) {
      matches.filter(m => !ENTITY_STOPLIST.has(m)).forEach(m => this.entities.add(m));
    }
  }

  #getMetaOrFallback() {
    const dominant = Object.entries(this.topicCounts).find(([, count]) => count >= 3);
    if (dominant) {
      const [topic] = dominant;
      this.topicCounts[topic] = 0;
      const label = this.memoryText.topicLabels?.[topic] || topic;
      return {
        source: "theme_synthesis",
        text: this.#render(this.#pick(this.memoryText.synthesis), [], { topic: label })
      };
    }

    const entityArr = [...this.entities];
    if (entityArr.length > 0 && Math.random() > 0.55) {
      const entity = entityArr[entityArr.length - 1];
      return {
        source: "entity_recall",
        text: this.#render(this.#pick(this.memoryText.entity), [], { entity })
      };
    }

    return {
      source: "fallback",
      text: this.#pick(this.fallbacks)
    };
  }
}
