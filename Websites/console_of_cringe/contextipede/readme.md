# Contextipede

A centipede made of context. It has read everything and summarized none of it.

## Description

Cabinet #07. A shooter inspired by *Centipede* (1981). You pilot the prompt bar at the bottom of an overflowing context window and blast chains of `SYS`, `RAG`, `TOOL`, `JSON`, and `CHAT` segments within a 55-second pruning clock.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to start wave 1.

## Usage

| Action | Keyboard | Mouse / touch |
| :--- | :--- | :--- |
| Move the prompt bar | Arrow keys or `W` `A` `S` `D` | Move the cursor, or use the D-pad |
| Fire the prune beam | `Space` or `Z` | Click or hold the screen, or `PRUNE BEAM` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Splitting:** shoot a middle segment to turn it into a 4-HP Summarized Token Mushroom. The rear of the chain becomes a new `SYS` head. Heads score 100 points and body segments 25.
- **Hallucination Spider** (300–900 points): bounces through your zone eating mushrooms. The closer it is when you hit it, the more it is worth.
- **Latency Flea** (200 points): drops straight down leaving mushrooms. It takes two hits and speeds up after the first.
- **Prompt Injection Scorpion** (1,000 points, wave 2 on): poisons mushrooms. A segment that touches one dives straight at you.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
