# Release Content Workflow: Functional Spec v1.0

Status: baseline. Reviewed by two independent passes (functional analysis, systems-engineering pressure test).
Scope: what the workflow must do, who does it, and how we know it worked. Not how it is built.

## 1. Purpose and scope

Turn a finished artifact (app, paper, prompt spec) into a staggered multi-channel release in which every factual claim is traceable, with minimal author effort per week.

Out of scope for v1.0: atomic spin-off posts, the learn loop (`editlog.md` stands in until 3 to 4 drops have run), and automated posting. The author posts.

## 2. Actors

- **Author:** judgment, approval, posting.
- **Assistant (model):** proposes angles and drafts text. Never decides what is true.
- **Verifier:** deterministic checks.
- **Calendar:** what ships when.

## 3. Provenance tiers

Every claim in `approved.yaml` carries exactly one tier.

| Tier | Meaning | May contain numbers? |
|---|---|---|
| `measured` | A script measured it | Yes |
| `reported_by_source` | A quote with its section; the tier for paper results | Yes, inside the quote |
| `sourced_quote` | A verbatim quote from the artifact | Only inside the quote |
| `author_attested` | Added by the author at approval; stated in drafts as the author's own claim | **No.** Qualitative only: scope, intent, limits, non-goals, demo steps, pattern |

- A quantitative claim must be `measured` or `reported_by_source`. If a number matters, add it to F2 and measure it.
- No README write-back is required for `author_attested`. The sign-off record lives in `approved.yaml`.
- F4 re-runs the proposal checks (quote present, no hand-typed numbers) on the author's edits.

## 4. Release cycle

