# PLAN: Who Killed Flash (SPEC version: 0.2)

Status: passed the Package gate on 2026-12-08. See the Gate report at the end.

**How to run:** in `Websites/mist_flash/`, run `python -m http.server 8000`, then open http://localhost:8000/ in the latest Chrome and Firefox. Every done check is a manual action in both browsers at a 1280x800 window, unless it says otherwise.

| Slice  | Goal                                     | Traces                                    | Demonstrable result                                             | Done check (summary; full check in the detail block)                                                    | Size | Depends       |
| ------ | ---------------------------------------- | ----------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ---- | ------------- |
| SP-001 | Region map for all ten images            | R-026, R-031, R-033, R-035, R-037         | `?regions` outlines every rectangle on each image               | Open `/?regions`, step through all 10 images: every listed region is outlined and labelled; user approves | M    | none          |
| S-001  | Walking skeleton                         | R-005, R-016, R-026, R-027                | Foyer → any room → back; Projection Room awards keyframe 4      | Confirm Jan 2015 in Projection Room: "January 27, 2015" shows and timeline frame 4 is filled            | M    | SP-001        |
| S-002  | Intro, audio core, mute, reduced motion  | R-017, R-018, R-019, R-020, R-021         | Intro with Skip/Enter; mute and motion toggles on every screen  | Reload: intro plays silently; Skip → foyer; mute persists across rooms                                  | M    | S-001         |
| S-003  | Fail counts, hints, restart              | R-007, R-008, R-028, R-029                | Third wrong confirm in Projection Room shows its hint           | 2 wrong confirms, leave, return, 1 more: hint visible                                                   | S    | S-001         |
| S-004  | Projection Room player eras and picture  | R-035, R-036                              | Player style and picture follow the scrubber                    | Dec 2014 shows plug-in player, Jan 2015 native; returning to a month shows the same picture             | S    | S-001         |
| S-005  | Projection Room timing game              | R-024, R-025                              | PLAY/STOP game with stalls and a win message                    | Stop on Apr 2010 then Jan 2015: win message; fail count unchanged by misses                             | S    | S-003, S-004  |
| S-006  | Memo Study                               | R-001, R-007, R-029, R-030, R-032, R-039  | Start, battery, four hotspots, Legacy Plugin with fan noise     | Uncover all four before the battery empties: frame 1 filled; battery empties in 90 s / 30 s             | M    | S-002, S-003  |
| S-007  | Server Ward                              | R-006, R-007, R-021, R-037, R-038, R-039  | Start, popup stream, decoys, meter, crash                       | Close 15 via ✕ within 30 s: frame 5 filled, popups stop; else crash at 30 s, count resets               | M    | S-002, S-003  |
| S-008  | Audio Booth soundboard                   | R-002, R-003, R-034                       | Three generated sounds with on-screen cues                      | Trigger all three (muted): three cues shown, frame 3 filled                                             | M    | S-002         |
| S-009  | Simon says                               | R-023                                     | Four-pad sequence game, 1 to 5                                  | Muted, repeat to length 5 from cues: win message; a wrong pad restarts at 1                             | S    | S-008         |
| S-010  | Vector Gallery microsite                 | R-004, R-021, R-033                       | Running 2004 microsite with spring menus, trail, frame time     | Turn on "Show frame time": frame 2 filled; avg ≤ 17.5 ms on the user's machine                          | M    | S-002         |
| S-011  | Flyer                                    | R-022, R-021                              | One-button tunnel flyer in the microsite's Lab                  | Fly 30 s without touching a wall: win message; touching a wall restarts at 0                            | S    | S-010         |
| S-012  | Evidence board                           | R-031, R-013                              | Board from the foyer desk with CLUE stamps                      | Earn one clue, open the board: six aliases, one stamped; Close → foyer                                  | S    | S-001         |
| S-013  | Vault and kill switch                    | R-009, R-010, R-011, R-027                | Vault lock, switch flip, dead-plugin icons, sixth keyframe      | With 5 keyframes: flip → all non-exempt controls show the icon and do nothing; flip back → 6 frames filled | M    | S-002, S-012  |
| S-014  | Verdict                                  | R-012, R-013, R-014, R-015                | Verdict desk unmasking all six, ending on the victim file       | After flip-back, verdict lists six alias/identity pairs matching DC-02; last line is the R-015 text     | S    | S-013         |
| S-015  | Art-fix patches                          | R-013, R-031                              | Garbled text, the 2015 misplacement and the "f" marks covered   | Every `patch` region from SP-001 shows its patch at 1280x800 and 2560x1600; user approves screenshots   | S    | SP-001, S-013 |

