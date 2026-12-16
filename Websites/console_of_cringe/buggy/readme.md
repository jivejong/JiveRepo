# BUGGY: BUG FINDER — Observability Tower

**Console of Cringe — Cabinet #10**

A zero-dependency HTML5, CSS, and Vanilla JS _Mappy_ (1983) multi-story platformer where you play as **Buggy the Observability Mouse**, bouncing across 5 microservice floors on color-degrading **Load-Balancer Trampolines** (Green $\rightarrow$ Cyan $\rightarrow$ Yellow $\rightarrow$ Red before snapping after 4 consecutive bounces!) to collect paired **`Unit Test`**, **`Telemetry`**, **`Trace Log`**, and **`Root Cause`** evidence items while slamming **`Circuit Breaker`** and **`Microwave Trace Pulse`** doors to stun chasing **`Production Bug Meowkies`** and **`Chief Incident Goro`** within a **60-second incident audit clock**.

## Quick Start

1. Open `index.html` directly in any modern browser (double-click or serve locally—no build step, npm install, or internet connection required).
2. Press **`SPACE`**, **`ENTER`**, or click anywhere on the CRT screen to begin the observability audit.

## Controls

| Action                                | Keyboard                                | Arcade Deck / Touch           |
| :------------------------------------ | :-------------------------------------- | :---------------------------- |
| **Run Left / Right & Exit Shafts**    | `ArrowLeft` / `ArrowRight` or `A` / `D` | D-Pad `◄` / `►`               |
| **Slam Circuit Breaker / Pulse Door** | `Space`, `Z`, or `X`                    | `SLAM BREAKER [SPACE]`        |
| **Toggle CRT / Web Audio SFX**        | —                                       | `CRT: ON/OFF` & `SFX: ON/OFF` |

## Gameplay Mechanics

- **Load-Balancer Trampolines (Max 4 Consecutive Bounces):** Step off any floor into the 3 vertical shafts to bounce between floors. Each consecutive bounce degrades the trampoline color (Green $\rightarrow$ Cyan $\rightarrow$ Yellow $\rightarrow$ Red) until it snaps on bounce #4—touching down on any solid floor resets the bounce counter!
- **Mid-Air Safety & Paired 2X Evidence:** Just like 1983 _Mappy_, Buggy cannot be harmed while bouncing mid-air inside a shaft. Collect matching evidence items back-to-back (`UNIT TEST`, `TELEMETRY`, `TRACE LOG`, `ROOT CAUSE`) for **2X** paired points.
- **Circuit Breakers & Microwave Trace Doors:** Press **`SPACE`** near any floor door to slam it open—stunning nearby bugs, or launching a floor-wide rainbow **`TRACE PULSE!`** from gold Microwave doors to sweep **`Production Bugs`** and **`Chief Incident Goro`** off the floor.

## Project Documentation

- `index.html` — Single-file game implementation (HTML5 `<canvas>`, inline CSS, Vanilla JS, procedural `AudioContext` synth).
- `SPEC.md` — XML requirements specification (`<requirements_spec version="1.0">`) defining functional requirements (`R-001`–`R-006`), data contracts (`DC-01`–`DC-03`), and constraints.
- `ENGINEERING_LOG.md` — Append-only decision and build log adhering to `engineering-log-standard` v1.1.
