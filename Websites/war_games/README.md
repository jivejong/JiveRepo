# JOSHUA-83

A friendly computer would like to play a game. Read the list carefully.

## Description

A Cold War terminal in the browser. Phase 1 is a verb-noun text adventure, and phase 2 is a WOPR strategic defense simulation with an SVG map and synthesized audio. It uses symbolic logic only, with no runtime AI.

## Design/Architecture

All game logic lives in `core/` as pure functions, through one `step(state, event)` function. The code in `shell/` turns its output into text, SVG, and sound. Time enters only as tick events, so countdowns can be tested without waiting.

The shipped HTML, CSS, and JavaScript are about 42 KB uncompressed, under a 130 KB ceiling that a test enforces.

## Quick start

From the repository root:

```sh
cd Websites/war_games
python -m http.server 8000
```

Open `http://localhost:8000`.

## Requirements

- A modern browser with ES modules, SVG, and Web Audio.
- A static HTTP server, because ES modules do not load from `file://`.
- Node.js, only to run the tests.

## Configuration

There are no config files or environment variables. `BAUD`, `MUTE`, and `DEBUG` change settings during a session and survive `REBOOT`.

## Usage

### Phase 1: text adventure

Enter verb-noun commands at the `>` prompt:

- **Looking and moving:** `LOOK` (`L`), `EXAMINE` (`X`, `READ`, `LOOK AT`) `<item>`, `GO`, or the bare directions `N`, `S`, `E`, `W` (`NORTH`, `SOUTH`, `EAST`, `WEST`)
- **Items and devices:** `TAKE` (`GET`) `<item>`, `DROP <item>`, `INVENTORY` (`I`), `PUT <item> IN|ON <container>`, `TURN ON <item>`, `DIAL <number>`, `CONNECT`, `HANG UP`
- **At `LOGON:`** `HELP GAMES` lists the catalog. `HANG UP` or walking away disconnects.

Walkthrough to phase 2 (spoilers):

```text
> LOOK
> W
> TURN ON IMSAI
> E
> S
> TAKE PHONE
> N
> W
> PUT PHONE IN COUPLER
> DIAL 408
> E
> S
> S
> E
> READ MICROFICHE
> READ OBITUARY
> W
> N
> N
> W
> CONNECT
> JOSHUA
```

### Phase 2: WOPR simulation

1. Press Enter or type any greeting to receive `SHALL WE PLAY A GAME?`.
2. Enter `LIST GAMES`, or `GLOBAL THERMONUCLEAR WAR`, optionally after `PLAY`.
3. Choose a side: `1` (`UNITED STATES`) or `2` (`SOVIET UNION`).
4. Enter comma-separated primary target cities, then secondary ones, from the other side:
   - US cities: `LAS VEGAS`, `SEATTLE`, `NEW YORK`, `WASHINGTON`, `CHICAGO`, `LOS ANGELES`, `HOUSTON`, `OMAHA`
   - USSR cities: `MOSCOW`, `LENINGRAD`, `KIEV`, `MINSK`, `MURMANSK`, `NOVOSIBIRSK`, `VLADIVOSTOK`, `PETROPAVLOVSK`
5. Tracks advance once per second while DEFCON steps from `5` to `1`, followed by a 10-second launch countdown.
6. At DEFCON `2` or `1`, enter `TIC-TAC-TOE` (or `TIC TAC TOE`), then `0` at `NUMBER OF PLAYERS:`. The exhaustive search prints `WINNER: NONE` and stands down to DEFCON `5`.

### System commands

| Command | Effect |
| :--- | :--- |
| `BAUD 300\|1200\|2400\|9600` | Set the teletype rate (`baud / 10` characters per second; default `1200`) |
| `MUTE` | Toggle sound |
| `DEBUG` | Toggle the JSON telemetry drawer |
| `REBOOT` | Reset the game, timers, and map, keeping `baud`, `muted`, and `debug` |
| `Esc` | Print queued text immediately |

## Tests

From `Websites/war_games/`:

```sh
node --test
```

## Layout

- `index.html`, `style.css`: the page
- `core/`: pure game logic
- `shell/`: text, map, and sound
- `tests/`: Node tests
- `docs/`: [specification](docs/SPEC.md), [engineering log](docs/ENGINEERING_LOG.md), and close-out

## Skills and Technologies Demonstrated

- Functional core with an imperative shell
- A command parser and a minimax search
- Automated tests with Node's built-in runner, including a size ceiling

## Attribution

Inspired by the film *WarGames* (1983). Code is under the [MIT License](./license).
