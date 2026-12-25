# Context Crawler

Your context window is leaking, and the maze does not care.

## Description

Cabinet #03. A dungeon crawler in the style of *Gauntlet*. You play an AI orchestrator fighting through an enterprise stack maze: destroy the agent spawners, keep your draining 128K context window alive, and reach the `PROD` exit within 60 seconds.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Pick a class (`1` Prompt Wizard, `2` Staff Valkyrie, `3` DevOps Warrior), then press `Space` or `Enter`.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Move (8-way) | `W` `A` `S` `D` or arrow keys | Directional pad |
| Fire a guardrail bolt | `Space` or `Z` | `GUARDRAIL BOLT [SPACE]` |
| Smart purge | `Shift`, `X`, or `B` | `PURGE POTION [SHIFT / X]` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Context drain:** your window loses 2.1K tokens per second and more on contact with bots. `+28K RAG` snacks refill it. At 0K, the run ends.
- **Spawners:** destroy `AUTOGPT NEST`, `SLACK THREAD`, and `HALLUCINATOR` spawners for 500 points each. Left alone, they fill the maze with up to 28 bots.
- **Keys and potions:** `API KEY` pickups open firewall doors, and `PURGE` potions clear every bot on screen.
- **The budget:** do not shoot the red `BUDGET!` item. Collecting it is worth 600 points.
- **Two stages:** clear the Staging Cluster, then reach the `PROD` portal in the Production Core before time runs out.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
