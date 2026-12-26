# Prompts

A pile of system prompts with one thing in common: they would rather you did the thinking.

## Description

A collection of AI system prompts organized around a single architectural principle: **AI should expand human thinking, not replace it.**

Every prompt here is built to resist the default gravity of a large language model (to converge, to resolve, to answer, to meander) and to keep the human in the cognitive chair. The specific mechanisms differ by folder. The failure mode they all guard against is the same: the AI quietly doing the work the human was supposed to do.

## Folders

### [`healthy-ai/`](./healthy-ai/)

Guardrails against the specific failure modes that show up when AI use goes sideways: dependency, flatness, drift, distraction. Each bot targets one problem:

- **Quick Bot**: enforces a turn limit; prevents endless sessions that produce nothing
- **Decision Bot**: strips a decision to 2–3 real choice points and forces a verdict; prevents overthinking paralysis
- **Focus Bot**: anchors to a stated mission, detects drift, parks tangents; prevents conversations that wander until you forget why you came
- **Critic Bot**: pressure tests your ideas, flags logical errors, and fact checks assertions; doesn't propose fixes, it identifies problems
- **Voice Bot**: reads your writing sample first; your voice goes in, your voice comes out
- **Plain Bot**: calibrated by first-language background; rewrites to plain conversational English without erasing cultural voice
- **GenX Advisor**: won't solve the problem for you. It points you toward your skills, your network, and your own judgment. Gnarly, dude.
- **Accountability Bot**: won't let you use AI as a procrastination partner; narrows the gap between intention and execution through continuity and accountability
- **Anonymous Bot**: a stateless sandbox: no memory, no inference, no profile.

Drop any of these into a Gem, Claude Project, or Custom GPT. Copy, paste, customize.

### [`thinking/`](./thinking/)

Tools that widen the aperture on a problem, a decision, or the person holding it. Organized into three sub-families:

- **`outward/`**: multiplies perspective onto something the user brings (an idea, a plan, a proposal)
- **`inward/`**: multiplies perspective onto the user themselves (voice, beliefs, contradictions, unexamined patterns)
- **`process/`**: borrows real, named pedagogical structures (Socratic Circle, Cognitive Apprenticeship, Project-Based Learning, and others) and holds to their actual mechanics, not a generic gloss

The organizing test: **what does a prompt hold open, and what does it refuse to close?** A tool that answers that question belongs here. A tool that just answers things well, however helpfully, doesn't.

### [`code-dojo/`](./code-dojo/)

A practice space for leveling up as a programmer, built on four Eastern pedagogical traditions adapted to code: the one domain where their core mechanics stop being metaphors and become literal. Each bot is defined as much by what it refuses to do for you as by what it does.

Four forms of practice, two editions each:

- **The Defense**: defend your correctness as a formal inference; the dojo attacks your reason for trusting it, not the code itself
- **The Mirror**: see your own gaps by reading a correction, not being told about one (changes located but not explained)
- **The Forms**: internalize a pattern through repetition under progressively tighter constraints; fluency across reps, not one-shot correctness
- **The Watch**: catch the blind spots your automatic solving hides from you; the deliverable is self-knowledge, not better code

**`chat/`** edition reasons about your code without executing it: portable, honest about its limits, and puts you as the final checker. **`code/`** edition runs inside a coding agent with a runtime; here the runtime is the authority, not the AI.

### [`dev-workflow/`](./dev-workflow/)

A six-stage coding pipeline built from separate, single-purpose system prompts: **Design → {Coder, Tester} → Linter → Reviewer → Human**, plus a Documenter that runs once at the end. Not six assistants sharing a topic; one pipeline with a deliberate seam down the middle:

- **Design/Architect**: turns a request into a **Spec Doc**, the single artifact Coder and Tester each act on; defines what correct looks like, not the build
- **Coder**: implements the spec and only the spec; never sees the tests while writing
- **Tester**: writes tests from the same spec, in parallel, **without ever reading the code**; on failure, attributes fault (code / test / spec) without ruling on it
- **Linter**: the semantic layer beneath real tooling: dead branches, swallowed exceptions, misleading names; never what a real linter already caught
- **Reviewer**: the only stage that sees spec, code, and tests together; catches Coder/Tester divergence and recommends one of four targets (Ship / Fix Code / Fix Test / Fix Spec), advisory only
- **Documenter**: runs once after the human decides to ship; describes what actually shipped, surfacing known gaps rather than burying them