**Sizes:** 8 M (1 session each) and 8 S (0.5 each), so 12 sessions in total. The SPEC sets no appetite or deadline.

**Notes:**
- **"Microsite is running" (R-004):** the microsite starts on entering the Vector Gallery. Nothing has to be pressed.
- **Optional games (R-021, R-022 to R-024):** they keep their movement under reduced motion, because it is game movement, not decorative motion.
- **After the verdict:** there are no controls. Reloading starts a new visit, and controls wait for a SPEC change.

## SP-001 Region map for all ten images

Builds: the region data and a viewer used to place everything. It plays no game.

**Removed after the build (2026-12-08):** the game does not need the viewer, so js/regionsView.js, its CSS, `mountStage` and the `vaultOn` region list were deleted. The viewer is still in commit 027fa14 if a new region ever needs checking.
Touches: index.html, style.css, js/stage.js, js/regions.js, js/regionsView.js
Interfaces:

- `regions` (D-009): this object is exported from js/regions.js, keyed by image id. It has one entry per image: `foyer, memo, gallery, booth, projection, server, vault, vaultOn, board, verdict`.
- **Region entry:** each image's entry is an array of `{ id, kind: 'hotspot'|'widget'|'patch', x, y, w, h, text? }`. The four numbers are percent of the image; `text` is the replacement text, for patches only.
- **Stage** (D-002): `mountStage(el)` letterboxes a 16:10 box in the window. `place(node, region)` sets left, top, width and height in percent.
- **The viewer:** `/?regions` shows the images one at a time with Prev and Next buttons. It outlines every region, labelling it `id (kind)`.
- **Regions to list, by image.** Use these ids exactly.
  - foyer: `door.memo`, `door.gallery`, `door.booth`, `door.projection`, `door.server`, `door.vault`, `desk.board` (the papers on the front desk)
  - memo: `hot.cabinet`, `hot.letter`, `hot.crt`, `hot.tape`, `toggle.plugin` (the desk console box), `widget.battery`, `widget.panel` (indictment list)
  - gallery: `widget.microsite` (the large central area over the floor and plinths, at least 50% wide)
  - booth: `widget.soundboard` (the centre mixer), `widget.simon` (the left rack area)
  - projection: `widget.player` (the whole screen), `widget.scrubber` (the painted slider track), `btn.keyframe`, `btn.play`, `btn.stop` (the painted PLAY, pause or STOP and KEYFRAME buttons)
  - server: `widget.browser` (the area above the desk where popups spawn), `widget.meter` (the gauge face), `btn.start`
  - vault and vaultOn: `switch` (the lever)
  - board: `folder.1` to `folder.6` (each suspect card), `btn.close`
  - verdict: `widget.paper` (the blank "Final verdict" sheet)
  - **Patches:** one rectangle for each patch below, on these images:
    - each "f" mark in vault and vaultOn;
    - garbled lettering that can be read at 1280x800 in memo, booth, projection, server, board and verdict;
    - the misplaced "Suspect 03: Audio Specialist" position on the board. Its patch text is a pinned tag "c. 2011".

Not in this slice: patch rendering (S-015), any scene behaviour (S-001 and later).
Done check: open `/?regions` and step through all 10 images in Chrome. Every id listed above is outlined on the correct object. The user approves one screenshot per image, and the approval is logged in the SPIKE entry.

## S-001 Walking skeleton

Builds:

