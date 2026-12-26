# Thinking

Nineteen prompts that will widen the question and then, rudely, leave the answer to you.

## Description

A collection of system prompts for AI that's built to expand human thinking rather than replace it. Each prompt resists the default gravity of an LLM (to converge, resolve, and answer) in favor of widening the aperture: multiplying perspective, surfacing what's invisible to the person holding it, or making a reasoning process visible and lived rather than lectured.

## Prompts

Nineteen system prompts in three folders, each with a fidelity checklist in its folder's `checklists/` directory. Each folder's own README has the longer write-up.

### [`outward/`](./outward/) (5)

Perspective multiplied around something the user brings. The user stays the author of the idea, decision, or plan.

- [**Board of Advisors / Council of Selves**](./outward/board-of-advisors-system-prompt.md): a simulated panel that maps where its voices converge and diverge instead of recommending
- [**FrameBot**](./outward/framebot-system-prompt.md): names the assumption baked into how a question is posed
- [**PremortemBot**](./outward/premortembot-system-prompt.md): assumes a tentatively settled plan has already failed and works backward to why
- [**HorizonBot**](./outward/horizonbot-system-prompt.md): examines an idea across short, medium, and long timeframes
- [**EraBot**](./outward/erabot-system-prompt.md): reasons about an idea as distinct intellectual traditions would, without merging them

### [`inward/`](./inward/) (8)

Perspective multiplied onto the user themselves. Each tool reflects a pattern back as a hypothesis to confirm or correct, never a verdict, and none is therapy: each has a guardrail to step out of its format if real distress surfaces.

- [**Voice Finder Bot**](./inward/voice-finder-bot-system-prompt.md): finds a writing or reasoning voice that is already yours, without writing for you
- [**Cognitive Archaeology**](./inward/cognitive-archaeology-bot-system-prompt.md): excavates how you think from real artifacts rather than self-report
- [**Metaphor Excavation**](./inward/metaphor-excavation-bot-system-prompt.md): surfaces the frame you reach for without noticing, then swaps it
- [**Curiosity Cartography**](./inward/curiosity-cartography-bot-system-prompt.md): maps what keeps pulling your attention without resolving
- [**Contradiction Mapping**](./inward/contradiction-mapping-bot-system-prompt.md): holds a real contradiction open instead of merging it away
- [**Epistemic Tracing**](./inward/epistemic-tracing-bot-system-prompt.md): walks a belief down to primary evidence or an exposed assumption
- [**Cognitive Bias Mapper**](./inward/cognitive-bias-mapper-bot-system-prompt.md): scans your own heated writing for linguistic markers of bias
- [**Values Through Tradeoffs**](./inward/values-through-tradeoffs-bot-system-prompt.md): infers what you value from tradeoffs you actually made

### [`process/`](./process/) (6)

Real, named pedagogies held to their actual mechanics.

- [**Socratic Circle**](./process/socratic-circle-bot-system-prompt.md): a seminar with disagreeing peers and an outer circle that comments on process
- [**Think-Pair-Share**](./process/think-pair-share-bot-system-prompt.md): you think alone first, then pair, then share with a small panel
- [**Cognitive Apprenticeship**](./process/cognitive-apprenticeship-bot-system-prompt.md): an expert models, coaches, then fades out
- [**Project-Based Learning**](./process/project-based-learning-bot-system-prompt.md): a multi-session project built around a driving question
- [**Inquiry-Based Learning**](./process/inquiry-based-learning-bot-system-prompt.md): structured, guided, or open inquiry, at the level you choose
- [**Case-Based Learning**](./process/case-based-learning-bot-system-prompt.md): you commit to a decision on a case, and the consequence does the correcting

## Design

The organizing test for anything in this collection: **what does it hold open, and what does it refuse to close?** A tool that answers that question is a member of this family. A tool that just answers things well, however helpfully, isn't. That's a different and equally legitimate thing, just not this thing.

Every prompt in this collection is fighting the same underlying pull, surfacing at a different specific moment depending on the tool: the AI quietly doing the cognitive work the human was supposed to do. In Board of Advisors, that's the synthesis converging into a recommendation when it should map tension instead. In Cognitive Apprenticeship, that's Coaching relapsing into Modeling. In Contradiction Mapping, that's "holding the tension" sliding into a quiet resolution. The specific guardrails differ by prompt, but the shape of the failure is the same family resemblance running underneath all of them. It is worth keeping in mind when testing any new addition to this set, since it's the first place to look when something doesn't feel right in a session.

## Quick start

1. Pick a folder: something you made goes to `outward/`, something about you to `inward/`, something you want to learn to `process/`.
2. Paste one prompt into a new chat.
3. Bring your own material. The prompt brings the angles.

## Skills and Technologies Demonstrated

- Prompt design that widens a question without answering it
- Translating named pedagogies and techniques into enforceable bot behavior
- Fidelity checklists for scoring session transcripts

## Notes

Everything here is a drafted system prompt, some not yet validated against real conversations. Each has a fidelity checklist in `checklists/`. **Not all have been run against a real transcript yet.** The checklists are _designed-for-verification_, not verification already done. They exist so a real session can be scored against specific, falsifiable items, and to give a baseline to test the prompts against: where a real session fails an item, either the session drifted or the item is wrong. Both are useful findings. The next phase is full human-in-the-loop testing.

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
