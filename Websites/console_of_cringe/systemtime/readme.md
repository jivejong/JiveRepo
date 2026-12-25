# Systemtime: Stack Builder

Architecture as it was meant to be done: by stomping on it.

## Description

Cabinet #08. A platform and ladder game inspired by *BurgerTime* (1982). As Chef Architect, you walk over the `FRONTEND`, `GATEWAY`, `VECTOR DB`, and `POSTGRES` layers to drop them onto three production trays within a 60-second deploy clock.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to start building.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Walk | Left/Right arrows or `A`/`D` | D-pad `◄` / `►` |
| Climb ladders | Up/Down arrows or `W`/`S` | D-pad `▲` / `▼` |
| Throw hotfix pepper | `Space`, `Z`, or `X` | `HOTFIX PEPPER [SPACE]` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Layers:** walk across all four segments of a slab to drop it to the next floor or tray.
- **Cascades:** a falling layer knocks down the one below. Enemies riding or under a falling layer earn bonus points (+250 to +1,500) and return to the top.
- **Enemies:** Tech Debt Hotdogs, Scope Creep Pickles, and 0-Day CVE Eggs.
- **Pepper:** you start with three, and each cloud freezes enemies for 3.5 seconds. A `99.99% SLA` coffee adds one pepper and 500 points.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
