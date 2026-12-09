# DESIGN: Who Killed Flash (SPEC version: 0.2)

Status: final, approved 2026-12-08 (D-001 to D-012, the assumptions, the indictments and the hints). SPEC.md was not edited at the gate.

## Shape

- **Page and modules:** one static page (index.html, style.css) loads native ES modules. There is no build step and no libraries.
- **Stage:** a 16:10 box sized to fit the window (at least 1280x800). The scene image fills it. Every hotspot, widget and art-fix patch is placed in percent of the stage.
- **HUD:** always on top of the stage. It holds the six-frame timeline, mute, reduced motion, back, and the room hint when shown.
- **Visit state:** one in-memory object (DC-01). It has keyframes[6], a fail count per room, hintShown per room, muted, reducedMotion and switchFlipped. Mutator functions change it and emit a change event.
- **Router:** show(sceneId) calls leave() on the current scene, then enter() on the next one.
- **Scenes:** intro, foyer, board, memo, gallery, booth, projection, server, vault, verdict.
- **Audio:** one module holds one AudioContext and a master gain. Every voice is synthesized: click, whoosh, techno loop, fan, four Simon tones.
- **Content:** one module holds the DC-02 suspects, the indictments, the hints and the verdict text.
- **Data flow:** a scene interaction calls a state mutator. The change event updates the HUD, the board and the vault lock.

## Decisions

### D-001 Single page, native ES modules

Decision: one index.html loads `<script type="module">` files directly, with no bundler.
Options: one HTML page per scene, rejected because state would be lost between pages (R-027, R-028) or need storage (DC-01) | one classic script file, rejected because a single large file makes slices collide.
Why: this keeps the visit state alive across scenes with no build step. Modules need an HTTP origin, which static hosting provides.
Basis: ACTUAL
Traces: R-026, R-027, R-028 | DC-01 | constraint: vanilla JS and HTML; no build step; static hosting
Revisit when: the page must run from file://.
Status: active

### D-002 Percent-positioned stage over the scene image

Decision: each scene is the image plus absolutely positioned HTML elements, placed in percent of a letterboxed 16:10 stage.
Options: draw each whole scene on a canvas, rejected because the kill-switch swap, text overlays and buttons would all have to be hand-drawn (R-010) | HTML image maps, rejected because they don't scale and can't carry overlays.
Why: the art is 2560x1600, which is 16:10, so percent coordinates hold at any window size of 1280x800 or larger.
Basis: ACTUAL
Traces: R-010, R-026, R-031 | constraint: ten existing 2560x1600 images; smallest window 1280x800
Revisit when: a window ratio other than 16:10 must be filled without letterboxing.
Status: active

### D-003 One in-memory visit state with mutators

Decision: a single state object, changed only by mutators (awardKeyframe(n), addFail(room), setMuted, setReducedMotion, setSwitch), which emit 'change'. Nothing is written to storage.
Options: sessionStorage or localStorage, rejected because state would survive a reload, breaking DC-01 and R-017 | state kept inside each scene, rejected because a room's fail count would be lost when the player leaves (R-028).
Why: DC-01 lists exactly this state. awardKeyframe is idempotent, so replaying a finished room changes nothing (R-016 criterion 3).
Basis: ACTUAL
Traces: DC-01, R-008, R-009, R-011, R-012, R-016, R-028, R-031
Revisit when: progress must persist between visits (currently a non-goal).
Status: active

### D-004 Scene lifecycle: enter() and leave()

Decision: every scene module exports enter(stageEl) and leave(). leave() cancels the scene's timers, its rAF loop and its audio voices. enter() always starts the room's interaction from its initial state.
Options: keep scenes alive in the background, rejected because R-029 needs a restart on return and R-032 and R-034 need sound to stop when the player leaves.
Why: this one rule satisfies restart on return, stopping sound on leave, and timed interactions waiting for Start.
Basis: ACTUAL
Traces: R-007, R-029, R-032, R-034, R-039, R-027
Revisit when: a room must resume mid-interaction.
Status: active

### D-005 Web Audio, unlocked on first click, with a master gain for mute

Decision: create the AudioContext on the first click anywhere, from the mouse or the keyboard. All voices route through one master GainNode; mute sets it to 0. Every sound is synthesized from oscillators and noise buffers.
Options: `<audio>` elements playing generated WAV data URIs, rejected because that is more code for less control and gives no clean fan ramp (R-032).
Why: browsers block audio before a gesture, so this matches R-019 by construction. One gain node covers mute on every screen.
Basis: ACTUAL
Traces: R-019, R-020, R-032, R-034, R-023 | constraint: generated sounds, no audio files
Revisit when: a sound needs recorded audio.
Status: active

