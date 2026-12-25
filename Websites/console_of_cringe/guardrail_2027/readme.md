# Guardrail: 2027

You are the human in the loop. The loop has opinions.

## Description

Cabinet #02. A twin-stick arena shooter inspired by *Robotron: 2084*. Defend a production server grid from waves of runaway AI sub-agents and rescue The CEO, Legal Counsel, and The Prod DB within a 50-second incident SLA.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to deploy into wave 1.

## Usage

| Action | Keyboard | Mouse / touch |
| :--- | :--- | :--- |
| Move (8-way) | `W` `A` `S` `D` | Left deck pad |
| Aim and fire | Arrow keys (8-way); `Space` fires along the last aim | Hold the cursor on the screen, or use the right deck pad |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **AutoGPT Grunts** (100 points): red agents that flood in from all four edges.
- **Rescues:** reach The CEO, Legal, and The Prod DB before the PR Mutators (250 points) do. Each rescue in a chain is worth more, from 1,000 up to 5,000 points.
- **PR Disasters:** a VIP caught by a Mutator becomes a giant green hulk, and some waves start with them. They cannot be destroyed, only pushed back with sustained fire.
- **RLHF 3-Way:** from wave 2, a yellow pickup gives seven seconds of three-beam fire.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
