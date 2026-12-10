# Close-out: GI_Joe_Agentic_Poker

Date: 2026-12-09
SPEC version: 0.5
Tier: T1

## Baseline vs final

| Measure | Baseline (`8259e51`) | Final (`38f148b`) | Delta |
| --- | --- | --- | --- |
| Tests passed | 52 | 49 | -3 (Should-item R-012 tests dropped under T1) |
| Tests failed | 0 | 0 | 0 |
| Tests skipped | 0 | 0 | 0 |
| Suite runtime | 3.35s | 2.88s | -0.47s |
| Coverage | n/a | n/a | n/a |
| Source lines | 2119 (`app/` 1217, `static/` 861, `spikes/` 41) | 2074 (`app/` 1217, `static/` 857, `spikes/` 0) | -45 |
| Test lines | 696 | 634 | -62 |
| Test-to-implementation ratio | 33% (696 / 2119) | 31% (634 / 2074) | -2% |
| File count (excl. `docs/trim/`, `.env`, caches, close-out docs) | 21 | 19 | -2 (`spikes/sp001_gemini.py`, `gitignore`) |
| Dependency count | 7 | 7 | 0 |
| Deepest inheritance chain | 1 | 1 | 0 |
| Deepest call chain | 10 | 10 | 0 |

## Requirement coverage

