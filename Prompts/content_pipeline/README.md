# content_pipeline

Local-first, human-approved drafting pipeline for the 2027 drops.

```
drops/2027/<drop>.yaml ──▶ extract_brief.py ──▶ staging/<drop>/brief.json      (Stage 1: no LLM, fails closed)
                           fanout_agents.py ──▶ staging/<drop>/drafts/*        (Stage 2: generate → Python validate → repair → critic)
                           approve.py       ──▶ staging/<drop>/approved/*      (Stage 3: you edit, Python re-lints, stamps)
```

## Run

```bash
export JIVE_REPO_ROOT=~/JiveRepo        # no default on purpose
export GEMINI_API_KEY=...
python extract_brief.py drops/2027/04-w1-vintage-editor.yaml            # add --online on publish day
python fanout_agents.py staging/2027-04-w1-vintage-editor/brief.json    # --dry-run first to see input sizes
python approve.py staging/2027-04-w1-vintage-editor --init              # copies drafts → approved/ once
# edit approved/*.md by hand, then:
python approve.py staging/2027-04-w1-vintage-editor
python extract_brief.py drops/2027/04-w1-vintage-editor.yaml --check    # publish day: has the evidence drifted?
python -m unittest discover -s tests -v
```

Requirements: Python 3.11+. Stage 1 needs `pyyaml`. Stage 2 needs `google-genai` (which brings `pydantic` and `httpx`).

## The three rules everything else follows from

1. **The model never types a fact.** Agents write `{{bundle.code_gz}}`, `{{links.live_url}}`; Python substitutes. Digits, URLs and domains written by hand are violations.
2. **Python enforces every mechanical rule** (`checks.py`, limits in `channels.toml`). The LLM critic only judges overclaiming, thesis drift and tone, and its findings count only if the quoted text really appears in the draft.
3. **Three evidence tiers:** `verified` (measured), `attested` (you declared it), `editorial` (voice). Agents may assert the first as fact, relay the second as your claim, and must not treat the third as evidence.

## Folder ownership

| Folder | Written by | Safe to overwrite? |
|---|---|---|
| `staging/<drop>/brief.json`, `drafts/`, `report.json`, `run.jsonl` | scripts | yes |
| `staging/<drop>/approved/` | **you** | never touched by scripts after `--init` |
| `corpus/<channel>.jsonl` | `approve.py` | append-only; last two entries become voice examples |

## What fails the run (exit 2 from Stage 1)

Unknown or dead manifest keys, any `TODO`, hand-typed digits in the thesis, an external origin that is loaded but not in `expected_external_origins`, a missing README/entry file, a zero-match `count_glob`, a wrong `--repo-root`, an unknown placeholder. Warnings (truncated excerpts, dirty working tree, redacted secrets, referenced-but-not-loaded origins) print but do not block.

## Known limits

- Extractors are best-effort static analysis (regex/`ast`); each evidence block records its `method`. Claims no extractor can verify (agentic pattern, failure recovery, throughput) must be `attested`.
- Grapheme counting is approximate (no UAX #29 in the stdlib); the X weighting is conservative.
- Platform limits and subreddit rules in `channels.toml` need re-checking each quarter.
- The critic's real-API behavior is not covered by the offline tests; the planted-defect cases in `tests/` cover the Python layer.


## Hand-run chain (try this first)

`chain/` holds a prompt chain you run by hand, plus two scripts that keep it honest: `chain/lint.py` (mechanical checks on a pasted draft) and `chain/verify_proposal.py` (every proposed claim must quote the source). Start with `chain/RUNBOOK.md`. Automate only the steps `chain/editlog.md` shows you never touch.