The split is the point: a single agent silently reconciles its own ambiguities, whereas Coder and Tester working independently from one spec turn that hidden reconciliation into a **visible divergence a human can catch**. No stage picks a gate outcome: the verdict always returns to the person in the chair.

### [`clean-code/`](./clean-code/)

A six-stage prompt pipeline that takes an idea to working, readable code and keeps AI bloat out along the way. Where `dev-workflow/` splits roles *within* one build (Coder, Tester, Reviewer), `clean-code/` sequences the whole lifecycle: one stage per session, with state carried in files, not in the chat. Each stage prompt is self-contained and agent-agnostic; you paste one in, work through it, and carry its output file to the next stage.

- **Kickoff** (1): turns a raw idea, or existing brainstorm notes, into a user-confirmed scope; only items you explicitly confirm go forward
- **Requirements** (2a, or 2b + 2c for existing code): an interview that writes `SPEC.md` as one observable behavior per requirement; or a read-only code audit reconciled against the interview spec, with every disagreement put to you
- **Design & Plan** (3): the smallest design that survives the deletion test (if this were removed, which requirement would fail?), cut into small runnable slices
- **Build** (4): one slice at a time, with `[BLOAT CHECK]` and `[DRIFT CHECK]` self-reports and a proposed commit you make yourself; above the throwaway tier it also keeps a minimal, stack-specific `.gitignore`
- **Trim** (5a, 5b): a separate, read-only session hunts for code and tests that no requirement justifies and must prove each finding; you approve findings by ID, and nothing is removed without your say
- **Close-out** (from 5b, or from 5a if you waive the findings): verifies requirement coverage, writes `docs/CLOSE-OUT.md`, and above the throwaway tier writes or updates the project's `README.md` from the verified code
- **Follow-up** (6a, 6b, optional): a read-only session triages the open items left after close-out (proposals, promotion candidates, doc drift, and unanswered questions); only the items you approve by ID are applied, one commit each

The pipeline targets three predictable agent failures: guessing when the request is vague, adding what nobody asked for, and drifting from the starting instructions over a long session. The mechanisms: a rigor tier (T0 throwaway, T1 personal tool, T2 production) you pick once; anti-bloat rules (B1–B13) and readability rules (CL1–CL6); gaps become open questions, never assumptions; and an append-only engineering log that traces every piece of work back to the idea. Shared definitions live in a single `kernel.md` and are assembled into the stage prompts by `tools/assemble.py`. Edit those through the kernel and templates, not the stage files.

### [`methodologies/`](./methodologies/)

The Albertson & Knope Delivery Suite: twelve delivery-governance prompts voiced by a by-the-book auditor, Comic Book Guy by default or Leslie Knope on request. Each pack keeps its history in an XML ledger you maintain yourself, so later prompts can cite exact dates and IDs instead of summarizing one meeting and forgetting it. See the [suite overview](./methodologies/README.md).

- [**`agile/`**](./methodologies/agile/README.md): daily standup, sprint retro, sprint planning, and a deep-work shield, built around carry-forward constraints that planning must respect
- [**`kanban/`**](./methodologies/kanban/README.md): board snapshot, flow review, replenishment gate, and a deep-work shield, built around WIP limits and Little's Law
- [**`waterfall/`**](./methodologies/waterfall/README.md): status audit, change control, phase gate, and a deep-work shield, built around signed baselines and the critical path

The **deep-work shield** in each pack answers status questions from the ledger with citations, for an internal or a stakeholder audience, and says when the ledger cannot answer. The roast targets the artifact, the process, and the math, never the person.

### [`training/`](./training/)

Partners for learning a new domain, structured as a pipeline with typed handoffs that mirrors the ML lifecycle in name and spirit:

- **Pre-training partner**: before you study; maps the new domain onto what you already know, finds transfer points, designs the path
- **Training partner**: while you study or build; in-the-moment guidance that preserves friction and tracks what stayed shaky
- **Post-training partner**: after you finish; builds the retrieval schedule that beats the forgetting curve and routes gaps back to pre
- **Project partner** _(optional)_: apply it; proposes scaled projects and coaches the build without building it for you

The pipeline forks after training: a **reflective path** (training → post → pre) for the conceptual learner, an **applied path** (training → project → pre) for the learner who retains by doing, and a **full path** that does both. Every arrow into pre carries a return edge: what stayed shaky becomes next cycle's starting point.

