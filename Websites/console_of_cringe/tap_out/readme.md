# Tap Out: Deploy Friday

It is 4:55 on a Friday, and everyone wants a hotfix.

## Description

Cabinet #12. A four-lane serving game inspired by *Tapper* (1983). Tend the `AUTH-SVC`, `API-GW`, `BILLING`, and `PROD-DB` bars, serving On-Call SREs, Staff Engineers, and VP Ops within a 55-second deploy clock.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to open the bar.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Switch bars | Up/Down arrows or `W`/`S` | D-pad `▲` / `▼` |
| Pour and slide a pitcher | `Space`, `Z`, or `X` | `POUR HOTFIX [SPACE]` |
| Dash along the bar | Left/Right arrows or `A`/`D` | D-pad `◄` / `►` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Serving:** slide full pitchers to push thirsty engineers back out their doors.
- **Mugs:** partly satisfied customers send empty `404 Mugs` back. Catch them for 100 points before they fall off the end.
- **Wasted pours:** a pitcher sent down an empty lane breaks and costs one of your three lives.
- **Tips:** `LGTM` tips on the counter are worth 500 points.
- **Shift 2:** at 4:58 PM, the Incident Outage Bus puts three engineers on every bar at once.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