### D-006 Reduced motion is a flag plus a class

Decision: state.reducedMotion sets `.reduced-motion` on the stage. CSS removes intro and popup entry animations. JS skips the particle trail and the spring overshoot. Gameplay movement ignores the flag. The default is motion on.
Options: the OS setting prefers-reduced-motion alone, rejected because R-021 requires an in-game control.
Why: R-021 separates decorative motion from game movement, and one flag checked at those few points does that.
Basis: ACTUAL
Traces: R-021, R-033
Revisit when: a new decorative effect is added.
Status: active

### D-007 Kill switch: CSS swap plus an event guard

Decision: every interactive element is a native `<button>` or `<input>`, except the Memo Study letter link (`<a>`), which is never on screen while the switch is flipped. Exempt controls carry `data-keep`: the vault switch, mute and reduced motion. While the switch is flipped:
- `.killed` on the root hides each other control's contents and shows the dead-plugin icon;
- a capture-phase listener on document cancels pointer and key events aimed at controls without `data-keep`. Tab is let through, so keyboard focus can move on.

Options: re-render every scene in a dead mode, rejected because it duplicates every scene.
Why: one class and one listener cover every current and future control. Back is a control, so it dies too, which matches R-027.
Basis: ACTUAL
Traces: R-010, R-011, R-027
Revisit when: an interactive element that is not a button or input is needed.
Status: active

### D-008 Dead-plugin icon: one original inline SVG

Decision: one `<symbol>` in index.html. The drawing is a rounded grey tile with a two-prong plug pulled out of its socket and a short jagged crack across the tile. It must not copy any browser's or vendor's missing-plugin artwork. The kill switch uses it, and so do the patches over the "f" mark in 07 and 08.
Options: a PNG drawn outside the project, rejected because it adds an asset step and the constraint asks for original art.
Why: one asset covers the kill-switch swap and the vault art fix.
Basis: ACTUAL
Traces: R-010 | constraint: the dead-plugin icon is original art | Q-D overlay choice
Revisit when: the user supplies their own icon.
Status: active

### D-009 Art fixes are HTML patches from one region map

Decision: each art problem is fixed by an HTML patch, either a styled label with corrected text or an icon. Each patch sits at a percent rectangle listed in a region map. SP-001 produces that map together with every hotspot and widget region.
Options: edit the images, rejected because the user chose overlays (Q-D, 2026-12-08).
Why: one data table drives the hotspots, the widgets and the patches, so the coder never estimates a position.
Basis: ACTUAL
Traces: R-013, R-026, R-031 | Q-D (user answer 2026-12-08)
Revisit when: the art is replaced.
Status: active

### D-010 Timed values integrate real elapsed time

Decision: each timed interaction keeps its value (battery, stability, playhead, flight time). On every rAF frame the value advances by dt measured with performance.now(). The current rate is used, so the drain rate can change mid-run. Spawns and stalls are scheduled against the same clock.
Options: setInterval ticks, rejected because they drift, and a rate change mid-run (R-030) is awkward.
Why: R-030, R-037 and R-038 state exact seconds. Real elapsed time keeps them true even when the tab was hidden.
Basis: ACTUAL
Traces: R-030, R-037, R-038, R-022, R-024, R-001, R-006
Revisit when: timing must pause while the tab is hidden.
Status: active

### D-011 Content lives in one module; identities are read only by the verdict

Decision: content.js exports the following, and only the verdict scene imports `identity`:
- `suspects`: number, alias, identity and room, from DC-02;
- `indictments`;
- `hints`;
- `verdict`, ending with the R-015 line;
- `letterUrl`.

Options: text written inside each scene, rejected because an identity could leak before the verdict (R-013, R-014).
Why: one import boundary enforces "alias only before the verdict".
Basis: ACTUAL
Traces: DC-02, R-013, R-014, R-015, R-001, R-008
Revisit when: content needs translation.
Status: active

### D-012 Deployment: a self-contained folder with relative URLs

Decision: every URL is relative, so the folder runs from any static host's subpath. The local check is `python -m http.server` run in the folder. The host is chosen later, with no CI workflow.
Options: pick and configure a host now, rejected because no requirement needs it before the game is done.
Why: this satisfies static hosting at $0 without a build or workflow.
Basis: ACTUAL
Traces: constraint: static hosting; no server-side code; cost ceiling $0; no build step
Revisit when: the user picks a host.
Status: active