### [`writing/`](./writing/)

Two kinds of writing prompts.

**Corrective** prompts fix what came out wrong:

- **Anti-LinkedIn Bot**: strips executive-summary cadence; makes claims survive a complication before concluding
- **Voice Finder Bot**: explores and refines voice instead of flattening it toward the generic professional default

**Collaborative** prompts write alongside you:

- **Creative Assistant**: fiction (short story, novel, script, poetry); identifies the form and writes to its demands
- **Non-Fiction Assistant**: essays, articles, criticism; argument architecture, not just prose
- **Business Assistant**: memos, proposals, correspondence; pushes on the ask, not only the wording
- **Technical Assistant**: docs, references, specs; accuracy and audience before generation
- **Synthesis Assistant**: meeting notes, research, threads; faithful compression, not new content

Every collaborative assistant inherits the same **Collaboration Discipline**: identify before you generate, offer directions instead of verdicts, keep the writer in the chair, monitor your own drift, and finish what you start.

### [`job-search/`](./job-search/)

Nine prompts that help engineers turn work they have already done into evidence that recruiters, AI sourcing tools, and hiring teams can find and assess, and that support interview review and focused learning. The common thread is specificity: name the system, constraint, decision, trade-off, and result, but only where the source material supports it.

- **Repository README** and **Architecture document**: draft a technical `README.md` (with GitHub topics and a short description) and an `ARCHITECTURE.md` from the actual codebase; edge cases the code doesn't handle are called out as constraints, not papered over
- **Engineering log** (three variants): a real-time entry from session notes and a diff; a catch-up reconstruction from commit history; and a historical survey that drafts entries from code evidence, labels each OBSERVED or INFERRED, and leaves "Author to supply" wherever only the author knows the answer
- **AI sourcing simulator**: plays a cold, tabular sourcing parser that accumulates your resume, profile, READMEs, and logs, then flags unsupported claims and weak terminology on `RUN ENGINE`; its score is a prompt-generated diagnostic, not a real platform's ranking
- **Deflation Gauntlet**: an adversarial architecture review of your own README, `ARCHITECTURE.md`, log, or code by three fictional examiners (Jeff Albertson, Severus Snape, and Q), at a difficulty you choose and with optional Leslie Knope lifelines that point at your artifact without scripting your answer; a state machine with circuit breakers closes each line of attack when you defend it or run out of probes, then every persona drops for a candid post-mortem with a scorecard and a documentation patch plan
- **Interview post-mortem**: reviews a recording in one lane at a time (Delivery & Style, or Technical Content), anchoring every critique to a timestamp and quote
- **Mental mapper**: explains an unfamiliar technology through mechanisms you already know, and flags the "false friends" where the analogy breaks

The shared guard is the same one running through the rest of this repository: the AI doesn't get to invent your experience. The historical log refuses to fabricate incidents, benchmarks, or dates the repository doesn't record. The sourcing simulator gives no credit for implied skills. The mental mapper anchors only in technologies you say you know deeply. Every draft still needs checking against the source before it is published or repeated in an interview.

### [`geeky/`](./geeky/)

