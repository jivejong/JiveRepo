# GUARDRAIL: 2027 — Runaway Swarm Containment

**Console of Cringe — Cabinet #02**

A zero-dependency HTML5, CSS, and Vanilla JS *Robotron: 2084* twin-stick arena shooter where you play as the **Human-in-the-Loop** defending a production server grid against 360° waves of runaway AI sub-agents while sprinting to rescue **The CEO**, **Legal Counsel**, and **The Prod DB** within a **50-second incident SLA**.

## Quick Start

1. Open `guardrail-2027.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Press **`SPACE`**, **`ENTER`**, or click anywhere on the CRT screen to deploy into Wave 1.

## Twin-Stick Controls

| Action | Keyboard | Mouse / Touch Deck |
| :--- | :--- | :--- |
| **Move (Left Stick, 8-Way)** | `W A S D` | Left Deck Pad (`W A S D`) |
| **Aim & Fire (Right Stick, 8-Way)** | `Arrow Keys` (or `Space` last aim) | Move/Hold Cursor on Canvas or Right Deck Pad (`▲ ◄ ▼ ►`) |
| **Toggle CRT Scanlines** | — | `CRT: ON/OFF` (Header) |
| **Toggle Web Audio SFX** | — | `SFX: ON/OFF` (Header) |

## Gameplay Mechanics

- **360° Perimeter Swarm (`AutoGPT Grunts`):** Fast red sub-agents flood in from all four edges of the open server grid (`100` pts each).
- **VIP Stakeholder Chain (`1X` to `5X`):** Sprint to rescue **THE CEO**, **LEGAL**, and **PROD DB** before **PR Mutators** (`250` pts) reach them—building an escalating `1,000` $\rightarrow$ `5,000` pt rescue chain.
- **Indestructible `PR DISASTER` Hulks:** If a PR Mutator reaches a VIP (or when wave hulks spawn), they become giant green **PR DISASTERS** that cannot be destroyed—only pushed back with sustained guardrail fire.
- **RLHF 3-Way Overclock:** Grab yellow **`RLHF 3-WAY!`** pickups on Wave 2+ for 7 seconds of rapid 3-beam spread fire.

## Project Documentation

- `guardrail-2027.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `guardrail-2027-SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `guardrail-2027-ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.