## Spikes

### SP-001 Region map for all ten images

Blocks: D-002, D-009, R-026, R-031, R-033, R-035, R-037
Timebox: one session
Exit: a regions table (image, id, kind [hotspot | widget | patch], left%, top%, width%, height%, patch text) and a `?regions` view that outlines every rectangle on its scene. The user approves a screenshot of each scene.
Result: Approved by user on 2026-12-08 ("next"). All 10 scenes mapped in js/regions.js and verified via /?regions in Chrome at 1280x800 (sp001_regions_review.md). The `?regions` view was removed on 2026-12-08 because the game does not need it to run.

## Assumptions

- Projection Room: each wrong confirm counts as one fail. This was the user's answer on 2026-12-08.
- Verification is manual, in the latest Chrome and Firefox: there are no test libraries and no build step.
- Reduced motion defaults to off (motion on). No requirement sets a default.
- **Vector Gallery mechanic:**
  - The microsite "Neon Vector Studio '04" has a menu with Home, Lab and Options. Menus bounce open and buttons morph on hover.
  - Options holds three toggles: "High quality", "Loop intro" and "Show frame time". Only the last one awards the keyframe (R-004).
  - Lab holds the flyer's Start (R-022). It is flown by holding Space or the mouse to rise, through a scrolling tunnel.
- **Audio Booth mechanic:**
  - The three soundboard pads sit on the centre mixer: Click, Whoosh, Techno Loop.
  - Each trigger shows a caption toast naming the sound (R-003).
  - A separate Simon panel has four pads, four tones, and a label and flash on each pad.
- **Projection Room mechanic:**
  - The scrubber is a 96-step range covering Jan 2008 to Dec 2015, laid over the painted scrubber.
  - Confirm is the painted KEYFRAME button.
  - The timing game uses the PLAY and STOP buttons.
  - The player picture is a canvas frame drawn from the month index.
- **Memo Study mechanic** (user choice, 2026-12-08):
  - After Start, four unmarked hotspots each uncover one indictment when selected: the filing cabinet (proprietary lock-in), the desk letter (touchscreens), the CRT screen (Mac crashes) and the tape recorder (battery drain).
  - The CRT and the tape recorder respond only while "Legacy Plugin" is on. Selected with it off, they show "Plugin required."
  - The Legacy Plugin toggle is the console box on the desk.
  - The battery meter is an overlay in the room.
- **Server Ward mechanic** (user choice, 2026-12-08):
  - After Start, a popup appears every 0.8 s at a random position inside the browser-window region.
  - Each popup has three buttons. "Install now" is a decoy: it closes the popup and opens two more. "Remind me later" is a decoy: it closes the popup, which comes back 3 s later. The small ✕ is the only close that counts.
  - The stability meter is laid over the painted gauge.

## Open questions

- After the verdict: "New game" and "Exit" controls are not in the SPEC. They need the requirements stage in change mode. Until then, reloading starts a new visit (R-017, DC-01). Exit also needs a destination URL. (blocks: nothing)
- Static host choice. (blocks: nothing)

## Hints (approved 2026-12-08)

- Projection Room: "Find the month the world's biggest video site made its HTML5 player the default."
- Memo Study: "Some evidence only plays with the plugin running. Find the quiet ones first."
- Server Ward: "Only the ✕ actually closes one. Every other button makes more."

## Indictment content (summaries, plus one link)

- Proprietary lock-in: Flash is 100% proprietary, owned by one company; the web's future is open standards.
- Mac crashes: Apple says Flash is the number one reason Macs crash.
- Touchscreens: Flash was built for mice, not fingers; rollovers mean nothing on a touchscreen.
- Battery drain: Flash video decoded in software roughly halves battery life compared with hardware-decoded H.264.
- Link: "Thoughts on Flash", Steve Jobs, April 2010, via the Internet Archive copy of apple.com/hotnews/thoughts-on-flash/. The exact snapshot URL is to be checked in the slice that adds it.

## Rejected (do not revisit without new evidence)

- Any storage API (localStorage, sessionStorage, cookies): breaks DC-01.
- Canvas-rendered scenes: rejected under D-002.
- Editing the scene images: rejected under D-009 (user choice).
- A test framework or debug skip-to-vault hook: no R-ID needs it, and the constraint is no third-party libraries.
