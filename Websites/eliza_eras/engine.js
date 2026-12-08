import { BASE_SYNONYMS } from "./eras.js";

export class ElizaEngine {
  constructor(ruleset) {
    this.setRuleset(ruleset);
  }

  setRuleset(ruleset) {
    this.ruleset = ruleset;
    this.synonyms = { ...BASE_SYNONYMS, ...ruleset.synonyms };
    this.reflections = ruleset.reflections;
    this.rules = [...ruleset.rules].sort((a, b) => b.weight - a.weight);
    this.fallbacks = ruleset.fallbacks;
    this.reset();
  }

  reset() {
    this.memoryStack = [];
    this.usedResponses = new Set();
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
      this.#trackTopics(normalized);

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
        if (candidates[i].rule.memorize) {
          this.memoryStack.push(candidates[i]);
        }
      }
      if (primary.rule.memorize) {
        this.memoryStack.push(primary);
      }
      trace.memoryQueueSize = this.memoryStack.length;
    } else if (this.memoryStack.length > 0 && this.turnCount % 2 === 0) {
      const recalled = this.memoryStack.shift();
      reply = `Earlier you brought up ${recalled.reflectedSubject}. How does that tie into what you just said?`;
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

  #normalize(clause) {
    const clean = clause.toLowerCase().replace(/[^a-z0-9\s']/g, "");
    return clean
      .split(/\s+/)
      .map(word => this.synonyms[word] || word)
      .join(" ");
  }

  #matchBestRule(normalizedClause) {
    for (const rule of this.rules) {
      for (const pattern of rule.patterns) {
        const regex = new RegExp(pattern.regex, "i");
        const match = normalizedClause.match(regex);
        if (match) {
          const captured = match.slice(1).map(g => this.#reflect(g || ""));
          return {
            rule,
            pattern,
            captured,
            reflectedSubject: captured[0] || rule.keyword
          };
        }
      }
    }
    return null;
  }

  #reflect(fragment) {
    return fragment
      .split(/\s+/)
      .map(word => this.reflections[word.toLowerCase()] || word)
      .join(" ")
      .trim();
  }

  #assembleResponse(matchObj) {
    const templates = matchObj.pattern.responses;
    let available = templates.filter(t => !this.usedResponses.has(t));
    if (available.length === 0) available = templates;

    const template = available[Math.floor(Math.random() * available.length)];
    this.usedResponses.add(template);

    return template.replace(/\{(\d+)\}/g, (_, idx) => {
      return matchObj.captured[Number(idx) - 1] || "that";
    });
  }

  #trackTopics(normalized) {
    const topicMap = {
      family: /\b(family|mother|father|sibling|parent)\b/,
      work: /\b(career|corporate|hustle|boss|code|project)\b/,
      emotion: /\b(sad|anxious|bummed|burned out|cooked|tweaking|pressed|triggered)\b/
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
      matches.forEach(m => this.entities.add(m));
    }
  }

  #getMetaOrFallback() {
    const dominant = Object.entries(this.topicCounts).find(([, count]) => count >= 3);
    if (dominant) {
      const [topic] = dominant;
      this.topicCounts[topic] = 0;
      return {
        source: "theme_synthesis",
        text: `We've circled back to ${topic} three times now—that seems to be the real core of this.`
      };
    }

    const entityArr = [...this.entities];
    if (entityArr.length > 0 && Math.random() > 0.55) {
      const entity = entityArr[entityArr.length - 1];
      return {
        source: "entity_recall",
        text: `Where does ${entity} fit into all of this?`
      };
    }

    return {
      source: "fallback",
      text: this.fallbacks[Math.floor(Math.random() * this.fallbacks.length)]
    };
  }
}