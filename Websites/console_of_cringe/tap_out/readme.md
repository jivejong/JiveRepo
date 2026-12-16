# TAP OUT: DEPLOY FRIDAY — 4:55 PM Hotfix Bar

**Console of Cringe — Cabinet #12**

A zero-dependency HTML5, CSS, and Vanilla JS *Tapper* (1983) four-lane saloon arcade game where you tend four microservice bars (**`AUTH-SVC`**, **`API-GW`**, **`BILLING`**, **`PROD-DB`**) at **4:55 PM on a Friday**—sliding **`Hotfix Pitchers`** to thirsty **`On-Call SREs`**, **`Staff Engineers`**, and **`VP Ops`**, sprinting down the counters to catch returning empty **`404 Mugs`** before they shatter, grabbing **`LGTM Tips`**, and surviving the **`INCIDENT OUTAGE BUS`** within a **55-second Friday deploy clock**.

## Quick Start

1. Open `tap-out-deploy-friday.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Press **`SPACE`**, **`ENTER`**, or click anywhere on the CRT screen to open the bar.

## Controls

| Action | Keyboard | Arcade Deck / Touch |
| :--- | :--- | :--- |
| **Switch Microservice Bar (`0`–`3`)** | `ArrowUp` / `ArrowDown` or `W` / `S` | D-Pad `▲` / `▼` |
| **Pour & Slide Hotfix Pitcher** | `Space`, `Z`, or `X` | `POUR HOTFIX [SPACE]` |
| **Dash Along Bar (Catch `404 Mugs`)** | `ArrowLeft` / `ArrowRight` or `A` / `D` | D-Pad `◄` / `►` |
| **Toggle CRT / Web Audio SFX** | — | `CRT: ON/OFF` & `SFX: ON/OFF` |

## Gameplay Mechanics

- **Four Perspective Microservice Bars:** Switch instantaneously between **`AUTH-SVC`**, **`API-GW`**, **`BILLING`**, and **`PROD-DB`** taps (`▲ / ▼`) and slide full **`Hotfix Pitchers`** (`SPACE`) to push thirsty engineers back out their entry doors.
- **Classic 1983 *Tapper* Risk-Reward Rules:**
  - **Catch Returning `404 Mugs` (`+100` pts):** Halfway-pacified SREs toss empty `404 Mugs` back down the bar—run left/right (`◄ / ►`) to catch them before they fly off the tap end and shatter!
  - **No Empty-Lane Pours:** Sliding a full Hotfix Pitcher down a bar with no customer to catch it shatters at the doorway and costs a life.
  - **`LGTM Tips` (`+500` pts):** Satisfied SREs leave golden `$$$` tips on the counter for bonus points.
- **Shift 2 — `INCIDENT OUTAGE BUS`:** At 4:58 PM, an outage bus pulls up and dumps 3 thirsty engineers onto every single bar simultaneously.

## Project Documentation

- `tap-out-deploy-friday.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `tap-out-deploy-friday-SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `tap-out-deploy-friday-ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.