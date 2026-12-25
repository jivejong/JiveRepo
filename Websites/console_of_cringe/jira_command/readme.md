# Jira Command

The tickets are falling from the sky, which is at least honest.

## Description

Cabinet #05. A defense game in the style of *Missile Command*. Operate the `BACKLOG`, `STAGING`, and `HOTFIX` batteries and protect six corporate sanctuaries through a 50-second sprint clock.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Click the sky, or press `Space` or `Enter`, to start sprint 1.

## Usage

| Action | Mouse / touch | Keyboard |
| :--- | :--- | :--- |
| Aim | Move the mouse or tap the sky | Follows the cursor |
| Fire the nearest battery | Click or tap the sky | `Space` |
| Fire `BACKLOG` (left) | `BACKLOG` deck button | `1` or `Q` |
| Fire `STAGING` (center) | `STAGING` deck button | `2` or `W` |
| Fire `HOTFIX` (right) | `HOTFIX` deck button | `3` or `E` |
| Toggle CRT or sound | `CRT: ON/OFF`, `SFX: ON/OFF` | none |

### How to play

- **Ammunition:** each battery holds 12 rounds, refilled between sprints. `STAGING` fires faster (840 px/s) than the other two (620 px/s).
- **Chain reactions:** blasts detonate nearby tickets, 125 points each.
- **P0 Bug** (red): falls straight at `PROD SERVER`, `WEEKEND`, `BALANCE`, `PTO REQ`, `SANITY`, or `DEEP WORK`.
- **Scope Creep** (purple): splits into more warheads unless you catch it high.
- **Per My Last Email** (yellow, sprint 2 on): steers around your blasts. Worth 250 points.
- **Agile Coach and CEO's Nephew:** saucers that drop new work. Worth 500 points.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
