# Who Killed Flash

A plugin is dead, six suspects have alibis, and you have a mouse.

## Description

A MYST-style browser game. You investigate six suspects in the death of Flash, earn a keyframe in each room, open the vault, and reach the verdict.

## Design/Architecture

A scene router shows one scene at a time, scenes write to a single state object, and the display subscribes to it. Hotspot coordinates and game text live in data modules, apart from behavior.

## Quick start

The page uses ES modules, so opening `index.html` from disk does not work. In this folder:

```sh
python -m http.server 8000
```

Open <http://localhost:8000/>. Stop the server with Ctrl+C.

## Requirements

- A current desktop Chrome or Firefox, with a window of at least 1280x800.
- A static web server, such as Python 3.
- An internet connection when you play the hosted copy. There is no offline mode.

There is nothing to install or build. To publish the game, copy this folder to any static host; all its URLs are relative.

## Usage

- An intro plays first. Select **Skip Intro**, or **Enter** when it finishes.
- In the foyer, select a door to enter a room, or the papers on the front desk to open the evidence board.
- **← Foyer** takes you back. The six frames at the top show the keyframes you have earned.
- **Sound** and **Motion** turn off audio and decorative movement on any screen.
- Controls work with the mouse or with Tab and Enter. The flight game in the Vector Gallery uses Space or a held mouse button.
- Reloading the page starts a new visit.

## Layout

- `index.html`, `style.css`: the page
- `js/`: router, state, scenes, and content
- `images/`: scene artwork
- `docs/`: specification, design, plan, and engineering log

## Skills and Technologies Demonstrated

- Scene routing and observer-style state in ES modules
- Percentage-based hotspots that work at any window size
- Spec-first delivery with a recorded design and close-out

## Notes

The project documents reveal the puzzle solutions: [specification](docs/SPEC.md), [design](docs/KICKOFF/DESIGN.md), [plan](docs/KICKOFF/PLAN.md), and [engineering log](docs/ENGINEERING_LOG.md).

## Attribution

Code is under the [MIT License](../../LICENSE).
