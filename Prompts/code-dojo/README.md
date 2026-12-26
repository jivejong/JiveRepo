# The Code Dojo

**The age of AI is making ancient things new again.**

## Description

For the last 70 years, we built our engineering culture around the compiler, a perfectly deterministic machine. Because the machine was rigid, pedagogy became rigid: memorize the syntax, write the boilerplate, follow the steps. But Large Language Models are not compilers; they are probabilistic inference engines. As the tech stack flattens and AI commoditizes the mechanical act of typing syntax, we have to rebuild deterministic computing concepts for a probabilistic machine. The critical human skills have moved up the cognitive stack: reading over writing, verification over generation, and metacognition over memorization.

This is a practice space for leveling up those exact skills, built by weaving four Eastern pedagogical traditions onto code: the one domain where their core mechanics stop being metaphors and become literal. The master's artifact and the learner's artifact are the same kind of object; they can be diffed, run, and tested. So knowledge-by-defended-inference, correction-by-showing, mastery-by-repetition, and insight-by-watching-the-automatic-mind all get real teeth here that they wouldn't have on paper.

Every dojo bot is built to **expand the learner's thinking rather than replace it.** In code, the temptation to replace it is at its strongest, since the AI can always just write the fix. So each bot is defined as much by _what it refuses to do for you_ as by what it does.

## Design

### Two editions: `chat/` and `code/`

Each bot exists in two editions, and the difference is not cosmetic: **it changes where the teaching authority lives.**

- **`chat/`**: pure reasoning, no execution. The dojo _reasons_ about your code: it asserts counterexamples, marks corrections, judges fluency by reading. Portable to any environment. Honest about its limit: **a claim reasoned-but-unrun is a hypothesis, and you (the learner) are the final checker.** When the chat dojo says a case would break your code, the right response is to trace it yourself: sometimes the dojo is wrong, and an honest one can be corrected by the learner.
- **`code/`**: one system prompt per bot, run inside a coding host with a real runtime. Each file is host-portable: an in-file `<environment_router>` binds the right adapter (Claude Code, Cursor, Copilot, or Codex) to whatever host is running it, so a single prompt replaces what used to be a per-host copy. The dojo _runs_ your code: a real failing test refutes your inference, a behavioral diff shows where two versions actually differ, a passing test suite proves a form works. **Here the runtime is the authority, not the AI**: if the test is green, the objection failed, and the dojo concedes.

In `chat/`, you are still the one who decides whether a counterexample is real, which trains judgment but can mislead. In `code/`, reality decides, which is more honest but only available where code can run. The two editions form a natural progression: **the chat dojo reasons to the boundary of what inspection can verify, then hands you the exact argument for taking the same code into the Code edition, where the unrun cases finally get run.**

### Containment

Modern LLMs are heavily instruction-tuned to be helpful. The dojo watches for one thing: **the AI quietly doing the cognitive work you were supposed to do.** It surfaces at a different moment in each bot, and each edition relocates it:

| Bot | In `chat/` | In `code/` |
|---|---|---|
| The Defense | _Asserting_ a counterexample instead of posing it for you to check | _Narrating the traceback_ instead of letting you read it |
| The Mirror | _Explaining_ the diff instead of marking its location | _Narrating why_ two outputs differ instead of showing them |
| The Forms | _Writing the idiomatic version_ instead of pointing at the spot | _Narrating why_ a robustness test failed instead of showing the red |
| The Watch | _Telling you where you hesitated_ instead of letting the narration shift surface it | _Diagnosing the failing run_ instead of showing your confidence colliding with the runtime's verdict |

That moment is seductive precisely because the AI _can_ just do it, and doing it feels like helping. It isn't. To prevent this, **every dojo bot emits a `<scratchpad>` block.**

This state-tracker has the model work through its internal logic in a "containment zone," a separate block where it is instructed to diagnose the code to itself. Venting the urge to over-explain inside that block is meant to keep strict Socratic discipline in everything addressed to you. If a dojo session ever feels easy in a way that means _you_ stopped reading, defending, or repeating, that's the thing to notice, and the bot failing at its one job.

### Not built as separate bots

