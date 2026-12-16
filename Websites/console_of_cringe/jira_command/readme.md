# JIRA COMMAND — Sprint Defense Protocol

**Console of Cringe — Cabinet #05**

A zero-dependency HTML5, CSS, and Vanilla JS *Missile Command* arcade defense game where you operate three Sprint Defense Batteries (**`BACKLOG`**, **`STAGING`**, and **`HOTFIX`**) to intercept raining Friday 4:55 PM **`P0 BUG`** streaks, splitting **`SCOPE CREEP` MIRVs**, evasive **`PER MY LAST EMAIL` Smart Bombs**, and **`AGILE COACH` UFOs** before they wipe out your six corporate sanctuaries within a **50-second sprint defense clock**.

## Quick Start

1. Open `jira-command.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Click anywhere in the sky or press **`SPACE`** / **`ENTER`** to start Sprint 1.

## Controls

| Action | Mouse / Touch | Keyboard |
| :--- | :--- | :--- |
| **Aim Crosshair** | Move Mouse / Tap Sky | Follows Cursor |
| **Fire Nearest Battery** | Left-Click / Tap Sky | `Space` |
| **Fire `BACKLOG` (Left)** | `BACKLOG [1 / Q]` Deck Button | `1` or `Q` |
| **Fire `STAGING` (Fast Center)** | `STAGING [2 / W]` Deck Button | `2` or `W` |
| **Fire `HOTFIX` (Right)** | `HOTFIX [3 / E]` Deck Button | `3` or `E` |
| **Toggle CRT / Web Audio SFX** | `CRT: ON/OFF` & `SFX: ON/OFF` | — |

## Gameplay Mechanics

- **Three Sprint Defense Batteries (`12` Flak Rounds Each):** The center **`STAGING`** battery fires high-speed (`840 px/s`) interceptors, while the flank **`BACKLOG`** and **`HOTFIX`** batteries fire standard (`620 px/s`) flak. All batteries replenish between Sprints.
- **Chain-Reaction Flak (`LGTM!`, `WONTFIX`, `BLOCKED`):** Detonating counter-flak creates expanding blast radii that chain-detonate nearby tickets (`+125` pts each).
- **Escalating Ticket Threats:**
  - **`P0 BUG` (Red):** Direct streaks falling toward your sanctuaries (`PROD SERVER`, `WEEKEND`, `BALANCE`, `PTO REQ`, `SANITY`, `DEEP WORK`).
  - **`SCOPE CREEP` MIRVs (Purple):** Split mid-air into multiple follow-up warheads if not intercepted high in the atmosphere.
  - **`PER MY LAST EMAIL` Smart Bombs (Yellow, Sprint 2+):** Actively steer around existing flak blast clouds (`+250` pts).
  - **`AGILE COACH` & `CEO'S NEPHEW` UFOs:** Cruise across upper orbit dropping fresh epics (`+500` pts if caught in flak).

## Project Documentation

- `jira-command.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `jira-command-SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `jira-command-ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.