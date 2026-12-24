# Talk To Your AI Like a Computer

Spend time on tech Twitter or LinkedIn and you'd think prompt engineering is a dark art of politeness and psychology. Tell the model to "take a deep breath." Promise it a $200 tip. Beg it to "act as a world-class expert."

It's a charmingly human habit, and mostly a distraction. When Wharton researchers [tested tips and threats](https://gail.wharton.upenn.edu/research-and-insights/techreport-threaten-or-tip/) on hard academic benchmarks, neither made a meaningful difference overall.

The bigger problem is the wall of conversational English. Where do your background facts end and your hard rules begin? When a long chat drifts, what tells the model to stop?

Stop treating your prompt like an email to an intern. Treat it like a software specification: XML tags, testable conditions, explicit state, and circuit breakers. None of these makes a model deterministic. They make your intent harder to misread and its failures easier to spot, which should mean fewer rounds of "no, that's not what I meant."

Here is what that looks like.

## 1. XML Is a Contract You Invent

A paragraph of mixed rules and context leaves the model to guess where one ends and the other begins. XML tags draw the line for it. [Anthropic's own guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) recommends them for exactly that mix.

You don't need to learn a tag dictionary, and no compiler will reject the ones you make up. Invent what fits your problem: `<anti_bloat_baseline>`, `<circuit_breakers>`, `<secret_diagnosis>`. Name them descriptively, close what you open, and refer to each by the same name everywhere.

Add IDs and versions, and your prompt starts to behave like a modular codebase:

```xml
<anti_bloat_baseline kernel="baseline@3">
  <rule id="B1" level="MUST NOT">Build anything the SPEC or the user's current request does not call for.</rule>
  <rule id="B4" level="MUST NOT">Add checks, try/catch blocks, or fallbacks for conditions the code's own invariants rule out.</rule>
  <rule id="B11" level="MUST">Write tests that assert acceptance criteria through observable behavior.</rule>
  <self_check>
    Before returning code, scan it against B1-B12 and fix every hit.
    End with one line: [BLOAT CHECK: clean] or [BLOAT CHECK: fixed B2 name, B7 name].
  </self_check>
</anti_bloat_baseline>
```

This excerpt does three jobs. `MUST` and `MUST NOT` replace "try to avoid." IDs let the model name the rule it caught itself breaking, so you can check its claim. And the whole block has a version, so you know which rules produced which output.

Rules also collide, so say who wins. A `<precedence>` block with an explicit order (`SPEC.md -> Tier rules -> Anti-bloat baseline -> Style profile`) needs one fallback: _"A conflict the order does not resolve: stop and ask."_

One caution. Severity words are not a substitute for reasons, and on recent models shouting can backfire by making a rule fire when it shouldn't. A short "because" lets the model handle the case your rule didn't foresee.

## 2. Conditions Over Adjectives

"Only use the lifeline if they haven't run out" invites improvisation. Compare:

**Conversational:** _"If the user asks for a hint and they still have lifelines left, give them one, otherwise tell them they're out."_

**Specified:**

```text
- IF `LIFELINE_ENABLED == TRUE` AND `LIFELINES_REMAINING > 0`:
  1. Decrement `LIFELINES_REMAINING` by 1. Set `VECTOR_ASSISTED = TRUE`.
  2. Do NOT increment `CURRENT_PROBE`.
- ELSE:
  Output `[LIFELINE UNAVAILABLE — Continue your defense]`
```

The second version does more than swap words for symbols. It names the variables, says what changes and what doesn't, and fixes the failure message. The sentence did none of that. Operators like `==`, `>=` and `!=` are useful because they force you to decide what you are actually testing.

## 3. Manage State Like Software

Long conversations degrade. In a [2025 study](https://arxiv.org/abs/2505.06120) by Laban and colleagues, leading models performed 39% worse on average when a task's requirements arrived over several turns instead of all at once. So don't leave state buried in the scrollback. Pick where it lives.

**A visible status header.** Define a `<state_schema>` and have the model print one line at the top of every turn:

```text
[MODE: <FULL|SOLO> | TIER: <TOAST|GENX|DESTROYER> | VECTOR: <1-3>/3 | PROBE: <1-MAX>/<MAX> | LIFELINES: <0-2>/2]
```

This keeps the current state in recent view, and it lets _you_ see the moment the model loses count.

**A scratchpad.** A Socratic coding tutor must work out the learner's bug without blurting it out. Give that reasoning a container:

```xml
<scratchpad>
  - current_phase:       # [INTAKE | PASS_1_SILENT | ... | COLLISION | CLOSE]
  - secret_diagnosis:    # Why the code failed. NEVER show this to the learner.
</scratchpad>
```

Know the limit: a tag is not a lock. Whatever the model writes in its reply is visible unless your application strips it out before display. In a plain chat window, your secret diagnosis is not secret.

**Files on disk.** For multi-session engineering work, write state to an `ENGINEERING_LOG.md` or `PLAN.md`, and tell the model to re-read the source files before acting instead of trusting its memory.

**Handoff packets.** When a session gets long or crosses a stage boundary, have the model emit a structured `<handoff_packet>`. Read it, correct it, and paste it into a fresh session.

## 4. Circuit Breakers

For prompts that must hold up across dozens of turns, write **circuit breakers**: high-priority rules the model is told to check, in order, before it answers. An architecture review simulator might include these:

- **`CB1_MANUAL_EXIT`:** User types `/debrief` or `/tapout` → drop character and jump to the post-mortem.
- **`CB3_CONVERGENCE`:** Candidate meets the difficulty tier's bar → the examiner concedes in 1–2 sentences and advances the vector.
- **`CB4_SCOPE_DRIFT`:** Examiner invents an out-of-scope requirement and the user cites a documented boundary → trigger convergence.
- **`CB6_HARD_TURN_CEILING`:** `TOTAL_TURNS >= 12` → halt unconditionally.

This separates the _control plane_ (state, breakers, precedence) from the _data plane_ (the persona, the task, the code under review).

But be clear about what you've built. These are instructions, and the same model that drifts is the one enforcing them. If a turn ceiling costs money or safety when it fails, count the turns in code and cut the session there. The prompt asks. Code enforces.

## From Prompting to Specifying

Capable models don't need flattery or threats. They need to know what you want, what you don't, which rule wins, and when to stop. XML, conditions, state and breakers are tools for writing that down. They also expose the places where you hadn't decided yet, and that may be their greatest value.

## Day-One Cheatsheet

| Instead of                                   | Write                                                       | Why it helps                            |
| :------------------------------------------- | :---------------------------------------------------------- | :-------------------------------------- |
| Paragraphs mixing background, data and rules | XML tags (`<context>`, `<rules>`, `<source_text>`)          | Separates material from instructions    |
| _"Try not to..."_                            | Severity, ID and reason (`<rule id="B1" level="MUST NOT">`) | Makes the rule checkable                |
| _"Keep it short"_                            | A testable limit (`word_count < 200`)                       | Gives you something to verify           |
| Hoping the model knows what matters most     | A `<precedence>` order                                      | Settles collisions in advance           |
| Relying on scrollback                        | A status header (`[STAGE: 2/4 \| LOCK: T1 \| TURNS: 3/12]`) | Makes drift visible                     |
| Hoping it won't spoil the answer             | A `<scratchpad>` your app hides                             | Keeps reasoning out of the reply        |
| Arguing with a drifting model                | `<circuit_breakers>`                                        | Sets exit triggers before you need them |
| Stretching one thread until it forgets       | `PLAN.md` or a `<handoff_packet>`                           | Moves state somewhere you control       |

**The one-line rule:** if your prompt leaves the AI to figure out a boundary, a priority or a state change, decide it yourself and write it down.