- A drop opens on a Monday (Day 1) and closes Friday. Posting for consecutive drops never overlaps.
- Preparation (F1 to F6) for drop N+1 may overlap drop N's release week. Approval for N+1 must be locked before its Day 1.
- **Default offsets:** Day 1 canonical launch (repo or Space live, Substack or Dev.to, Hacker News where it applies). Day 2 X and Bluesky with the demo. Day 4 LinkedIn. Day 5 Reddit. Day 3 is open.
- **Reddit is modeled per subreddit** (`reddit:r/webdev`, `reddit:r/javascript`, and so on), each with its own state, rules and day. A subreddit that limits project posts to a weekly showcase day gets that day, normally Saturday as Day 6. Saturday falls between drop N's Friday and drop N+1's Monday, so isolation holds.
- **Per-subreddit spacing:** a minimum number of days between drops posted to the same subreddit. This is configuration, and its value must be set before the first Reddit post.
- **Holiday Day 1:** if the Monday is a US federal holiday, Day 1 moves to Tuesday. The cycle runs Tuesday to Friday, and Day 2's content merges into Day 1.
- **Holiday inside a cycle:** a slot that lands on a holiday moves to the nearest earlier unoccupied working day in the cycle (usually Day 3). If none is free, two different channels may share a day. Two posts to the same channel on the same day are never allowed. If no earlier working day exists, the post is dropped and logged.
- **The holiday list is configuration.** For 2027 the US federal cases in a cycle are:
  - Monday: Jan 18, Feb 15, May 31, Jul 5 (observed), Sep 6, Oct 11.
  - Thursday: Nov 11, Nov 25.
  - Friday: Jun 18 (Juneteenth, observed), Dec 24 (Christmas, observed), Dec 31 (New Year's Day 2028, observed).
- 2027 has 52 Mondays and 48 planned drops. The 4 spare weeks absorb the quiet weeks around Thanksgiving and Christmas.

## 5. Flows

| # | Flow | Output | Stops the drop? |
|---|---|---|---|
| F1 | Plan | Drop record: slot, artifact, channels, day offsets | Yes if artifact path or slot is missing |
| F2 | Gather facts | Measured facts, each with its source | Yes if a required fact can't be measured, or a paper has no DOI |
| F3 | Propose | Proposal, every claim cited | No. "Not stated" is a normal result |
| F4 | Approve and lock | `approved.yaml` plus commit SHA | Author resolves gaps here |
| F5 | Draft | One draft per channel, using fact placeholders | No |
| F6 | Verify | Pass or violations, at draft time and again at post time | Blocks posting that channel |
| F7 | Release kit | Dated schedule applying offsets, overrides and holiday rules | No |
| F8 | Reopen | Channel-scoped revision for unposted channels only | Author-initiated |

**F6 at post time** runs in hard-block mode on every mechanical class: length, links, banned phrases, quoted code, foreign URLs and numbers. The author may register a benign literal (version, decade, date) at post time. It is appended to a literals list in the approval record and does not invalidate any claim. A literal that carries a unit, a percent or a comparison ("2x") is refused, because metrics must be measured facts.

**F8 Reopen** is append-only. It adds a `revisions:` block scoped to named channels. Posted channels keep their original SHA and claims.

## 6. Channel state

Per channel, not per drop: not started, drafted, approved, scheduled, posted. Approval can go stale on unposted channels. Posted is final.

## 7. Business rules

1. Every claim in `approved.yaml` has one provenance tier. Every draft claim traces to an approved claim.
2. The model proposes and drafts. It never decides what is true.
3. A hedge in the source stays a hedge in the copy. Code checks explicit hedges and review checks the rest. This is best-effort, not a guarantee.
4. Approval locks to the artifact's commit SHA. A later commit changes approval only if a measured fact's value or a quoted source span changes, and then only for unposted channels, which go stale with a warning.
5. Posted content is append-only. A material change after a channel is live gets a correction on that channel. Reopen applies to unposted channels only.
6. Author edits are never overwritten. A stale approval is marked stale, not deleted. After the first post, `approved.yaml` changes only by appending.
7. Platform limits and subreddit rules are configuration, reviewed quarterly and re-checked before a channel's first post of the year.
8. Hacker News and Reddit comment text is written by the author. Drafts for those are outlines and are marked so.
9. Reddit participation: posting requires ordinary non-promotional activity on the account (the 9:1 guideline). The author is responsible for this. The spec records it as a precondition.
10. Every stop gives a stated reason. Nothing is skipped silently.

## 8. Acceptance criteria

1. Pipeline overhead per drop is 15 minutes or less. Overhead is steps run, lint failures fixed and gaps resolved. Original prose is excluded and listed. It is logged in `editlog.md`.
2. 100% of drafts pass the mechanical checks at post time.
3. Quarterly audit: two drops per quarter, chosen by a date-seeded random draw. The author checks every claim in those drops' published posts against the frozen `approved.yaml` and SHA. Any miss gets a live correction on that channel and a new rule or lint check so the same miss cannot recur.
4. A rerun after approval loses no author edits.
5. No two posts go to the same channel (and, for Reddit, the same subreddit) on the same day.

## 9. Known gaps between this spec and what is built

- Approval is per drop, not per channel.
- Approval blocks on any brief change. The spec narrows it to measured values, quoted spans and the SHA lock.
- Not implemented: Reopen, append-only approval after the first post, post-time lint in hard-block mode with literal registration, the `author_attested` record and its F4 re-check, F7 scheduling (offsets, Saturday override, holiday rules), per-subreddit state and spacing.
- Subreddit showcase-day rules come from secondary sources and must be checked against the live sidebars.

## 10. Revision history

- v0.1: first functional draft.
- v0.2: four provenance tiers, 5-day cycle, per-channel state, commit-SHA lock, narrowed invalidation, deferred spin-offs and the learn loop.
- v0.3: Monday Day 1, holiday Day 1 shift, in-cycle holiday rule, showcase-day override for Reddit, Reddit participation precondition.
- v1.0: post-time lint hard-block with literal registration; `author_attested` limited to qualitative claims; append-only approval and channel-scoped Reopen; per-subreddit Reddit modeling and spacing; holiday slots move to the nearest unoccupied day; Friday and Thursday holidays added; audit protocol fixed.
