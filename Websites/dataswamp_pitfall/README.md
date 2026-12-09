# The Data Swamps of Northwind

A retro, Atari 2600-inspired *Pitfall!* clone built with **pure HTML, CSS, and Vanilla JavaScript**. Zero frameworks, zero build steps, zero external assets—just a single self-contained `.html` file that runs straight in the browser.

## Overview

Guide **Query Harry** across 16 interconnected sectors of the legacy Northwind Swamp and its subterranean Server Tunnels. Recover all **12 sacred data treasures** before the 10-minute batch window expires.

## How to Run

No `npm install`, no bundlers, no local server required:

1. Download or save `data_swamps_of_northwind.html`.
2. Double-click the file to open it in any modern desktop or mobile web browser.
3. Click **START EXPEDITION** and play.

## Controls

| Action | Keyboard | Touch / On-Screen |
| :--- | :--- | :--- |
| **Move Left / Right** | `Arrow Left` / `Arrow Right` or `A` / `D` | `◀` / `▶` D-Pad |
| **Climb Ladder** | `Arrow Up` / `Arrow Down` or `W` / `S` | `▲` / `▼` D-Pad |
| **Jump / Release Vine** | `Space` (or `Arrow Up` / `W`) | `JUMP` Button |
| **Pause / Resume** | `P` or `Esc` | `PAUSE` Toolbar Button |
| **Mute / Unmute SFX** | `M` | `SFX` Toolbar Button |

## Gameplay & Hazards

- **Surface Swamp & Server Tunnels:** Use ladders (or drop through open ladder holes) to move between the surface swamp and the underground server tunnels. The 16 sectors wrap horizontally in a continuous loop.
- **Legacy Logs:** Rolling logs that trip Query Harry and deduct 100 points on contact. Jump over them!
- **Null Pointer Pits:** Expanding and shrinking dark bogs in the center of the path. Time your jumps carefully.
- **Data Gators:** Three gators guard wide swamp basins. Their jaws open and close on a steady rhythm—hop across their heads while their jaws are closed.
- **Fiber Vines:** Jump into the glowing tip of a swinging vine to grab on, then press Jump (or Down) to launch across wide swamps.
- **Syntax Scorpions:** Patrolling red hazards in the underground tunnels. Jump over them or avoid them entirely.
- **Firewall Brick Walls:** Underground barriers that force you back to the surface to find another route.

## Treasures (12 Total)

- **Golden Primary Key** (+2,000 pts)
- **Clean CSV Scroll** (+3,000 pts)
- **Indexed Ruby** (+4,000 pts)
- **Northwind Gold Bar / Master Ledger Bar** (+5,000 pts)

Recovering all 12 treasures triggers the **Migration Complete** victory screen and awards a time bonus based on your remaining batch window.

## Technical Highlights

- **Single-File Architecture:** All markup, CRT styling, game engine, pixel art, and audio live inside `data_swamps_of_northwind.html`.
- **Crisp Pixel Art:** Rendered on a virtual `320×200` HTML5 `<canvas>` with `image-rendering: pixelated` and `imageSmoothingEnabled = false`.
- **Synthesized 8-Bit Audio:** Built-in Web Audio API synthesizer generates jump, vine-grab, treasure, log-trip, death, and victory sound effects procedurally.
- **Responsive CRT Cabinet:** Pure CSS bezel, subtle scanline overlay, Atari-style HUD, and touch-friendly controls for mobile play.