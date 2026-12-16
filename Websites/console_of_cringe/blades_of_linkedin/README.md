# Blades of LinkedIn

`index.html` is a standalone arcade game that turns the job application process into a short hockey match and resume-packet brawl. Pick Candidate, Recruiter, or Hiring Manager, then play as that role against the ATS. Matches last up to 45 seconds and can end early when a team reaches three points.

## Run

Open `index.html` in a modern browser. There is no install or build step; the game logic and styling are in the page. Google Fonts are loaded from the web for the arcade typeface, with monospace fallbacks if they are unavailable. Audio starts through browser interaction.

## Controls

| Action | Controls |
| --- | --- |
| Choose a role | 1, 2, or 3; use Left/Right on the title screen to cycle |
| Skate | Arrow keys or WASD |
| Pass the resume puck on the rink | Space |
| Shoot on the rink | Shift or X |
| Mash packets during a brawl | Space |
| Shield during a brawl | Shift |
| Force a fight | C or the **FORCE FIGHT** button |
| Play again from the scorecard | Enter or **PLAY AGAIN** |

The on-page D-pad and action buttons support mouse and touch play. The header buttons toggle CRT scanlines and sound effects. After the match, **COPY LINKEDIN SCORECARD** copies a shareable summary.

## Files

- `index.html` — playable game and all runtime code
- `spec.md` — requirements and behavior specification
- `engineering_log.md` — implementation decisions and follow-up notes
