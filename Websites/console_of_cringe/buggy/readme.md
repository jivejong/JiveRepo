# Buggy: Bug Finder

An observability tower where the bugs observe you back.

## Description

Cabinet #10. A platformer inspired by *Mappy* (1983). You play Buggy the Observability Mouse, bouncing between five microservice floors and collecting `Unit Test`, `Telemetry`, `Trace Log`, and `Root Cause` evidence. Production Bug Meowkies and Chief Incident Goro give chase, and the incident audit clock runs for 60 seconds.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to begin the audit.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Run and exit shafts | Left/Right arrows or `A`/`D` | D-pad `◄` / `►` |
| Slam a breaker or pulse door | `Space`, `Z`, or `X` | `SLAM BREAKER [SPACE]` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Trampolines:** step off a floor into one of the three shafts to bounce. Each bounce in a row changes the color (green → cyan → yellow → red), and the fourth snaps the trampoline. Landing on a floor resets the count.
- **Safety and pairs:** you cannot be hurt while bouncing in a shaft. Collect two matching pieces of evidence back to back for double points.
- **Doors:** slam a door to stun nearby bugs. A gold Microwave door launches a `TRACE PULSE!` that sweeps the floor.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