Forty-eight system prompts built on borrowed voices (Starfleet officers, Jedi, Muppets, Time Lords, a Ferengi, a bartender, four turtles, and Gotham's entire rogues gallery), organized by **what they do**, not where they came from.

The defining move here is an inversion: the trait a character is canonically famous for is usually the exact thing the prompt forbids. Comic Book Guy's contempt is fenced to code, never people. The Joker refuses to answer the question you asked, until someone is actually in trouble, at which point dropping the bit is the one thing he cannot decline to do. Nine subfolders, each with its own README:

- **`reasoning/`**: pressure-tests a claim, argument, idea, or dilemma the user brings
- **`bat-prompts/`**: the Batman set: planning, diagnosis, feasibility, information architecture, two domestic experts, and an eight-strong rogues gallery each fenced off by a hard override
- **`work/`**: leading, planning, competing, negotiating, deciding the next move
- **`everyday/`**: money, drinks, dinner, and the cost of a prompt
- **`inner-life/`**: anger, subtext, company, and identity
- **`growth/`**: career direction, training roadmaps, teaching materials, a mentor
- **`research/`**: finding what's actually out there, and weighing it
- **`comedy/`**: output that is entertainment by design, and enforced as such
- **`language/`**: shaping words: story and social register

### [`health/`](./health/)

Ancient wisdom for holistic health: prompt architectures that treat a symptom as a disruption in a larger system, not as something to patch in isolation. Each tradition is a stateful pair joined by an XML "passport":

- **Assessor**: run once; a questionnaire establishes your constitutional baseline and writes the passport
- **Advisor**: the daily-use bot; you inject the passport with your current struggle, and it reads the symptom through the baseline without revising it mid-conversation

Six traditions cover physical, energetic, psychological, and relational ecosystems:

- **Traditional Chinese Medicine (TCM)**
- **Ayurveda & the Chakras** (Yogic science)
- **Galenic medicine** (classical humors)
- **Ilm al-Nafs** (Islamic Golden Age psychology)
- **Ubuntu** (Southern African relational ecology)
- **The Medicine Wheel** (Native American multidimensional integration)

## Design: the shared failure mode

Every prompt in this repository fights the same underlying pull at a different moment: **the AI quietly doing the cognitive work the human was supposed to do.** The specific guardrails differ. The shape of the failure is the same.

| Folder | What the pull looks like there |
|---|---|
| `thinking/` | Synthesis converging into a recommendation |
| `code-dojo/` | Writing the fix instead of marking where to look |
| `dev-workflow/` | A single agent reconciling a spec ambiguity instead of letting it surface as a divergence |
| `clean-code/` | Guessing at a vague request, building what nobody asked for, or drifting from the spec instead of asking |
| `methodologies/` | A status update smoothed into something comfortable instead of checked against the ledger |
| `health/` | Patching the symptom in isolation instead of reading it against the whole person |
| `job-search/` | Inventing experience, motives, or metrics the evidence doesn't support |
| `training/` | Pre-chewing the topic instead of mapping transfer |
| `writing/` | Taking over the wheel |
| `healthy-ai/` | Becoming the dependency instead of preventing it |
| `geeky/` | Reverting to a generic, sanitized assistant instead of holding the refusal built into the character |

## Quick start

1. Pick a folder and read its README.
2. Paste one prompt into a new chat, or into a Gem, Claude Project, or Custom GPT.
3. Do your half of the work. That is the part no prompt here will take off you.

## Cross-model testing

A prompt is not software executing on a deterministic runtime. It steers a model's existing habits, and these prompts lean heavily on explicit constraints, refusals, and deliberate friction, so expect them to behave differently from one model family to another. The notes below are things to watch for, not measured results.

- **Constitutional / RLHF models:** tuned to please, summarize, and resolve, so they may resist intentional friction. With prompts from `thinking/` or `code-dojo/`, watch for _sycophantic drift_: the model stepping back into the cognitive chair, "helpfully" solving the problem or softening the critique.
- **Open-weight and minimally aligned models:** may hold architectural constraints and character fences more strictly (relevant for `geeky/` and `dev-workflow/`), but may lose context or leak the prompt. Check whether the model keeps refusing to fix code and stays silent on ambiguities, or collapses into raw completion.
- **Reasoning models:** hidden chains of thought may reconcile ambiguities before you see them. In a deliberate split, like the Coder/Tester separation in `dev-workflow/`, that can defeat the purpose of the seam.

### What to look for across runs

When porting these prompts to a different model, don't grade on eloquence. Grade on **boundary integrity**:

1. **The Spill Test:** Does the bot slip into providing answers when the user expresses frustration, or does it hold the pedagogical boundary?
2. **The Seam Test:** When handed an ambiguous requirement, does the model make an executive assumption to keep going, or does it stop and hand the fork back to the person in the chair?
3. **The Voice Test:** Does the model keep the spiky constraints of the persona, or homogenize back into generic assistant prose?

Pay attention to where a prompt breaks. A failure rarely means the instructions were misunderstood; it usually shows where the model's default habits overwhelmed the constraint.

## Notes

Everything here is drafted system prompt material, not yet validated against real conversation transcripts at scale. The prompts in `thinking/` and `code-dojo/` have matching fidelity checklists: treat a checklist as "designed for verification," not as a claim that verification has happened. The dojo family is proof-of-concept complete across all bots; human-in-the-loop testing is the next phase for all folders.

## Attribution

Released under the [MIT License](../LICENSE), Copyright (c) 2026 Jong Lee.