- R-026: the foyer shows six door hotspots and the desk hotspot. Each of the five room doors opens its room, and clicking the art elsewhere changes nothing.
- R-027: "← Foyer" in the HUD returns from any room.
- R-016: the six-frame timeline is in the HUD on every scene. A frame is an empty ring; an earned frame is a filled black dot with its number below.
- R-005, in the Projection Room:
  - an `<input type=range>` with 96 steps (0 = Jan 2008 … 95 = Dec 2015) is placed over `widget.scrubber`, with the current month label shown above it ("Mon YYYY");
  - `btn.keyframe` confirms;
  - confirming on Jan 2015 (index 84) shows "January 27, 2015" over the player region and calls `awardKeyframe(4)`;
  - any other month shows "No switch that month." and does nothing else (fail counting comes in S-003).
- **Rooms not yet built:** they show their image plus the back button.
- **Vault door:** a no-op until S-013.

Touches: index.html, style.css, js/main.js, js/state.js, js/router.js, js/hud.js, js/content.js, js/scenes/foyer.js, js/scenes/room.js (the generic image-only room), js/scenes/projection.js
Interfaces:

- **state** (D-003):
  - `state = { keyframes:[false×6], fails:{memo:0, projection:0, server:0}, hintShown:{memo:false, projection:false, server:false}, muted:false, reducedMotion:false, switchFlipped:false }`;
  - `awardKeyframe(n)` is idempotent;
  - `onChange(fn)`.
- **router** (D-004): `show(sceneId)`. Scene ids: `intro, foyer, board, memo, gallery, booth, projection, server, vault, verdict`. A scene module exports `enter(stageEl)` and `leave()`.
- **content** (D-011): `suspects[]` holds `{n, alias, identity, room}` from DC-02.
- **Controls** (D-007): every control is a `<button>` or `<input>`.

Not in this slice:

- intro, mute and motion (S-002);
- fail counts and hints (S-003);
- player picture and eras (S-004);
- vault (S-013);
- board (S-012).

Done check:

1. Load the page: the foyer shows six empty timeline frames.
2. Click each of the five doors in turn, then "← Foyer": each room image appears, and so does the foyer.
3. Click the foyer floor: nothing changes.
4. In the Projection Room, set Dec 2014 and confirm: the message shows and frame 4 stays empty.
5. Set Jan 2015 and confirm: "January 27, 2015" shows and frame 4 is filled.
6. Go back to the foyer: frame 4 is still filled.
7. Confirm Jan 2015 again: the timeline is unchanged.

## S-002 Intro, audio core, mute, reduced motion

Builds:

- **R-017, R-018** (intro):
  - On load the intro scene plays an 8 s CSS animation on black: a fake preloader bar fills "Loading… 0–100%" (0–3 s), the title "Who Killed Flash?" scales and fades in (3–6 s), and the subtitle "A case in six keyframes" fades in (6–8 s).
  - The intro uses original wording and no logos.
  - "Skip Intro" (bottom right) is visible throughout, and selecting it shows the foyer.
  - At 8 s an "Enter" button appears, and selecting it shows the foyer.
  - Clicks elsewhere do nothing.
- **R-019:** audio.js creates the AudioContext on the first `click` anywhere, from the mouse or the keyboard (D-005). No sound is scheduled before that.
- **R-020:** a "Sound: on/off" button with `data-keep` is in the HUD and on the intro. It sets the master gain to 0 or 1 and persists across scenes.
- **R-021:** a "Motion: on/off" button with `data-keep` is in the HUD and on the intro. It toggles `.reduced-motion` on the stage (D-006). With motion off, the intro shows its final frame with no animation and "Enter" is visible at once.

Touches: js/scenes/intro.js, js/audio.js, js/hud.js, style.css, js/state.js
Interfaces:

- audio.js exports these (D-005):
  - `unlock()`: called on the first click;
  - `voice(name, opts)`: returns a handle with `stop()` for the lasting voices (fan and loop);
  - `setMuted(bool)`.
- The two setting mutators are `setMuted` and `setReducedMotion` (D-003).

Not in this slice: individual voices, which come with their rooms (S-006, S-008, S-009).
Done check:

1. Reload: the intro animation plays, and pressing nothing produces no sound.
2. Reload and click "Skip Intro": the foyer appears.
3. Reload and wait: "Enter" appears at 8 s, and selecting it shows the foyer.
4. Turn Sound off, enter a room, return: it still reads "Sound: off".
5. Turn Motion off and reload, then turn Motion off on the intro: the intro shows statically with "Enter".

## S-003 Fail counts, hints, restart

Builds:

- **R-008, R-028:** `addFail(room)` increments the count. When the count reaches 3, `hintShown[room]` becomes true. While `hintShown` is true for the current room, the HUD shows "Hint: {content.hints[room]}" for the rest of the visit.
- **R-007:** in the Projection Room, a wrong confirm calls `addFail('projection')` and resets the scrubber to Jan 2008.
- **R-029:** the generic rule (D-004) is that `enter()` rebuilds the room from its initial state.

Touches: js/state.js, js/hud.js, js/content.js (hints from DESIGN "Hints"), js/scenes/projection.js
Interfaces: `addFail(room)` (D-003); `hints = {memo, projection, server}` (D-011).
Not in this slice: the memo and server fails (S-006, S-007).
Done check:

1. In the Projection Room, confirm 2 wrong months: no hint is shown, and the scrubber returns to Jan 2008 each time.
2. Leave and return, then confirm 1 wrong month: the Projection hint is visible.
3. Leave and return: the hint is still visible.

## S-004 Projection Room player eras and picture

Builds:

- R-035: the player is placed over `widget.player`.
  - For an index below 84, it shows the plug-in style: a grey window frame titled "Plugin Player 9", a toolbar with File, View and Help, a spinning-dots overlay at the top left of the picture, and a chunky grey control bar.
  - For index 84 or above, it shows the native style: a frameless picture and a slim dark control bar with play, a progress line and a volume icon.
  - All of this is drawn with HTML and CSS; there are no logos.
- R-036: a `<canvas>` picture is drawn from the month index i alone, so the same i always gives the same picture.
  - It shows a rainy-street silhouette with a ball whose x is `((i*37) % 96)/96` of the width and whose y follows `abs(sin(i*0.6))`.
  - The caption reads "Frame {i+1}".

Touches: js/scenes/projection.js, style.css
Interfaces: `drawFrame(ctx, i)` is a pure function (R-036).
Not in this slice: the timing game (S-005).
Done check:

1. Set Dec 2014: the plug-in style player shows.
2. Set Jan 2015: the native style player shows and the picture is different.
3. Set Jun 2009, then Jul 2009, then Jun 2009 again: the picture changes, then matches the first Jun 2009 picture.

## S-005 Projection Room timing game

Builds: R-024 and R-025. "PLAY" (`btn.play`) starts the timing game.

- **Movement:** the playhead moves 1 month every 120 ms, wrapping from Dec 2015 to Jan 2008.
- **Stalls:** after every 3.0 s of movement it stalls for 1.2 s.
- **Stop:** "STOP" (`btn.stop`) stops the playhead on the current month.
  - Stage 1 needs Apr 2010 (index 27). Success shows "April 2010: the letter. Now find the end." and starts stage 2.
  - Stage 2 needs Jan 2015 (index 84). Success shows "Timing game won!"
  - Stopping on any other month shows "Missed. Back to April 2010." and restarts at stage 1. It never calls `addFail`.
- **Scrubber:** it is disabled while the game runs. It does not award keyframe 4: only confirm does.

Touches: js/scenes/projection.js
Interfaces: R-025 means the game never calls `addFail` (D-003).
Not in this slice: nothing related.
Done check:

1. Play and stop on a wrong month 3 times: no hint appears (the fail count is unchanged).
2. Wait 10 s with no input: the playhead visibly holds for about 1 s at least once.
3. Stop on Apr 2010, then on Jan 2015: "Timing game won!" shows.

## S-006 Memo Study

Builds:

- **R-039:** a "Start" button sits on `widget.panel`. Before Start, the hotspots and the battery are inert and the battery reads 100%.
- **R-030** (battery on `widget.battery`, D-010): it drains at 100/90 % per s with the plugin off and 100/30 % per s with it on, using the current rate each frame.
- **R-001** (four unmarked hotspots):

  | Hotspot | Indictment | Needs plugin on |
  |---|---|---|
  | `hot.cabinet` | proprietary lock-in | no |
  | `hot.letter` | touchscreens | no |
  | `hot.crt` | Mac crashes | yes |
  | `hot.tape` | battery drain | yes |

  - Selecting `hot.crt` or `hot.tape` with the plugin off shows "Plugin required."
  - An uncovered indictment fills its slot in `widget.panel` with its summary from content.js. The panel has four slots, shown as "■■■■■" until uncovered.
  - When all four are uncovered with charge left, call `awardKeyframe(1)` and stop the battery.
- **Panel link:** the panel also has the link "Read the original letter (2010)" to `content.letterUrl`, opening a new tab with `rel="noopener"`. Check the Internet Archive URL resolves before finishing the slice.
- **R-032** (`toggle.plugin` is a button, `aria-pressed`): it works whether or not Start was pressed.
  - Fan voice: white noise → lowpass at 800 Hz → gain ramping linearly from 0 to 0.4 over 5 s.
  - Turning the plugin off or leaving the room stops the fan.
- **R-007** (battery reaches 0 before all four):
  - show "Battery dead." for 2 s;
  - `addFail('memo')`;
  - reset to the pre-Start state: all slots covered, battery 100%, plugin off.
- **R-029:** `enter()` always starts in the pre-Start state.

Touches: js/scenes/memo.js, js/audio.js (fan voice), js/content.js (indictments, letterUrl)
Interfaces: `indictments[]` holds `{key, summary}` (D-011); `voice('fan')` (D-005); `addFail('memo')` and `awardKeyframe(1)` (D-003).
Not in this slice: an optional Memo game (there is none; see SPEC assumptions).
Done check:

1. Enter and wait 10 s without Start: the battery reads 100%.
2. Start and leave it alone: the battery empties at 90 s ±1 s.
3. Start with the plugin on: it empties at 30 s ±1 s.
4. With sound on, turn the plugin on: the fan rises over 5 s and stops when the plugin is turned off.
5. Uncover 2, leave, return: all 4 are covered.
6. Uncover all 4 before the battery empties: frame 1 is filled.
7. Fail 3 times: the Memo hint shows.

## S-007 Server Ward

Builds:

- **R-039:** `btn.start` begins. Before Start there are no popups and the meter is full.
- **R-037:** the meter over `widget.meter` falls linearly from 100% to 0 over 30 s (D-010). It is a needle at -120° to +120°, with a patch hiding the painted needle.
- **R-038:**
  - A popup spawns at t = 0 and then every 0.8 s, at a random position fully inside `widget.browser`.
  - Each popup has the title "Critical update required", one line of text chosen from 4 in content.js, and three buttons:
    - "Install now" removes this popup and spawns 2 immediately;
    - "Remind me later" removes it and respawns it after 3 s;
    - a small ✕ removes it and adds 1 to the closed count, shown as "Closed: n/15".
  - Popups get a 150 ms scale-in, which is skipped under `.reduced-motion` (R-021).
- **R-006 win:** at the 15th ✕ close, call `awardKeyframe(5)`, stop the spawning and the meter, and clear the remaining popups.
- **R-007 fail:** when the meter reaches 0:
  - stop the spawning;
  - show a crash screen over `widget.browser` reading "The browser has stopped responding." with a "Restart browser" button;
  - `addFail('server')`;
  - the restart returns to the pre-Start state with the count at 0.

Touches: js/scenes/server.js, js/content.js (popup lines), style.css
Interfaces: `addFail('server')` and `awardKeyframe(5)` (D-003).
Not in this slice: nothing related.
Done check:

1. Enter without Start for 5 s: no popups appear.
2. Start, close nothing for 10 s: at least 10 popups have appeared and the meter reads about 67%.
3. Wait until 30 s: the crash screen shows and no new popups appear.
4. Restart: the count reads 0/15.
5. Click "Install now" once: the popup count rises by 1 net.
6. Close 15 with ✕ before 30 s: frame 5 is filled and popups stop.
7. Turn Motion off: popups appear without the scale-in.