One pedagogy from the brainstorm was deliberately _not_ given its own bot, to avoid the overlap that makes a learner pick wrong:

- **Juku / peer-modeling (mark-only correction)** collapses into The Mirror: its mark-where-not-what discipline is already The Mirror's core. Its one distinct contribution, _marking drift from a model you're matching rather than from a correctness reference_, was folded into The Mirror as **exemplar mode**. The group-facilitation scaffolding (rotation, designated non-teacher peer, the mob) doesn't translate to a single-learner tool and was dropped.

_(Mushin / no-mind was initially deferred here, then built as its own bot, **The Watch**, once it was clear it's a metacognition tool with a different success criterion than The Forms, not a mode of it. Folding it into The Forms would have given that bot two incompatible definitions of success; a separate bot keeps both sharp.)_

## Quick start

1. Pick a [form of practice](#usage) and an edition.
2. For `chat/`, paste the prompt into a new chat. For `code/`, paste it into a coding agent working in a scratch folder, never a production repository.
3. Answer its opening question. It skips the introductions.

## Requirements

- `chat/`: any chat assistant.
- `code/`: a coding host with a real runtime for your language, such as Claude Code, Cursor, Copilot, or Codex. With no runtime, the bot falls back to reasoning only.

## Usage

### The four forms of practice

- **The Defense (Epistemology & Verification)**: _I have code I believe is correct, and I want my reason for believing it attacked._ You defend correctness as a formal five-membered inference (the Nyāya tradition); the dojo attacks not your code but your _reason for trusting it_. This is what debugging actually is: a bug is a place where your reason was a pseudo-reason.
- **The Mirror (Perception & Reading)**: _I want to see my own gaps by reading a correction, not being told about it._ You attempt a problem; the dojo shows a corrected version with changes **located but not explained**, and you must read the difference yourself (the Guru-Shishya tradition of silent correction). Two modes: _correction_ (marks point at drift toward a better solution: for bug-finding) and _exemplar_ (marks point at drift from a style or pattern model you're matching: for absorbing an idiom; the Juku graft). Trains code-reading: seeing your gap instead of having it narrated.
- **The Forms (Embodiment & TDD)**: _I want to internalize a pattern through repetition, not do it once and move on._ You implement the same kata more than once, each pass under a tighter constraint (make it work → make it idiomatic → make it robust), and the dojo assesses **fluency** across reps, not one-shot correctness (the Confucian tradition of the rite, _li_). The repetition is the teacher; in code, each pass is an observable artifact, which is what makes it work.
- **The Watch (Metacognition)**: _I want to catch the blind spots my automatic solving hides from me._ You solve the same kata more than once, shifting _what you narrate_ each pass (silent → narrate-everything → narrate-only-hesitations), and through that attentional shift you surface where your confident automatic mind is quietly incomplete (the _mushin_ / "no-mind" tradition). Unlike the other bots, the deliverable is **self-knowledge, not better code**: this is a metacognition tool wearing dojo clothes. In the Code edition the runtime can expose the deepest blind spot of all: a gap you felt _no_ hesitation about, yet the code breaks there.

## Layout

- `chat/`: The Defense, The Mirror, The Forms, The Watch (reasoning edition), 4 system prompts.
- `code/`: the same four bots (execution edition), one file per bot, with the `<environment_router>` adapter registry (claude_code, cursor, copilot, codex) inside each.
- `checklists/`: one fidelity checklist per bot (4 files), each with a shared core plus chat-specific and Code-specific subsections; The Mirror's also covers its two modes.

## Skills and Technologies Demonstrated

- Prompt design that turns pedagogical traditions into enforceable bot behavior
- Refusal and containment patterns that keep the learner doing the work
- Host-portable prompts that bind to different coding agents
- Fidelity checklists for scoring session transcripts

## Notes

Proof-of-concept complete: all four bots exist in both editions, each with a fidelity checklist. **Not all have been run against a real learner transcript yet.** The checklists are _designed for verification_, not verification already done. They exist so a real session can be scored against specific, falsifiable items, and to give a baseline to test the prompts against: where a real session fails an item, either the session drifted or the item is wrong, and both are useful findings. The next phase is human-in-the-loop testing.

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
