# Why Coding Style Is Now Load-Bearing

Everywhere you look right now, developers are complaining that they’ve been demoted to full-time code reviewers.

Let’s be honest: reviewing code isn’t new. What *is* new is that you can’t lean back, squint at a pull request for twelve seconds, and drop a polite **LGTM 👍** anymore.

When a human teammate opened a PR, you had social context and visible fingerprints. Junior mistakes usually looked messy. Senior changes came with a shared mental model of *why* they were written that way. Reading and auditing code has always been harder on the brain than writing it. It’s just that AI coding agents completely flipped the ratio and erased the trust baseline.

| Dimension | Reviewing Human Code | Reviewing AI-Generated Code |
| :--- | :--- | :--- |
| **Typical Diff Size** | Smaller, incremental changes scoped to what the dev had time to type. | Larger, sprawling diffs that often include extra helpers or drive-by refactors. |
| **Surface Quality** | Inconsistent. Varies by experience, mood, and deadline pressure. | Consistently polished, idiomatic, and well-commented, which makes skimming dangerous. |
| **Common Failure Modes** | Typos, forgotten edge cases, shortcuts, and "I'll fix this later" hacks. | Hallucinated APIs/options, silent fallbacks, swallowed errors, and reinvented repo utilities. |
| **Context Awareness** | Generally follows team conventions, tribal knowledge, and repo history. | Often borrows patterns from other frameworks or misses constraints three files away. |
| **Test Quality** | Tests may be missing or sparse, though they usually reflect real intent. | High volume of tests that sometimes mock out the bug or only verify the happy path. |
| **Social / Trust Signal** | You calibrate depth based on who wrote it and how well they know the area. | Zero baseline trust. Even clean-looking diffs need boundary and dependency checks. |
| **Review Goal** | Share context, mentor, catch mistakes, and align on tradeoffs. | Audit correctness, trim unnecessary complexity, and enforce repo boundaries. |

That table reveals something most teams miss: **giving a coding agent a style rarely makes it smarter at algorithms. It protects your attention during code review.**

When naming, layout, and structure stay consistent, your brain stops burning cycles on harmless differences. An unexpected dependency, an odd abstraction, or a stray helper file pops right off the screen instead of blending into a wall of generic, confident-looking code.

---

## Using Named Styles as Compressed Priors

In the same way you can ask a model to write like Shakespeare or Snoop Dogg to compress a whole set of rhythmic and vocabulary choices into two words, you can ask it to write like **Ken Thompson** or **Donald Knuth**.

Naming a programmer as a style acts as a compressed pointer to a strong prior in the training corpus: decades of public output across books, source trees, mailing-list posts, and talks that share a recognizable engineering philosophy.

### The Two-Axis Workflow: Style × Rigor Tier

In my own clean code workflow, I pair a **style** with a **rigor tier**:

* **The style sets the shape of the diff.** Styles like *minimalist surgeon*, *systems low-level*, or a specific programmer prior dictate *where complexity lives*: control flow, data layout, or state.
* **The rigor tier sets the review bar.** Labeling a task as a *throwaway spike*, *personal tool*, or *production app* tells both the agent and my reviewer brain whether to skim for "does this run?" or audit every boundary, dependency, and error path.

### Field Guide: Programmers With Strong Corpus Priors

The strongest style pointers are engineers whose public work is both prolific and unmistakably opinionated:

| Programmer | Corpus Prior It Activates | What the Diff Typically Looks Like | Review Watch-Out |
| :--- | :--- | :--- | :--- |
| **Ken Thompson** | Early Unix, Plan 9, C, Go | Terse, minimal, zero unnecessary abstraction, flat control flow | Dense indexing or short names that can hide edge cases on a quick skim |
| **Rob Pike** | Go proverbs, Plan 9, *The Practice of Programming* | Plain, explicit, "boring" code; small helpers only when earned; prefers copying a few lines over adding a dependency | Can feel overly verbose on repetitive error handling |
| **Linus Torvalds** | Linux kernel, git, mailing lists | Shallow nesting, early returns, explicit resource ownership, strong data structures over special cases | Blunt assumptions about invariants and caller responsibility |
| **John Carmack** | id Software engines, `.plan` files | Direct, pragmatic, performance-aware, favors long flat functions over premature indirection | Duplicated logic in hot paths that is easy to let drift out of sync |
| **Donald Knuth** | *TAOCP*, literate programming, TeX | Algorithmically rigorous, carefully justified invariants, heavy explanatory prose | Over-engineered math or prose for straightforward glue code |
| **Rich Hickey** | Clojure, *Simple Made Easy* | Immutable data first, minimal state, pure functions decoupled from side effects | Can introduce unfamiliar vocabulary or data-transformation layers in OOP repos |
| **Joe Armstrong** | Erlang, OTP | Isolated failure boundaries, explicit message passing, "let it crash" over defensive try/catch pyramids | Assumes supervision/restart semantics that may not exist in your runtime |
| **Anders Hejlsberg** | TypeScript, C#, Turbo Pascal | Expressive static types, crisp public API surfaces, leaning on the compiler to rule out invalid states | Occasional type gymnastics that slow down human readers |

