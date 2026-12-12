# Hand-run chain: one drop, by hand

Goal: find out which steps earn their keep before automating any of them.
Run it on two drops of different kinds (one repo, one paper). Fill in `editlog.md` as you go.

Digits: the drafter may not type any. If prose needs a benign number ("1980s", "20-second"), list it under `allowed_literals` in facts.json or spell it out. Note in the edit log how often this bites.

Requires Python 3.11+ and pyyaml. Run from the `content_pipeline/` folder.

## 0. Facts (script, not a prompt)
- Repo drop: run Stage 1 (`extract_brief.py`), then copy the `facts` map, links and allowed literals from `brief.json` into a `facts.json` shaped like `chain/example/facts.json`.
- Paper drop: write `facts.json` by hand: `drop_id`, `links.doi_url`, and any numbers you want quoted. The paper's own results are not facts here; they stay in quotes.

## 1. Spotter (optional, repos and specs)
Paste `00_spotter.md` into your IDE agent with a TOPIC. Keep the hits you would actually quote.
Add each kept file to the `--source` list below.

## 2. Proposer
Paste `01_proposer.md` into a chat, then your sources and facts.
- Repo: README plus the files the spotter picked.
- Paper: abstract, introduction, conclusion, any limitations section. Give the full text as extra --source files in step 3; the quote check runs against all of it.

Save the answer as `proposal.yaml`.

## 3. Verify the proposal (script)
```
python chain/verify_proposal.py proposal.yaml --source README.md [--source ...] --facts facts.json
```
- [FAIL] means a quote is not in your sources or a number was typed by hand. Send the failure lines back to the proposer, or fix them yourself.
- [GAPS] means the artifact does not say it. Decide: write it into the artifact, or leave it out of the drop.
- [WARN] means a hedge was dropped. Fix the text.

## 4. Approve
Edit `proposal.yaml` by hand until you would put your name on every line. Log what you changed.
Save as `approved.yaml`. This is the only input the drafters get.

## 5. Draft
For each channel, paste `02_drafter.md` with CHANNEL set, `approved.yaml`, and the facts as `key = value` lines.
Save each result as `draft_<channel>.md`.

## 6. Lint (script)
```
python chain/lint.py x_thread draft_x.md --facts facts.json --source README.md --mirror-bluesky
python chain/lint.py linkedin draft_linkedin.md --facts facts.json --source README.md
python chain/lint.py hacker_news draft_hn.md --facts facts.json --source README.md
```
Feed the failure lines back to the drafter, or fix by hand. Reddit drafts get the generic text checks only; Substack runs the full check (use `--substack-mode`).

## 7. Critic
Paste `03_critic.md` with `approved.yaml`, the facts, and every draft that passed lint. Act on high-severity findings.

## 8. You
Edit the draft, re-run lint, then add `--render` to print the final copy with the placeholders filled in from facts.json. It prints only when the draft is clean. For Substack add `--substack-mode outline` (papers) or `full`.

## Pass criteria (set before you start)
- Your time per drop, excluding the writing you would do anyway: 15 minutes or less.
- No invented fact survives into the copy you post.
- You would post at least two channels' drafts after light edits.

## What to learn
Use `editlog.md`. For each step: did you keep it as is, edit it, or redo it? A step you redo every time is the wrong design. A step you never touch is a candidate for automation.
