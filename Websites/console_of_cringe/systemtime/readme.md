# SYSTEMTIME: STACK BUILDER — Architecture Layer Dropper

**Console of Cringe — Cabinet #08**

A zero-dependency HTML5, CSS, and Vanilla JS *BurgerTime* (1982) platform-ladder arcade game where you play as **Chef Architect** climbing a multi-tier system architecture diagram to walk over and drop giant stack layers (**`FRONTEND`**, **`GATEWAY`**, **`VECTOR DB`**, and **`POSTGRES`**) onto three **Prod Cluster Trays** while dodging or crushing **`Tech Debt Hotdogs`**, **`Scope Creep Pickles`**, and **`0-Day CVE Eggs`** within a **60-second deploy clock**.

## Quick Start

1. Open `systemtime-stack-builder.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Press **`SPACE`**, **`ENTER`**, or click anywhere on the CRT screen to start building.

## Controls

| Action | Keyboard | Arcade Deck / Touch |
| :--- | :--- | :--- |
| **Walk Horizontal Platforms** | `ArrowLeft` / `ArrowRight` or `A` / `D` | D-Pad `◄` / `►` |
| **Climb Architecture Ladders** | `ArrowUp` / `ArrowDown` or `W` / `S` | D-Pad `▲` / `▼` |
| **Throw Hotfix Pepper Stun** | `Space`, `Z`, or `X` | `HOTFIX PEPPER [SPACE]` |
| **Toggle CRT / Web Audio SFX** | — | `CRT: ON/OFF` & `SFX: ON/OFF` |

## Gameplay Mechanics

- **4-Section Layer Stepping:** Walk across all 4 segments of any architecture slab (`FRONTEND`, `GATEWAY`, `VECTOR DB`, `POSTGRES`) to release it downward onto the next floor or stack tray.
- **Chain Cascades & Enemy Crushes:** Dropping an upper layer onto a lower layer triggers a chain cascade; dropping a layer with enemies standing on it (or squashing enemies underneath) awards `+250` to `+1,500` bonus points and temporarily sends those enemies back to the top spawn.
- **Hotfix Pepper & `99.99% SLA` Coffee:** Press **`SPACE`** to deploy one of your 3 **`Hotfix Pepper`** stun clouds (`3.5s` freeze), and grab center-tier **`99.99% SLA`** coffee cups for `+1` extra Pepper and `+500` points.

## Project Documentation

- `systemtime-stack-builder.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `systemtime-stack-builder-SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `systemtime-stack-builder-ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.