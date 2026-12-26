# content-pipeline

The model may write the sentences. It may not make up the numbers.

## Description

Local-first, human-approved drafting pipeline for the 2027 drops.

## Design

```
drops/2027/<drop>.yaml ──▶ extract_brief.py ──▶ staging/<drop>/brief.json      (Stage 1: no LLM, fails closed)
                           fanout_agents.py ──▶ staging/<drop>/drafts/*        (Stage 2: generate → Python validate → repair → critic)
                           approve.py       ──▶ staging/<drop>/approved/*      (Stage 3: you edit, Python re-lints, stamps)
```

Three rules everything else follows from:

1. **The model never types a fact.** Agents write `{{bundle.code_gz}}`, `{{links.live_url}}`; Python substitutes. Digits, URLs and domains written by hand are violations.
2. **Python enforces every mechanical rule** (`checks.py`, limits in `channels.toml`). The LLM critic only judges overclaiming, thesis drift and tone, and its findings count only if the quoted text really appears in the draft.
3. **Three evidence tiers:** `verified` (measured), `attested` (you declared it), `editorial` (voice). Agents may assert the first as fact, relay the second as your claim, and must not treat the third as evidence.

The [functional spec](./docs/functional_spec_v1.0.md) names four tiers (`measured`, `reported_by_source`, `sourced_quote`, `author_attested`). The scripts use the three above, and the two have not been reconciled.

## Quick start

Run these from this folder.

```bash
export JIVE_REPO_ROOT=~/JiveRepo        # no default on purpose
export GEMINI_API_KEY=...
python extract_brief.py drops/2027/04-w1-vintage-editor.yaml            # add --online on publish day
python fanout_agents.py staging/2027-04-w1-vintage-editor/brief.json    # --dry-run first to see input sizes
python approve.py staging/2027-04-w1-vintage-editor --init              # copies drafts → approved/ once
# edit approved/*.md by hand, then:
python approve.py staging/2027-04-w1-vintage-editor
python extract_brief.py drops/2027/04-w1-vintage-editor.yaml --check    # publish day: has the evidence drifted?
```

## Requirements

- Python 3.11+.
- Stage 1 needs `pyyaml`.
- Stage 2 needs `google-genai` (which brings `pydantic` and `httpx`) and a Gemini API key.

## Configuration

| Variable | Used for | Default |
|---|---|---|
| `JIVE_REPO_ROOT` | Root of the portfolio repository (or `--repo-root`) | none, required by Stage 1 |
| `GEMINI_API_KEY` or `GOOGLE_API_KEY` | Stage 2 model calls | none |
| `GEMINI_MODEL` | Stage 2 model (or `--model`) | `gemini-3.1-flash-lite` |
| `PIPELINE_CORPUS_DIR` | Where approved text is kept as voice examples | `corpus/` in this folder |

| Script | Flag | Effect |
|---|---|---|
| `extract_brief.py` | `--staging-dir` | Write somewhere other than `staging/<drop_id>` |
| `extract_brief.py` | `--online` | Also check that live, GitHub and DOI links resolve |
| `extract_brief.py` | `--check` | Re-extract and compare with the existing brief; write nothing |
| `fanout_agents.py` | `--model`, `--critic-model` | Choose the drafting and critic models |
| `fanout_agents.py` | `--only` | Run only the listed channels (comma-separated) |
| `fanout_agents.py` | `--max-repairs` | Repair attempts per draft (default 2) |
| `fanout_agents.py` | `--no-critic` | Skip the critic |
| `fanout_agents.py` | `--dry-run` | Show input sizes without calling the model |
| `approve.py` | `--init` | Copy drafts into `approved/`, keeping files already there |
| `approve.py` | `--force` | Stamp even with lint violations or a stale brief |

Channel limits and banned phrases live in `channels.toml`.

## Usage

### Hand-run chain (try this first)

`chain/` holds a prompt chain you run by hand, plus two scripts that keep it honest: `chain/lint.py` (mechanical checks on a pasted draft) and `chain/verify_proposal.py` (every proposed claim must quote the source or cite measured facts). Start with [`chain/RUNBOOK.md`](./chain/RUNBOOK.md). Automate only the steps `chain/editlog.md` shows you never touch.

### What fails the run (exit 2 from Stage 1)

- Unknown or dead manifest keys, or any `TODO`
- Hand-typed digits in the thesis
- An external origin that is loaded but not in `expected_external_origins`
- A missing README or entry file, or a `count_glob` that matches nothing
- A wrong `--repo-root`
- An unknown placeholder

Warnings (truncated excerpts, dirty working tree, redacted secrets, referenced-but-not-loaded origins) print but do not block.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Layout

| Path | Written by | Safe to overwrite? |
|---|---|---|
| `staging/<drop>/brief.json`, `drafts/`, `report.json`, `run.jsonl`, `status.json` | scripts | yes |
| `staging/<drop>/approved/` | **you** | never touched by scripts after `--init` |
| `staging/<drop>/results.yaml` | `approve.py` writes the blank template; you fill it in | no |
| `corpus/<channel>.jsonl` | `approve.py` | append-only; last two entries become voice examples |

## Skills and Technologies Demonstrated

- Python pipeline with deterministic validation around LLM calls
- Gemini API through `google-genai`, with structured output and a repair loop
- Static analysis with `ast` and regular expressions to gather evidence
- Offline tests with `unittest`

## Notes

- Extractors are best-effort static analysis (regex/`ast`); each evidence block records its `method`. Claims no extractor can verify (agentic pattern, failure recovery, throughput) must be `attested`.
- Grapheme counting is approximate (no UAX #29 in the stdlib); the X weighting is conservative.
- Platform limits and subreddit rules in `channels.toml` need re-checking each quarter.
- The critic's real-API behavior is not covered by the offline tests; the planted-defect cases in `tests/` cover the Python layer.

## Attribution

Released under the [MIT License](../../LICENSE), Copyright (c) 2026 Jong Lee.