## S-008 Audio Booth soundboard

Builds: R-034 and R-002. Three pads sit over `widget.soundboard`:

- "Sci-fi Click": a square wave sweeping from 1200 Hz to 200 Hz over 60 ms.
- "Whoosh": white noise → bandpass sweeping from 300 Hz to 3000 Hz over 600 ms, with a gain envelope.
- "Techno Loop": a toggle.
  - It plays a 120 BPM 2-bar loop: a kick (sine sweeping from 150 Hz to 40 Hz in 120 ms) on every beat, a hat (noise → highpass at 8 kHz, 30 ms) on off-beats, and a saw bass playing A1 then C2 on beats 1 and 3.
  - It is scheduled with lookahead.
  - Selecting it again stops it, and so does leaving the room.
  - Starting it counts as triggering it.

Each pad also shows a caption cue (R-003):

- the cue shows in a caption strip under the pads for 1.5 s: "♪ Sci-fi click", "♪ Whoosh" or "♪ Techno loop: playing";
- the loop cue stays visible while the loop plays;
- the cues are shown even when muted.

The keyframe:

- the booth tracks which pads have been triggered;
- when all 3 have been triggered at least once in the current room visit, call `awardKeyframe(3)`.

Touches: js/scenes/booth.js, js/audio.js (click, whoosh and loop voices)
Interfaces: `voice('click'|'whoosh'|'loop')` (D-005); `awardKeyframe(3)` (D-003).
Not in this slice: Simon (S-009).
Done check:

1. With sound on, trigger each pad: three distinct sounds play.
2. Trigger the loop again: it stops. Start it and leave the room: it stops.
3. Muted, trigger Click and then Click again: frame 3 stays empty and the cues are visible.
4. Trigger Whoosh and the Loop: frame 3 is filled.

## S-009 Simon says

Builds: R-023. A "Simon" panel over `widget.simon` has a Start button and four pads.

- **Pads:** Red 262 Hz, Blue 330 Hz, Yellow 392 Hz, Green 523 Hz. Each tone is a sine wave lasting 400 ms with 200 ms gaps.
- **Cues:** a pad's cue is its flash plus its name in large text, visible when muted.
- **Rounds:** each round appends one random pad and plays the sequence. The player repeats it.
- **Win:** after a correct repeat of length 5, show "Simon says: you win!"
- **Wrong pad:** shows "Wrong. Back to one." and restarts with a new sequence of length 1. It never calls `addFail`.

Touches: js/scenes/booth.js, js/audio.js (`voice('tone', {hz})`)
Interfaces: `voice('tone', {hz})` (D-005).
Not in this slice: nothing related.
Done check:

1. Muted, complete length 5 from the visual cues: the win message shows.
2. Press a wrong pad at length 3: the game restarts at length 1.

## S-010 Vector Gallery microsite

Builds: R-033 and R-004.

- **The microsite:** on entering the gallery, a microsite titled "Neon Vector Studio '04" runs over `widget.microsite`. It is styled after 2004 sites: a dark background, neon gradients, pixel-style system font and a fixed 4:3 panel.
- **Menu:** Home, Lab and Options. Opening a menu runs a CSS spring of scaleY 0 → 1.12 → 0.96 → 1 over 450 ms. Under `.reduced-motion` the menu appears at scale 1 with no keyframes.
- **Buttons:** on hover a button changes shape: border-radius goes from 4px to 50% and the button skews by -8deg. With motion on this is a 200 ms transition; with motion off it changes instantly.
- **Particle trail:** a `<canvas>` over the microsite. Each pointermove spawns 2 particles that fade over 600 ms. It is skipped under `.reduced-motion`.
- **Options toggles:** "High quality", "Loop intro" and "Show frame time".
  - The first two only change their own checkbox state.
  - "Show frame time" displays "Frame: xx.x ms", averaged over the last 30 rAF deltas, at the top right.
  - Turning "Show frame time" on calls `awardKeyframe(2)`.
