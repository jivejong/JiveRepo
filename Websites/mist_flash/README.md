# Who Killed Flash

A MYST-style browser game in which you investigate six suspects in the death of Flash. Earn a keyframe in each room to open the vault and reach the verdict.

## Prerequisites

- A current desktop Chrome or Firefox, with a window of at least 1280x800.
- A static web server to run it locally, for example Python 3. The page uses ES modules, so opening `index.html` from disk does not work.

## Setup

There is nothing to install or build. To publish the game, copy this folder to any static host; all of its URLs are relative.

## Run it

In this folder:

```
python -m http.server 8000
```

Then open <http://localhost:8000/>. Stop the server with Ctrl+C.

## Play

- An intro plays first. Select **Skip Intro**, or **Enter** when it finishes.
- In the foyer, select a door to enter a room, or the papers on the front desk to open the evidence board.
- **← Foyer** takes you back. The six frames at the top show the keyframes you have earned.
- **Sound** and **Motion** turn off audio and decorative movement on any screen.
- Controls work with the mouse or with Tab and Enter. The flight game in the Vector Gallery uses Space or a held mouse button.
- Reloading the page starts a new visit.

## Project documents

[SPEC.md](SPEC.md), [the design](docs/KICKOFF/DESIGN.md), [the plan](docs/KICKOFF/PLAN.md) and [the engineering log](docs/ENGINEERING_LOG.md). They reveal the puzzle solutions.
