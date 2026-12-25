# Console of Cringe

Twelve cabinets about work, for people avoiding it.

## Description

Console of Cringe is a browser arcade of short, satirical games about AI, software work, and hiring. A launcher lists twelve cabinets and runs each one in place or as its own page.

Cabinet 00, Sandbox: Qix-26, is incomplete: `sandbox_qix/index.html` currently holds a copy of Context Crawler, so the twelve cabinets contain eleven different games.

## Design/Architecture

```text
index.html (launcher)
   ├── cabinet list in the page's own script
   ├── animated preview drawn on a canvas
   └── <game>/index.html
           opened in the cabinet theater (an iframe) or as a full page
```

- **One page per game:** markup, styles, and code live in that folder's `index.html`. Games share no script or stylesheet.
- **No build and no backend:** the pages are static files that open straight from disk. They save nothing in browser storage.
- **Fixed cabinet list:** the launcher does not scan folders. To add a game, add an entry to `CABINETS` in `index.html`.
- **Sound and graphics in code:** games draw on a canvas and synthesize their effects with the Web Audio API.

## Quick start

1. Open `index.html` in a modern browser.
2. Select a cabinet.
3. Press `Enter` or click **INSERT COIN** to play, or use **CABINET THEATER** to stay in the launcher.

Any static file server works too. For example, run this from the `console_of_cringe` folder and open `http://localhost:8000`:

```sh
python -m http.server 8000
```

## Requirements

- A modern browser.
- No internet connection, except that Blades of LinkedIn loads its typeface from Google Fonts and falls back to monospace without it.

## Usage

### Launcher controls

| Action | Controls |
| --- | --- |
| Browse cabinets | Up/Down arrows or `W`/`S`, or click a cabinet |
| Choose a random cabinet | `R` or **RANDOM CABINET** |
| Launch the selected cabinet | `Enter` or **INSERT COIN**, or double-click a cabinet |
| Open or close the cabinet theater | **CABINET THEATER** to open, `Esc` to close |
| Toggle display effects and sound | **CRT: ON/OFF** and **SFX: ON/OFF** |

Each game lists its own controls in its README.

### 00. [Sandbox: Qix-26](./sandbox_qix/)

Inspired by Qix. The design has you draw firewalls across a server grid to fence in rogue AI agents until 75% is contained. The playable page is missing for now, and the folder runs Context Crawler instead.

### 01. [Blades of LinkedIn](./blades_of_linkedin/)

Inspired by Blades of Steel. Play as a Candidate, Recruiter, or Hiring Manager in a 45-second hockey match against the applicant tracking system. When the teams collide often enough, the match becomes a resume-packet brawl.

### 02. [Guardrail: 2027](./guardrail_2027/)

Inspired by Robotron: 2084. Hold off runaway AI agents on a production server grid in a twin-stick shooter. Rescue the CEO, Legal, and the production database before something turns them into a PR disaster.

### 03. [Context Crawler](./context_crawler/)

Inspired by Gauntlet. Guide an AI orchestrator through an enterprise maze and destroy the agent spawners. Your context window drains the whole way to PROD.

### 04. [Smash KPI](./smash_kpi/)

Inspired by Smash TV. Survive a startup game show, grab term sheets and GPUs, and take down the cybernetic board member. It is all broadcast live, naturally.

### 05. [Jira Command](./jira_command/)

Inspired by Missile Command. Fire three batteries at P0 bugs, scope creep, and other incoming tickets. Protect the weekend, among other things.

### 07. [Contextipede](./contextipede/)

Inspired by Centipede. Shoot a segmented swarm of AI context as it winds through token mushrooms. Hallucination spiders and prompt-injection scorpions join in.

### 08. [Systemtime: Stack Builder](./systemtime/)

Inspired by BurgerTime. Climb an architecture diagram as Chef Architect and walk over its layers to drop them onto production trays. Tech debt follows you.

### 09. [Tempest of Bugs](./tempest_of_bugs/)

Inspired by Tempest. Steer an API gateway around a neon call stack and shoot the bugs climbing it. One Git Revert per tube clears everything.

### 10. [Buggy: Bug Finder](./buggy/)

Inspired by Mappy. Bounce between floors of an observability tower, collect incident evidence, and stay ahead of production bugs. The audit clock does not stop.

### 11. [Jobber: ATS Gauntlet](./jobber/)

Inspired by Frogger. Hop a resume across screening traffic and a river of recruiter messages into five hiring-manager inboxes.

### 12. [Tap Out: Deploy Friday](./tap_out/)

Inspired by Tapper. It is 4:55 on a Friday, and you are serving hotfixes to the on-call crew across four bars. Catch the returned mugs and survive the outage bus.

## Layout

```text
console_of_cringe/
├── index.html          launcher
├── README.md           this guide
├── docs/               launcher specification and engineering log
└── <game>/             one folder per cabinet
    ├── index.html      the game
    ├── readme.md       controls and rules (README.md in two folders)
    ├── spec.md         specification
    └── engineering_log.md
```

## Skills and Technologies Demonstrated

- **Arcade game programming:** canvas rendering, frame-based game loops, collisions, and simple enemy behavior.
- **Sound synthesis:** effects generated with the Web Audio API.
- **Input handling:** keyboard, mouse, and touch controls, including on-screen arcade decks.
- **Plain web stack:** HTML, CSS, and JavaScript with no build step, with an iframe theater in the launcher.

## Attribution

Released under the [MIT License](../../LICENSE). The classic arcade game named under each cabinet inspired it. Those names belong to their owners.