- **Loop:** one rAF loop for the microsite (D-010), cancelled in `leave()`.
- **As built:** the panel text is monospace at the browser's default sizes, and its buttons use the browser's default button font.

Touches: js/scenes/gallery.js, style.css
Interfaces: `awardKeyframe(2)` (D-003).
Not in this slice: the flyer (S-011). Lab shows an empty panel with the "Flyer" title until then.
Done check:

1. Toggle "High quality" and "Loop intro": frame 2 stays empty.
2. Turn on "Show frame time": frame 2 is filled.
3. Move the pointer continuously for 10 s with the display on: the average stays at or below 17.5 ms on the user's machine in Chrome and Firefox (constraint: 60 fps).
4. Turn Motion off: no trail and no overshoot, but buttons still change shape.

## S-011 Flyer

Builds: R-022. In Lab, the "Start flight" button runs a canvas tunnel flyer.

- **Controls:** holding Space or the mouse button thrusts up at 1400 px/s²; gravity pulls down at 900 px/s².
- **Ship:** a circle with an 8 px radius at 25% of the canvas width.
- **Tunnel:** it scrolls at 180 px/s. Its gap is 40% of the height, and the gap centre follows a sum of two sines.
- **Timer:** shown as "t: xx.x s".
- **Wall touch:** the flight restarts at once with t = 0 and shows no win message.
- **Win:** at t ≥ 30 s, show "Flight complete: 30 seconds!" and stop.
- **Reduced motion:** the movement continues.

Touches: js/scenes/gallery.js
Interfaces: the flight timer integrates the real elapsed time (D-010). It runs inside the gallery's single rAF loop and is cancelled in `leave()` (D-004).
Not in this slice: nothing related.
Done check:

1. Touch a wall at about 5 s: the timer restarts at 0.0 and no win shows.
2. Survive to 30 s: the win message shows.

## S-012 Evidence board

Builds:

- **R-031:** `desk.board` in the foyer opens the board scene (image 09).
  - The six aliases are read from the art.
  - Each earned suspect n gets a red HTML stamp "CLUE ✓" over `folder.n`.
  - `btn.close` ("Close board") returns to the foyer.
- **R-013:** the board scene does not import `identity`.

Touches: js/scenes/board.js, js/scenes/foyer.js
Interfaces: reads `state.keyframes` (D-003) and `suspects[].alias` (D-011).
Not in this slice: art patches (S-015).
Done check:

1. With keyframe 4 earned, open the board: six aliases are visible and only folder 4 is stamped.
2. Close the board: the foyer shows.

## S-013 Vault and kill switch

Builds:

- **R-009:** with fewer than 5 of keyframes 1–5 earned, `door.vault` shows "The vault is sealed. Keyframes: n/5." in the foyer for 2.5 s. With all five, it shows the vault scene (image 07).
- **R-010** (`switch` is a button with `data-keep`):
  - Flipping it sets `switchFlipped`, swaps the image to 08 and adds `.killed` to the root (D-007).
  - Every button or input without `data-keep` has its contents hidden and the dead-plugin icon (D-008) centred, about 48 px or the control's size.
  - A capture-phase listener cancels pointerdown, click and keydown aimed at those controls. Tab is let through, so keyboard focus can move on.
  - The exempt controls are the switch, Sound and Motion.
- **R-011:** flipping the switch back:
  - clears `.killed`;
  - shows image 07;
  - calls `awardKeyframe(6)`;
  - after 1.5 s, shows the verdict (S-014; until then, stay).
- **R-027:** while the switch is flipped, "← Foyer" is killed like any other control.
- **D-008 icon:** an inline SVG `<symbol id="dead-plugin">`, original. It is a rounded grey tile with a two-prong plug pulled from a socket and a jagged crack across the tile.

Touches: index.html (the symbol), style.css (`.killed`), js/scenes/vault.js, js/killswitch.js, js/scenes/foyer.js
Interfaces: `setSwitch(bool)` (D-003); the `data-keep` attribute (D-007).
Not in this slice: the verdict content (S-014) and the "f" patches (S-015).
Done check:

1. With 4 keyframes, select the vault: the sealed message shows and the foyer stays.
2. With 5, the vault opens. "← Foyer" works with the switch not flipped.
3. Flip: every other control shows the icon, and clicking icons, including "← Foyer", does nothing. Sound and Motion still work.
4. Flip back: the controls return and 6 frames are filled.
5. Before flipping, only 5 frames are filled.

## S-014 Verdict

Builds:

- **R-012, R-014, R-015:** the verdict scene (image 10) has HTML over `widget.paper`.
  - The heading is "Final verdict: all six are responsible."
  - Then six lines: "Suspect 0n · {alias}: {identity}", taken from `suspects`.
  - The last story text is "Born FutureSplash. Raised by Macromedia. Died in Adobe's care."
  - There is no back button, and Sound and Motion remain.
- **Showing the verdict:** only `router.show('verdict')` does this, and it is called only from S-013's flip-back.
- **R-013:** the verdict scene is the only importer of `identity` (D-011).

Touches: js/scenes/verdict.js, js/router.js
Interfaces: `suspects[].identity` (DC-02, D-011).
Not in this slice: after-verdict controls (open question, needs a SPEC change).
Done check:

1. Complete the vault flip-back: the verdict shows six pairs exactly matching DC-02, ending with the R-015 line.
2. Search the served js/ for `identity`: only content.js and verdict.js contain it.
3. Before the sixth keyframe, no scene shows any identity text.

## S-015 Art-fix patches

Builds: D-009 and Q-D. Every `patch` region from SP-001 is rendered:

- **Text patches:** an HTML label with the region's `text`, a background colour sampled to match the surface (a CSS colour noted in regions.js), and a system font.
- **"f" mark patches:** the dead-plugin symbol on a matching metal-grey disc in vault and vaultOn.
- **Board patch:** the "c. 2011" tag on the board's Audio Specialist card.

Patches are non-interactive (`pointer-events: none`) and stay under the hotspots.
Touches: js/stage.js (patch rendering), js/regions.js (colours)
Interfaces: `regions` (D-009).
Not in this slice: new regions. A new region means re-running SP-001's approval.
Done check:

1. At 1280x800 and at 2560x1600 (browser zoom set so the stage is full size), every patch covers its garbled area in all ten scenes.
2. The vault shows no "f" mark, in either state.
3. The user approves one screenshot per patched scene.

## Gate report (2026-12-08)

1. pass: all 39 active R-IDs appear in the slice table (checked R-001 to R-039 by grep).
2. pass: every slice traces to at least one R-ID.
3. pass: D-001 to D-012 are all Basis ACTUAL, and each has traces.
4. pass: the four design-blocking questions are settled (Q-A, Q-B and Q-C answered; Q-D becomes D-009 plus spike SP-001). The Memo and Server mechanics were answered on 2026-12-08.
5. pass: all 20 SPEC constraints are copied word for word into the AGENTS.md Project constraints section.
6. pass: there are no L slices (8 M, 8 S).
7. na: the project is greenfield, so there is nothing to delete and no invariants.
8. pass: docs/ENGINEERING_LOG.md is opened, with L-001 to L-012 (D-001 to D-012) and L-013 (the plan baseline).
9. fixed: S-011's Interfaces read "none shared". It now names D-010 and D-004.

Summary: The plan is 16 slices of about 12 sessions:
- the region-map spike;
- a walking skeleton through the Projection Room;
- the shared systems (intro, audio, mute, motion, fails and hints);
- one or more slices per room, then the board, the vault and kill switch, the verdict, and the art patches.

The design is one static page of native ES modules with an in-memory visit state, synthesized Web Audio, HTML overlays on the scene images, and a kill switch made of one CSS class and one event guard.

Deferred:
- after-verdict "New game" and "Exit" controls, which need the requirements stage in change mode, since reloading already starts a new visit;
- the static host choice.

SPEC.md is unchanged at v0.1. Its open question on the verdict was answered by the user, but only change mode can record that answer.