---

## Building a Vocabulary for Software as Art

Coding is an art, and with AI, the *art* of it is becoming load-bearing in a way it never has before.

In physical art and architecture, even non-specialists share centuries of shorthand. Saying *minimalism*, *brutalism*, *baroque*, or *wabi-sabi* immediately communicates something concrete about restraint, ornament, proportion, and where the seams belong. In software, most teams only ever talk about style as linter formatting ("tabs vs. spaces") or binary verdicts ("clean" vs. "spaghetti").

When humans typed every line, fatigue acted as a natural brake on bloat. AI removes that friction completely. Without an explicit aesthetic target, unprompted coding agents tend to drift toward **accidental baroque**: over-abstracted, heavily commented, ceremonial code that looks "safe" in training data.

Borrowing from art and architecture gives us a shared vocabulary anyone on a team can understand:

| Movement | Physical Aesthetic | What It Looks Like in Code | Nearest Prior | Best Fit | Failure Mode (Overdone) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Minimalism** | Negative space, few elements, zero ornament | Short flat functions, minimal state, almost no helper files or abstractions | **Ken Thompson** | Core algorithms, small utilities, CLI tools | **Cryptic:** terseness that hides edge cases |
| **Brutalism** | Raw concrete, exposed beams, function over polish | No wrappers hiding I/O, explicit error handling, blunt procedural flow, zero "magic" | **Linus Torvalds**, **John Carmack** | Systems code, hot paths, debugging tools | **Hostile:** rigid, repetitive boilerplate |
| **Bauhaus** | Form follows function, standardized modular grid | Crisp interfaces, cohesive modules, predictable file layout, boring reusable primitives | **Rob Pike** | Long-lived production apps, team codebases | **Sterile:** awkward to express special cases |
| **Baroque** | Ornate detail, layered depth, dramatic complexity | Deep inheritance trees, factories wrapping factories, heavy DI, excessive config | *Default "Enterprise" AI* | Almost never intentionally | **Unreadable:** ceremonial scaffolding burying a 10-line rule |
| **Wabi-Sabi** | Imperfection, patina, honoring utility over flawlessness | Honest hacks kept small, pragmatic duplication, accepting a messy corner that rarely changes | **Rich Hickey** / indie builders | Personal tools, internal scripts, prototypes | **Neglect:** letting load-bearing invariants rot |
| **Swiss Style** | Strict grid, hierarchy, objective legibility | Strong static types, unambiguous naming, docs that read like a spec | **Anders Hejlsberg**, **Donald Knuth** | Public APIs, SDKs, shared libraries | **Over-engineered:** type gymnastics slowing readers down |
| **Shaker** | Quiet utility, visible joinery, built to last decades | Small surface area, zero unnecessary dependencies, clear seams for change | **Rob Pike**, **Joe Armstrong** | Infrastructure, critical services, solo apps | **Under-built:** resisting needed abstraction |

---

## One Function, Three Aesthetics (and the Hidden Context Tax)

You don’t need to write JavaScript to see the difference between Minimalism, Brutalism, and Baroque. Put the exact same job, an async **retry helper with exponential backoff**, side by side in all three styles, and the visual weight tells the whole story before you parse a single line.

### 1. Minimalism
*Fewest moving parts, flat control flow, zero ornament.*

```js
export async function retry(fn, attempts = 3, delayMs = 200) {
  let lastErr;
  for (let i = 0; i < attempts; i++) {
    try {
      return await fn();
    } catch (err) {
      lastErr = err;
      if (i < attempts - 1) {
        await new Promise((r) => setTimeout(r, delayMs * 2 ** i));
      }
    }
  }
  throw lastErr;
}
```

