# CONSOLE OF CRINGE — 12-in-1 Arcade Cabinet Launcher

A zero-dependency HTML5, CSS, and Vanilla JS coin-op cabinet selector (`index.html`) that binds all 12 **Console of Cringe** retro games into a unified arcade library using the directory structure:

```text
console_of_cringe/
├── index.html
├── sandbox_qix_26/index.html
├── blades_of_linkedin/index.html
├── guardrail_2027/index.html
├── context_crawler/index.html
├── smash_kpi/index.html
├── jira_command/index.html
├── contextipede/index.html
├── systemtime_stack_builder/index.html
├── tempest_of_bugs/index.html
├── buggy_bug_finder/index.html
├── jobber_ats_gauntlet/index.html
└── tap_out_deploy_friday/index.html
```

## Quick Start

1. Place each cabinet's standalone `.html` file as `index.html` inside its matching `console_of_cringe/{game_name}/` subfolder.
2. Open `console_of_cringe/index.html` directly in any modern browser (double-click or serve with any static file server—zero build step or internet access required).

## Controls

| Action | Keyboard | Mouse / Touch |
| :--- | :--- | :--- |
| **Browse 12 Cabinets** | `ArrowUp` / `ArrowDown` or `W` / `S` | Click any ROM in the left list |
| **Pick Random Cabinet** | `R` | `RANDOM CABINET [R]` |
| **Launch Selected Game (`./{game_name}/index.html`)** | `Enter` | `INSERT COIN [ENTER]` or Double-Click ROM |
| **Play Inside Inline Cabinet Theater** | — | `CABINET THEATER` (`Esc` to exit) |
| **Toggle CRT / Web Audio SFX** | — | `CRT: ON/OFF` & `SFX: ON/OFF` |