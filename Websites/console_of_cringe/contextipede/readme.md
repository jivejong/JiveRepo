# CONTEXTIPEDE — Overflowing LLM Context Window

**Console of Cringe — Cabinet #07**

A zero-dependency HTML5, CSS, and Vanilla JS *Centipede* (1981) arcade shooter where you pilot the **Prompt Bar** at the bottom of an overflowing LLM context window—blasting winding multi-segment **Contextipede** chains (`SYS`, `RAG`, `TOOL`, `JSON`, `CHAT`) into static **`Summarized Token Mushrooms`**, splitting chains into independent threads while dodging bouncing **`Hallucination Spiders`**, dropping **`Latency Fleas`**, and toxic **`Prompt Injection Scorpions`** within a **55-second pruning clock**.

## Quick Start

1. Open `contextipede.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Press **`SPACE`**, **`ENTER`**, or click anywhere on the CRT screen to start Wave 1.

## Controls

| Action | Keyboard | Mouse / Touch Deck |
| :--- | :--- | :--- |
| **Move Prompt Bar (Bottom Zone)** | `Arrow Keys` or `W A S D` | Move Cursor on Canvas or D-Pad (`▲ ◄ ▼ ►`) |
| **Fire Prune Beam** | `Space` or `Z` | Left-Click / Hold Canvas or `PRUNE BEAM` Button |
| **Toggle CRT Scanlines** | — | `CRT: ON/OFF` (Header) |
| **Toggle Web Audio SFX** | — | `SFX: ON/OFF` (Header) |

## Gameplay Mechanics

- **Chain Splitting & Summary Mushrooms:** Shooting any mid-body token segment converts that cell into a 4-HP **`Summarized Token Mushroom`** and splits the rear portion into a brand-new independent **`SYS`** head (`+100` pts per head, `+25` pts per body segment).
- **Classic 1981 *Centipede* Cast:**
  - **`Hallucination Spider` (`300`–`900` pts):** Bounces diagonally through the Prompt Bar zone eating mushrooms (worth `900` pts at point-blank range).
  - **`Latency Flea` (`200` pts):** Drops straight down leaving new mushrooms in its wake; takes 2 hits (speeding up after hit #1).
  - **`Prompt Injection Scorpion` (`1,000` pts, Wave 2+):** Cruises across upper rows turning mushrooms red (`poison`), causing any Contextipede segment that touches them to dive straight down toward your Prompt Bar.

## Project Documentation

- `contextipede.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `contextipede-SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `contextipede-ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.