### 2. Brutalism
*Raw, explicit, no hidden control flow, every invariant stated plainly.*

```js
export async function retry(fn, maxAttempts, baseDelayMs, shouldRetry) {
  if (maxAttempts < 1) {
    throw new RangeError(`maxAttempts must be >= 1, got ${maxAttempts}`);
  }
  if (baseDelayMs < 0) {
    throw new RangeError(`baseDelayMs must be >= 0, got ${baseDelayMs}`);
  }

  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      return await fn();
    } catch (err) {
      const isLastAttempt = attempt === maxAttempts;
      if (isLastAttempt || !shouldRetry(err)) {
        throw err;
      }
      const delayMs = baseDelayMs * 2 ** (attempt - 1);
      await new Promise((resolve) => setTimeout(resolve, delayMs));
    }
  }

  throw new Error("unreachable: retry loop exited without returning or throwing");
}
```

### 3. Baroque
*Over-furnished, ceremonial, layered abstractions around a 10-line loop.*

```js
class ExponentialBackoffStrategy {
  constructor(baseDelayMs, multiplier) {
    this.baseDelayMs = baseDelayMs;
    this.multiplier = multiplier;
  }

  getDelayMs(attempt) {
    return this.baseDelayMs * Math.pow(this.multiplier, attempt);
  }
}

export class RetryExecutor {
  constructor(config = {}) {
    this.maxAttempts = config.maxAttempts ?? 3;
    this.shouldRetry = config.shouldRetry ?? (() => true);
    this.strategy = new ExponentialBackoffStrategy(
      config.baseDelayMs ?? 200,
      config.backoffMultiplier ?? 2
    );
  }

  async execute(operation) {
    let lastError;
    for (let attempt = 0; attempt < this.maxAttempts; attempt++) {
      try {
        return await operation();
      } catch (error) {
        lastError = error;
        if (!this.shouldRetry(error, attempt) || attempt >= this.maxAttempts - 1) {
          throw error;
        }
        await new Promise((res) => setTimeout(res, this.strategy.getDelayMs(attempt)));
      }
    }
    throw lastError;
  }
}
```

Now imagine putting that third style into *every* helper, service, and component across an entire app, which is happening at scale right now.

One baroque helper is mildly annoying. A codebase full of them compounds into a real tax on both humans and models:

1. **You pay a context tax on every single prompt.** Bloated code doesn't just tire out human reviewers; it burns through the model's context window. Every extra wrapper class, ceremonial constructor, and redundant comment consumes tokens that should have gone to actual business logic, API contracts, or related files. Instead of fitting a feature cleanly in context, the agent spends half its budget tracing indirection just to see what a function does.
2. **Signal gets drowned out by furniture.** As code gets wordier, the ratio of *real decisions* to *boilerplate* drops. When the important rule is buried inside layers of scaffolding, both humans and models miss subtle bugs: a zero-based index here, an `attempts: 0` returning `undefined` there, or a constraint three files away that never made it into the window.
3. **The repo teaches the agent to get worse.** Once a codebase accumulates accidental baroque, future sessions read those existing files as the house style. The agent sees ceremonial classes everywhere and faithfully generates *even more* ceremonial classes to match, filling up the context window faster with every PR.

Aesthetic taste in software isn't vanity anymore. It's **context hygiene**. Every unnecessary abstraction you let through code review doesn't just make today's diff harder to read; it makes tomorrow's prompt noisier, dumber, and more expensive to run.

---

## Choosing What You Spend Your Attention On

Every style trades one cognitive tax for another. Minimalism asks you to watch closely for hidden edge cases; Brutalism asks you to tolerate explicit boilerplate; Baroque asks you to wade through furniture just to find the light switch. The one case where style directly prevents bugs is when it doubles as an architectural guardrail (like reusing existing repo utilities or forbidding swallowed exceptions).

We are probably all going to spend more of our careers reviewing code than we used to. That part isn’t going back in the bottle.

So the real question isn’t whether you want to be a reviewer. It’s what kind of work you want to spend your attention on. Would you rather spend your day squinting through mundane, confusing, accidentally baroque scaffolding, hunting for the bug buried under five layers of furniture? Or would you rather set a real aesthetic bar, protect your context window, and review work that actually feels like good art: interesting, inspiring, legible, and built with intent?