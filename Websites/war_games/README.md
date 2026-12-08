# JOSHUA-83

JOSHUA-83 is a browser-based interactive fiction and Cold War terminal simulator that pairs a Phase 1 verb-noun text adventure with a Phase 2 WOPR strategic defense simulation. It is built in zero-dependency vanilla HTML, CSS, and ES2022+ JavaScript (~42 KB uncompressed, under the 130 KB ceiling) using deterministic symbolic logic, native SVG vector graphics, and procedural Web Audio synthesis.

## Prerequisites

- A modern browser with ES module, SVG, and Web Audio API support.
- Any static HTTP server (for example Python 3), because native ES modules must be served over HTTP rather than `file://`.
- Optional (for running automated tests only): Node.js with the built-in `node --test` runner.

## Setup

No build step or package installation is required. Serve the `Websites/war_games/` directory over HTTP:

```sh
cd Websites/war_games
python -m http.server 8000
```

Open `http://localhost:8000` in your browser.

## Usage

### Phase 1 (text adventure)

Enter verb-noun commands at the `>` prompt:

- Movement and observation: `LOOK` (`L`), `EXAMINE` (`X`, `READ`, `LOOK AT`) `<item>`, `GO` or bare directions `N`, `S`, `E`, `W` (`NORTH`, `SOUTH`, `EAST`, `WEST`)
- Inventory and devices: `TAKE` (`GET`) `<item>`, `DROP <item>`, `INVENTORY` (`I`), `PUT <item> IN|ON <container>`, `TURN ON <item>`, `DIAL <number>`, `CONNECT`, `HANG UP`
- At `LOGON:`: `HELP GAMES` lists the WOPR catalog; `HANG UP` or walking away disconnects.

Verified Phase 1 walkthrough to reach Phase 2:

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

### Phase 2 (WOPR simulation)

1. Press Enter or type any greeting to receive `SHALL WE PLAY A GAME?`.
2. Enter `LIST GAMES` to print the catalog, or enter `GLOBAL THERMONUCLEAR WAR` (optionally prefixed with `PLAY`).
3. Choose a side: `1` (`UNITED STATES`) or `2` (`SOVIET UNION`).
4. Enter comma-separated primary target cities, then secondary target cities, from the opposing side:
   - US cities: `LAS VEGAS`, `SEATTLE`, `NEW YORK`, `WASHINGTON`, `CHICAGO`, `LOS ANGELES`, `HOUSTON`, `OMAHA`
   - USSR cities: `MOSCOW`, `LENINGRAD`, `KIEV`, `MINSK`, `MURMANSK`, `NOVOSIBIRSK`, `VLADIVOSTOK`, `PETROPAVLOVSK`
5. Tracks advance once per second across the SVG theater map as DEFCON steps from `5` to `1` followed by a 10-second launch countdown.
6. At DEFCON `2` or `1`, enter `TIC-TAC-TOE` (or `TIC TAC TOE`), then `0` at `NUMBER OF PLAYERS:` to run the exhaustive minimax search, print `WINNER: NONE`, and stand down to DEFCON `5`.

### System commands and controls

Available in any mode:

- `BAUD 300|1200|2400|9600` — set teletype rate (`baud / 10` characters per second; default `1200`)
- `MUTE` — toggle synthesized Web Audio output immediately
- `DEBUG` — toggle the JSON symbolic telemetry drawer
- `REBOOT` — reset game state, timers, and theater map while keeping `baud`, `muted`, and `debug` settings
- `Esc` — flush queued teletype output immediately

### Running tests

From `Websites/war_games/`:

```sh
node --test
```

## Configuration

There are no config files or environment variables. Runtime settings (`baud`, `muted`, `debug`) are changed in-session with `BAUD`, `MUTE`, and `DEBUG` and preserved across `REBOOT`.
