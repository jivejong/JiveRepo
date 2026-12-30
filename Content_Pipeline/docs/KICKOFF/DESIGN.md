# DESIGN: publishing_orchestrator (SPEC version: 0.4)

## Shape

- One command-line program with six modules: catalog, curation, planning, tech packaging, music packaging, release.
- Modules share only the plan (DC-03) and bundle (DC-04) formats. Neither packaging module knows about the other.
- **Worker container:** runs every module. Source folders are mounted read-only. It holds the database and the AI key, and has no publishing credential.
- **Publisher container:** posts to Bluesky. It holds the Bluesky credential and sees only the ready and receipts folders.
- **Flow:** scan > curate > export snapshot > skill drafts plan > validate > ratify > package > approve > release.
- **Release:** the worker writes manual items to the outbox and due Bluesky items to the ready folder. The publisher posts those and writes receipts. The worker records the receipts in the ledger.
- Windows Task Scheduler starts the daily scan and the hourly release.

## Decisions

### D-001 One program, separate modules

Decision: Build one command-line program whose modules share only the plan and bundle formats.
Options: A one program (chosen) | B separate services: more to install and keep running, and no requirement needs it
Why: Every step is short, run by one user on one PC, and must be rerunnable on its own.
Basis: ACTUAL
Traces: R-007, R-028 | constraint: steps rerun on their own; appetite 1-2 weekends
Revisit when: a step needs to run on another machine, or Temporal is brought in
Status: active

### D-002 Two containers from one image

Decision: Run a worker without publishing credentials and a publisher that holds them.
Options: A second Windows account: no Docker, not chosen by the creator | B publisher container only: AI steps running directly on Windows could still reach the credential | C passphrase-locked file: blocks unattended release
Why: R-024 requires that scanning, curation and packaging are denied the credential. Read-only mounts also enforce that source files are never changed.
Limit: This separates the project's own steps. Someone using the creator's Windows account can still reach the credential through Docker.
Basis: ACTUAL
Traces: R-001, R-024, R-029 | constraint: runs on Windows
Revisit when: release must work while signed out
Status: active

### D-003 SQLite, opened by the worker only

Decision: Keep all records in one SQLite file on a Docker volume that only the worker mounts.
Options: A SQLite (chosen) | B PostgreSQL: a server to run, and its main reasons (Temporal, pgvector) are in later
Why: There is one writer and one user. A Docker volume avoids locking problems on Windows file shares.
Basis: ACTUAL
Traces: R-010, R-011, R-013, R-025
Revisit when: a second machine needs to write, or similarity search is brought in
Status: active

### D-004 Claude Haiku 5.5 behind one function

Decision: Use Claude Haiku 5.5 for curation and drafting, and keep all provider code in one place.
Options: A Haiku 5.5 (chosen) | B GPT-6 Luna: same listed price; a fair candidate to compare later
Why: About 1,000 full-size requests cost an estimated $0.80, inside the $1 monthly limit.
Basis: ACTUAL
Traces: R-002, R-006, R-015, R-027 | constraint: AI costs under $1 per month
Revisit when: monthly cost passes $1, or curation needs frequent correction
Status: active

### D-005 Fixed Bluesky record ID per plan item

Decision: Derive the Bluesky record ID from the plan item and create the post under it, so a second attempt is refused.
Options: A fixed ID (chosen) | B search recent posts first: slower, and can miss a post that is not visible yet
Why: A run can stop after posting and before the receipt is written.
Basis: ACTUAL
Traces: R-023
Revisit when: SP-001 shows that a repeated ID is not refused
Status: active, pending SP-001

### D-006 Ratify and approve need a typed confirmation

Decision: The creator types the plan or bundle ID in an interactive terminal; ratification also stores a hash of the plan's items.
Options: A typed confirmation plus hash (chosen) | B a plain command: a coding agent with shell access could run it as a routine step
Why: The hash catches hand-edited status and later edits. The prompt stops an agent from ratifying by accident, though not a determined one.
Basis: ACTUAL
Traces: R-008, R-018
Revisit when: the remote review UI is brought in
Status: active

### D-007 The model picks snippets; the program copies them

Decision: The model returns a file and line range, and the program copies those lines from the pinned commit.
Options: A copy by reference (chosen) | B the model writes the snippet and a check compares it: more failed items and wasted requests
Why: Snippets are exact by construction. The R-016 check still covers paths and numbers in the prose.
Basis: ACTUAL
Traces: R-006, R-016, R-017
Revisit when: posts need shortened or edited snippets
Status: active

## Spikes

### SP-001 Does Bluesky refuse a second post under the same record ID, for text and for video?

Blocks: R-023 / D-005
Timebox: one session
Exit: a second create call with the same ID returns an error and the account shows one post, for a text post and for a 45-85s clip
Result:

### SP-002 Do the audio settings work on real recordings?

Blocks: R-019
Timebox: one session
Exit: on one guitar take, one bass take and one spoken recording, the trim removes only the ends, loudness is -14 LUFS within 1 LU, and the creator accepts the low end by ear
Result:

## Assumptions

- The Bluesky credential is an app password that the creator enters once into the publisher's volume: no other step needs it.
- The scheduled scan does not start curation: no requirement asks for it, and it keeps AI spending deliberate.
- The snapshot, plans, outbox and bundles sit in a Git-ignored folder inside the project: the IDE and Claude Desktop can open them there.

## Open questions

- Which folders are watched, and which are shareable? (blocks: nothing; supplied at build time)

## Rejected (do not revisit without new evidence)

- Separate services: no requirement needs them.
- PostgreSQL in the first cut: its reasons moved to later.
- Passphrase-locked credential file: breaks R-029.
- A publisher-only container: does not meet R-024.
