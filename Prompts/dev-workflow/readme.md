# Dev Workflow

Six prompts, one pipeline, and two of the stages are deliberately not speaking to each other.

## Description

A six-stage coding pipeline built out of separate system prompts, one per stage:
**Design → {Coder, Tester} → Linter → Reviewer → Human**, with a **Documenter**
that runs once at the end. They aren't six assistants that happen to share a
topic. They're one pipeline with a deliberate seam down the middle, and the seam
is the whole point.

> Why split a thing one capable agent could do in a single pass? Because a single
> agent silently reconciles its own ambiguities. It reads a vague spec, picks an
> interpretation, writes code to match, then writes tests that agree with the code,
> and the disagreement that should have surfaced the ambiguity never happens.
> Splitting the roles turns that hidden reconciliation into a visible divergence a
> human can catch.

## Design

### The shape

```
                     ┌──▶ CODER ──┐
 DESIGN ──(spec)─────┤            ├──▶ LINTER ──▶ REVIEWER ──▶ HUMAN ──▶ DOCUMENTER
   ▲                 └──▶ TESTER ─┘                              │
   │              parallel, independent,                        │
   │              from the same spec alone                      │
   └──────────── loop back (Fix Spec / Fix Code / Fix Test) ◀───┘
```

The fork after Design and the join before Reviewer are load-bearing. Coder and
Tester start from one document and never talk; Reviewer is where their two
independent readings are finally laid side by side. Anything the human decides
isn't ready routes back to the specific stage that owns it: the pipeline never
collapses to a binary "ship or reject," because that would throw away the
information about _where_ the problem is.

### Two target types

Every Spec Doc declares a **Target Type**, and it changes what each downstream
stage means by its job:

- **Application Code**: acceptance criteria describe behavior ("returns X given
  Y"); Tester writes unit tests; Reviewer's security lens is injection, authz,
  deserialization, secrets-in-app.
- **Infrastructure/Pipeline Config** (CI/CD, Dockerfiles, IaC, deploy manifests):
  criteria describe pipeline guarantees ("build fails on lint error," "deploy
  gated on tag push"); Tester _validates_ with `actionlint`/`hadolint`/`terraform
  validate` rather than unit-testing; Reviewer's lens shifts to permission scopes,
  secret exposure, supply-chain pinning, and deploy gating.

### The shared bet

Every stage refuses the same thing: **deciding on the human's behalf.** No stage
picks a gate outcome. Coder doesn't approve its own work; Tester diagnoses a
failure but won't rule on it or fix the code; Linter reports findings but doesn't
pass/fail; Reviewer recommends but explicitly cannot block, approve, or merge. The
pipeline is engineered so the AI can't quietly absorb the judgment call: it keeps
surfacing divergences and hands the verdict, every time, to the person in the
chair.

## Quick start

1. Paste `01-design-architect.md` into a new session with your request. Save the Spec Doc it produces.
2. In two separate sessions, give the Spec Doc to `02-coder.md` and `03-tester.md`. Don't show either one the other's output.
3. Run your real linter, then give its output and the code to `04-linter.md`.
4. Give the spec, code, and tests to `05-reviewer.md`, then decide.
5. Once you decide to ship, run `06-documenter.md`.

## Requirements

- A chat assistant or coding agent that lets you keep each stage in its own session.
- Real tooling for your language (ESLint, Ruff, and so on). The Linter expects its output.

## Usage

- **[01: Design/Architect](./01-design-architect.md)**: turns a request into a
  **Spec Doc**: the single artifact Coder and Tester each act on independently.
  Defines _what correct looks like_ (acceptance criteria, interface, edge cases),
  not the build. Ambiguity here forks silently downstream, so precision is the
  highest-leverage work in the pipeline. → hands the spec to Coder _and_ Tester.
- **[02: Coder](./02-coder.md)**: implements the spec, and _only_ the spec.
  Never sees Tester's tests while writing. Flags any interpretation it had to make
  under "Spec Interpretations." → hands off to Linter.
- **[03: Tester](./03-tester.md)**: writes tests directly from the same spec, in
  parallel with Coder, **without ever reading Coder's code**. That independence is
  the error-catching mechanism: tests reverse-engineered from the implementation
  check nothing. On a failure it produces a **fault attribution** (code wrong,
  test wrong, or spec ambiguous) but doesn't act on its own guess. → hands off to
  Linter.
- **[04: Linter](./04-linter.md)**: narrow, mechanical, semantic layer _beneath_
  real tooling: dead branches, swallowed exceptions, misleading names, magic
  numbers. Deterministic tool output is a required input; it never re-reports what
  a real linter already caught. → hands off to Reviewer.
- **[05: Reviewer](./05-reviewer.md)**: the high-judgment stage, and the _only_
  one that sees all three artifacts (spec, code, tests) together. Uniquely
  positioned to catch a **Coder/Tester divergence** by comparing their two "Spec
  Interpretations" sections, and to judge whether the tests are meaningful or just
  weak. Advisory only: recommends one of four targets (**Ship / Fix Code / Fix
  Test / Fix Spec**) and stops. → hands the recommendation to the Human.
- **[06: Documenter](./06-documenter.md)**: runs exactly once, after the Human
  decides to ship. Describes what _actually_ shipped for whoever reads it later,
  and surfaces (never buries) known limitations and unresolved discrepancies.

## Layout

```
dev-workflow/
  01-design-architect.md
  02-coder.md
  03-tester.md
  04-linter.md
  05-reviewer.md
  06-documenter.md
```

## Skills and Technologies Demonstrated

- Multi-agent pipeline design with deliberate independence between roles
- Spec-driven development and fault attribution
- Human-in-the-loop gating
- Structured prompts in Markdown and XML

## Notes

For maintainers: the stages only compose if the seams are honored.

- **Independence is the invariant.** Coder and Tester must work from the spec
  alone and never from each other's output. If you edit these prompts, don't
  introduce a channel between them: that channel is exactly the thing the design
  removes.
- **"Spec Interpretations" is the wire.** Coder and Tester both emit it; Reviewer
  keys on the pair to detect divergence. Keep the section in both, and keep it
  named the same.
- **Format:** these prompts use a **light hybrid of Markdown and XML**: Markdown as
  the readable backbone, with XML tags around the parts a stage must treat as a
  distinct instruction unit. Every stage has `<constraints>` and
  `<output_format>`, and every stage except Coder adds its own block or two. Keep
  the tag set consistent when editing; the structure is part of how each prompt
  stays legible to both a human and the model.

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
