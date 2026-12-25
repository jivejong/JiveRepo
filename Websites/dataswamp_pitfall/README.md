# The Data Swamps of Northwind

Somewhere in the legacy database are twelve treasures. Also alligators.

## Description

An Atari 2600-style *Pitfall!* clone in a single HTML file. You guide **Query Harry** across 16 connected sectors of the Northwind Swamp and the server tunnels beneath it, and recover all 12 data treasures before the 10-minute batch window expires.

## Design/Architecture

- **One file:** markup, CRT styling, game engine, pixel art, and audio all live in `index.html`.
- **Fixed resolution:** the game draws on a 320x200 canvas and scales it up with crisp pixels.
- **Deterministic world:** the 16 sectors are data in code, so every run has the same layout.
- **Stable physics:** the frame time step is capped at 0.05 seconds, so switching tabs does not drop you through the floor.
- **Forgiving jumps:** coyote time and jump buffering accept a jump pressed slightly late or early.

## Quick start

1. Open `index.html` in a desktop or mobile browser.
2. Click **START EXPEDITION**.

## Requirements

- A modern browser.

## Usage

| Action | Keyboard | Touch / on-screen |
| :--- | :--- | :--- |
| Move left or right | Left/Right arrows or `A` / `D` | D-pad |
| Climb a ladder | Up/Down arrows or `W` / `S` | D-pad |
| Jump or release a vine | `Space`, Up arrow, or `W` | `JUMP` |
| Pause or resume | `P` or `Esc` | `PAUSE` |
| Mute sound | `M` | `SFX` |

### How to play

- **Start:** you have 3 lives and 2,000 points.
- **Two layers:** ladders and ladder holes connect the surface swamp to the server tunnels. The sectors wrap in a loop.
- **Legacy logs:** a hit costs 100 points, not a life.
- **Null pointer pits and wide swamps:** falling in costs a life. The pits grow and shrink.
- **Data gators:** their heads are safe to stand on while the jaws are closed.
- **Fiber vines:** jump into the glowing tip to grab one, then press Jump or Down to let go.
- **Syntax scorpions:** they patrol the tunnels, and touching one costs a life.
- **Firewall walls:** they block the tunnel, so you go around on the surface.

### Treasures

| Treasure | Points |
| :--- | ---: |
| Golden Primary Key | 2,000 |
| Clean CSV Scroll | 3,000 |
| Indexed Ruby | 4,000 |
| Northwind Gold Bar or Master Ledger Bar | 5,000 |

Recovering all 12 shows the **Migration Complete** screen and adds 15 points for each second left.

## Layout

- `index.html`: the game
- `docs/SPEC.md`: requirements specification
- `docs/ENGINEERING_LOG.md`: design decisions and tradeoffs

## Skills and Technologies Demonstrated

- Canvas 2D platformer physics and pixel art drawn from code
- Sound effects synthesized with the Web Audio API
- Keyboard and touch input with a responsive CRT frame

## Notes

High scores reset when you reload the page.

## Attribution

Inspired by *Pitfall!*; the name belongs to its owner. Code is under the [MIT License](../../LICENSE).
