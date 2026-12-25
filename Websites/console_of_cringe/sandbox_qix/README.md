# Sandbox: Qix-26

The AI agent is loose in the server grid, and your plan is to draw lines at it.

## Description

Cabinet #00. A territory-claiming game inspired by *Qix* (1981): you draw guardrail firewalls across a server grid to trap rogue AI agents until 75% of it is contained.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen.

## Requirements

- A modern browser.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Move (4-way) | `W` `A` `S` `D` or arrow keys | Directional pad |
| Slow draw | Hold `Shift` | `SOC2 SLOW DRAW` (on/off toggle) |
| Start or restart | `Space` or `Enter` on the title or game-over screen | `DEPLOY AGAIN`, or `RESET` at any time |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Drawing:** move off the border into open grid to start a firewall, and return to safe ground to close it. Every area without an agent in it becomes yours.
- **Two speeds:** fast draw is the default. Slow draw scores double for the capture. The speed is set when the line starts.
- **Stale PR fuse:** stop for more than 0.65 seconds mid-line and a fuse starts burning toward you.
- **Hazards:** you lose a token if an agent touches your unfinished line, or if a Slack ping patrolling the border reaches you. You have three.
- **Levels:** contain 75% to move on. A second agent arrives at level 2, and a third ping at level 3.
- **Scorecard:** when the tokens run out, **COPY LINKEDIN SCORECARD** puts your results on the clipboard. The best score lasts only until you reload.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-007`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
