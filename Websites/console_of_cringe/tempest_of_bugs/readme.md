# Tempest of Bugs

The call stack is a tube, and everything in it is coming up.

## Description

Cabinet #09. A vector tube shooter inspired by *Tempest* (1981). Steer the API Gateway around the rim of a 16-lane web that runs from the `API RIM` down to the `CORE DB` pit, within a 55-second clock.

## Quick start

1. Open `index.html` in a modern browser. There is nothing to install.
2. Press `Space` or `Enter`, or click the screen, to enter tube 1.

## Usage

| Action | Keyboard | Arcade deck / touch |
| :--- | :--- | :--- |
| Move left along the bottom rim (clockwise) | Left arrow or `A` | `◄ CW` |
| Move right along the bottom rim (counter-clockwise) | Right arrow or `D` | `CCW ►` |
| Fire assertion bolts | `Space` | `ASSERT BOLT [SPACE]` |
| Git Revert Superzapper | `Shift`, `X`, or `Z` | `GIT REVERT [SHIFT / X]` |
| Toggle CRT or sound | none | `CRT: ON/OFF`, `SFX: ON/OFF` |

### How to play

- **Three tubes:** REST API Circle, Microservice Star, and GraphQL Infinity.
- **Race Condition Flippers** (150 points): flip between lanes on the way up and patrol the rim if they get there.
- **Memory Leak Tankers** (200 points): split into two fast Flippers when shot.
- **Regression Spikers** (100 points, tube 2 on): leave spikes in their lanes that take repeated shots to clear.
- **Superzapper:** once per tube, destroy every bug on screen for 100 points each.

## Layout

- `index.html`: the game and all its code
- `spec.md`: requirements specification (`R-001`–`R-006`, `DC-01`–`DC-03`)
- `engineering_log.md`: decisions and build notes