| R-ID | Priority | Verification | Result |
| --- | --- | --- | --- |
| R-001 | Must | `test_r001_holdem_phases`, `test_r001_draw_phases` | pass |
| R-002 | Must | `test_r002_play_waits_for_seat1`, `test_r002_pause_and_step` | pass |
| R-003 | Must | `test_r003_chip_conservation[holdem, draw]`, `test_r003_match_ends_after_5_hands`, `test_r003_showdown_ranking_vectors` (5 cases), `test_r003_raise_cap` (4 cases), `test_r003_early_end_when_one_seat_holds_chips`, `test_r003_side_pots_go_to_best_eligible_hand`, `test_r003_heads_up_and_busted_seats`, `test_r003_min_raise_follows_last_increase` (2 cases) | pass |
| R-004 | Must | `test_r004_view_excludes_other_seats[holdem, draw]`, `test_r004_draw_log_hides_cards` | pass |
| R-005 | Must | `test_r005_engine_deducts_precomputed_amount`, `test_r005_invalid_twice_falls_back` (4 cases), `test_r005_four_discards_twice_stands_pat`, `test_r005_llm_action_maps_to_engine_amount` | pass |
| R-006 | Must | `test_r006_roster_is_five`, `test_r006_polly_tell_rate` | pass |
| R-007 | Must | `test_r007_reads_carry_forward_private`, `test_r007_llm_reads_keep_two_sentences_about_other_seats` | pass |
| R-008 | Must | `test_r008_stream_resumes_after_last_event_id`, `test_r008_play_stream_has_no_private_fields[holdem, draw]`, `test_r008_replay_only_completed_hands[spectate, play]` | pass |
| R-009 | Must | `test_r009_forge_returns_custom_profile` (criterion #2); browser unlock & reload persistence verified in headless Chrome (L-044, L-056; no JS test runner per SPEC non_goals) | pass |
| R-010 | Must | `test_r010_heuristic_full_match_legal[holdem, draw]`, `test_r010_no_key_zero_tokens[holdem, draw]`, `test_r010_cap_switches_to_fallback` | pass |
| R-011 | Must | `test_r011_summary_payload`, `test_r011_tied_winners_are_listed_jointly`, `test_r011_telemetry_accumulates` | pass |
| R-012 | Should | Not required at T1 depth (server-side limits & rate limiting verified at build in L-044, L-052) | n/a (T1) |
| R-013 | Should | Not required at T1 depth (1440x900 desktop layout verified in headless Chrome in L-048) | n/a (T1) |

## Trim results

| Finding | Result | Commit / Reason | Log |
| --- | --- | --- | --- |
| T-001 | applied | `5891a15` (deleted `spikes/sp001_gemini.py`, -41 lines) | L-057 |
| T-002 | applied | `dfadcde` (deleted stray `gitignore`, -1 line) | L-058 |
| T-003 | applied | `b253b3f` (removed unused `position: relative;` in `static/pit.css`, -1 line) | L-059 |
| TT-001 | applied | `adca50e` (dropped `test_r012_server_limits_submitted_profiles` & unused import, -26 lines) | L-060 |
| TT-002 | applied | `290735f` (dropped `test_r012_adversarial_persona_stays_legal` & dead helper branch, -23 lines) | L-061 |
| TT-003 | applied | `7800333` (dropped `test_r012_forge_rate_limit`, -13 lines) | L-062 |
| TC-001 | applied | `a3fe25a` (extracted `postJson` in `static/app.js`, -8 net lines) | L-063 |
| TC-002 | applied | `68ba22f` (replaced nested ternary in `replayLine`, +4 net lines) | L-064 |
| TC-003 | applied | `24300f7` (split double-await in `loadRoster`, +1 net line) | L-065 |
| TC-004 | applied | `831de47` (plain `for` loop for `GI_JOE_ROSTER` in `app/roster.py`, 0 net lines) | L-066 |

## Not touched, and why

None. All 10 findings from `docs/trim/TRIM-REPORT.md` were approved and applied; there were 0 UNKNOWN items and 0 untraced code units.

## Open items

- **Open PROPOSAL entries:** None (0 open; `L-023` rejected, all other proposals accepted and resolved).
- **Promotion candidates (to consider adding to `SPEC.md` in a future requirements pass):**
  1. Duplicate seat name disambiguation and `"Dealer"` reservation (`app/main.py:84-95`, L-026/L-032).
  2. Delete saved custom character in Forge (`static/app.js`, L-047/L-053).
  3. Extended server-side profile caps and built-in roster spoofing defense (`app/roster.py`, `app/models.py:30`, L-046/L-052).
  4. 30-second Gemini request timeout (`app/llm_client.py:10, 25`, L-037/L-040).
  5. Current-hand-only prompt history (`app/isolation.py:21`, L-036/L-051).
  6. Control and replay HTTP 409 edge behavior (`app/main.py:208-212, 224-225`, L-029).
- **Remaining doc drift (from `TRIM-REPORT.md` Section 4; item #1 `README.md` is now resolved):**
  - `SPEC.md` R-007 vs final-hand reflection skip (L-042); DC-04/DC-07 vs `ReflectionReply`/`ForgedPersona` wire schemas (L-043, L-045); DC-05 vs stripped `table_snapshot`/`public_history` (L-025, L-034); DC-07 `archetype_override` not exposed in Forge UI; `MockAgent` name vs chooser lambda (L-016); R-010 per-turn cap check allowing 151 on retry (L-035); `PLAN.md:14` capitalized pass phrase; `app/engine.py:77` docstring omitting `apply_draw`.
- **Unanswered questions:** None.

## Gate report

<gate_report stage="close_out" date="2026-12-09">
  <check n="1" result="pass">Suite is green at HEAD 38f148b: 49 passed, 0 failed, 0 skipped in 2.88s.</check>
  <check n="2" result="pass">All 11 Must R-IDs (R-001 to R-011) are verified at T1 depth; Should items R-012 and R-013 are n/a at T1.</check>
  <check n="3" result="pass">Final measures were taken at HEAD 38f148b using the same counting method as BASELINE.md.</check>
  <check n="4" result="pass">All 10 findings in TRIM-REPORT.md are marked applied with commit hashes and matching CHANGE entries L-057 to L-066.</check>
  <check n="5" result="pass">Zero unapplied code findings remain; section explicitly records none.</check>
  <check n="6" result="pass">No past log entry was edited or deleted; only L-057 to L-067 were appended.</check>
  <check n="7" result="pass">README.md created at project root matching the verified codebase at HEAD with no non_goals or later items.</check>
  <summary>Closed out GI_Joe_Agentic_Poker (SPEC 0.5, tier T1) at HEAD 38f148b. All 10 of 10 findings from TRIM-REPORT.md were applied across 10 commits (45 source lines, 1 stray root gitignore file, and 62 test lines removed; ratio reduced from 33% to 31%; 49 passed in 2.88s). Created README.md and docs/CLOSE-OUT.md and appended CLOSE entry L-067. Remaining open items are 6 user-approved promotion candidates and minor doc-drift notes.</summary>
</gate_report>
