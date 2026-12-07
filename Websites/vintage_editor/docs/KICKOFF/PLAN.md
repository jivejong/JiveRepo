# PLAN: Retro Notepad (SPEC version: 0.3)

All paths are relative to `Websites/vintage_editor/`.
**Serve** means: run `python -m http.server 8000` in that folder and open `http://localhost:8000`.
**Desktop** means Chrome and Firefox on Windows. **Four targets** means desktop plus Safari on iPhone and Chrome on Android.
**Phone over LAN** means opening `http://<PC address>:8000` on the phone while serving.

Each slice spans several sessions. Work its steps in order and tick a step's box only when its check passes; the ticks and the log are the state between sessions.

| Slice | Goal                                 | Traces                                                          | Demonstrable result                            | Done check                                                                        | Size    | Depends                       |
| ----- | ------------------------------------ | --------------------------------------------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------- | ------- | ----------------------------- |
| S-001 | Spikes                               | R-011, R-022, R-017, R-023, R-034, R-029, R-030, R-049 to R-057 | Two throwaway pages and a font table           | SP-001, SP-002 and SP-003 each meet their exit in DESIGN.md                       | L (3)   | none                          |
| S-002 | Unskinned editor                     | R-001 to R-027                                                  | A working plain-text editor                    | `node --test` passes; every step check passes                                     | L (6.5) | S-001                         |
| S-003 | Skin system with IBM 5150 and C64    | R-026, R-028 to R-046                                           | Two complete skins with cursor, boot and sound | `node --test` passes; the user accepts both skins against their sheets            | L (5.5) | S-002                         |
| S-004 | The other nine skins                 | R-049 to R-057                                                  | Eleven skins selectable                        | `node --test` passes; no change under `js/` or `css/`; the user accepts each skin | L (6)   | S-003                         |
| S-005 | Offline, install, publish (**held**) | R-047, R-048                                                    | Installable app on a live site                 | `docs/CHECKS.md` shows pass for every requirement on four targets                 | L (2.5) | S-004 and the user's go-ahead |

Notes:

- Total 23.5 sessions (estimates in brackets). The SPEC sets no time limit.
- Slices are larger than one session by user instruction of 2026-12-06.
- S-005 does not start until the user says so.
- Until S-005, phones use plain HTTP, which has no clipboard, service worker or write-back pickers; those are checked in S-005.
- Skin text is a fixed 16 px on every screen (accepted 2026-12-06).
- If the browser console says a module was served as `text/plain`, stop and report it.
- The user performs every phone check and every git command.

## S-001 Spikes

Builds: the exits of DESIGN SP-001, SP-002 and SP-003. Record each result in its DESIGN.md Result line and as a SPIKE log entry.
Touches: `spikes/` (throwaway), `docs/skins/fonts.md`.
Interfaces:

- SP-001 page: textarea and buttons Insert, Delete, Replace All, Undo, Load 1 MB, using `document.execCommand` with `insertText`, `delete` and `undo` on the focused textarea (D-002).
- Replace All selects from the first match to the last and inserts the rewritten span in one call (R-022).
- Buttons call `preventDefault` on `pointerdown` so the textarea keeps focus; if a target loses the selection, try `mousedown`. Record the method that worked, pass or fail per target, and the 1 MB time (D-002).
- SP-002 page: a hidden mirror copies the textarea's font, size, line height, letter spacing, tab size, padding, width, white-space, overflow-wrap and text-transform, holds the text up to the caret, then a marker span (D-003).
- SP-002 controls toggle wrap, uppercase display and a proportional font (Georgia), load 1 MB, and scroll a given character index into view (R-017, R-034).
- Record the update time per keystroke at 1 MB. Also try mirroring only the current line plus a cached offset, record its time, and ask the user which to keep (D-003).
- SP-003 table, one row per machine: font name, download address, license name, license text address, redistribution allowed, or "none found" (R-029, R-030, R-049 to R-057).

Steps:

- [x] 1.1 SP-001 on four targets (phones over LAN).
- [x] 1.2 SP-002 on four targets.
- [x] 1.3 SP-003 table.

Not in this slice: any app code (S-002); downloading fonts (S-003, S-004). If SP-001 or SP-002 fails, stop: D-002 or D-003 must be redesigned first.

## S-002 Unskinned editor

Builds: R-001 to R-027 exactly as their criteria state.
Touches: page, commands, editor, document, files, text logic, dialogs, storage, caret locator, print.
Not in this slice: skins, cursor, boot, sound (S-003); service worker, manifest (S-005); status bar, line numbers, regular expressions, whole-word search, extra shortcuts (not requested).

### Step 2.1 Walking skeleton (R-004, R-005, R-007, R-026)

- [x] Check: `node --test` passes; desktop: Open, edit, Save downloads the edit; New empties the page.

Interfaces:

- Files: `index.html`, `css/base.css`, `js/main.js` (wiring), `js/menu.js`, `js/editor.js`, `js/files.js`, `js/commands/file.js`, `package.json` containing only `private: true` and `type: module`, `license` (same MIT text as `../vintage_bbs/license`), `tests/limits.test.js` (D-008).
- Page elements: `#menubar`, `#bezel` containing `#screen` containing `textarea#text` (D-001).
- Command object: `{ id, menu: 'File'|'Edit'|'Search'|'View', label, shortcut: string|null, checked?: () => boolean, run: () => void|Promise }`. Each `js/commands/*.js` exports `commands(context)` returning an array (R-026).
- Menus are built only from these commands, and menu controls keep textarea focus using the method SP-001 recorded (R-026, D-002).
- `createEditor(textarea)` returns `{ getText(), setText(text), focus(), onInput(fn) }` (D-002).
- `openFile()` resolves `{ name, handle: null, bytes: Uint8Array }` or `null` on cancel, using a file input. `download(name, text)` (D-004).
- Decode with a plain `new TextDecoder()` until step 2.2 (R-005).
- All addresses are relative (D-008).
- `tests/limits.test.js` fails if any `.js`, `.css`, `.html` or `.webmanifest` file outside `docs/`, `spikes/` and `fonts/` exceeds 300 lines (R-004; SPEC constraint).

### Step 2.2 Document rules and safety prompts (R-001, R-002, R-005, R-009)

- [x] Check: `node --test` passes; New on unsaved text asks first; a saved CRLF file gives two equal numbers from `python -c "d=open(r'<saved file>','rb').read(); print(d.count(b'\r\n'), d.count(b'\n'))"`.

Interfaces:

- `js/text.js`, no page access: `decodeUtf8(bytes)` returns a string, or `null` if not valid UTF-8 or containing U+0000; use `TextDecoder` with `fatal: true` (R-005).
- `detectEol(text)` returns the first of CRLF or LF found, else LF; `toEditorText(text)` turns CRLF and CR into LF; `toFileText(text, eol)` (R-009, DC-01).
- `js/document.js` state `{ name: string|null, handle, eol, dirty: boolean, restored: boolean }` with `newDocument()`, `loadDocument(fields)`, `markDirty()`, `markSaved(fields)`, `onChange(fn)` (R-001, DC-01).
- Any input event marks dirty. New, Open and a completed save clear it; if text changed during a save, it stays dirty (R-001).
- `js/dialogs.js`, using `dialog` elements: `confirm(message, okLabel)` resolves boolean, `alert(message)`, `prompt(label, initial)` resolves string or `null` (D-006).
- Open confirms first, then calls the file chooser from the confirm button's click chain (D-006).
- `beforeunload` calls `preventDefault` only while dirty (R-002).
- `tests/text.test.js` covers invalid bytes, both line endings and mixed endings (R-009).

### Step 2.3 Write-back saving and Save As (R-006, R-007, R-008)

- [x] Check: Chrome: Save changes the opened file on disk; Firefox: Save As asks a name and downloads it; a 1,000,000-byte file made outside the repository with `python -c "open('big.txt','wb').write((b'x'*99+b'\n')*10000)"` opens, edits and saves.

Interfaces:

- `canWriteBack()` is true when `showOpenFilePicker` and `showSaveFilePicker` both exist (D-004).
- `openFile()` uses the picker when available and returns its handle (D-004).
- `saveToHandle(handle, text)` throws on failure; `pickAndSave(suggestedName, text)` resolves `{ name, handle }` or `null`. A cancelled picker (`AbortError`) is not an error (D-004).
- Save: a write-back browser with a handle writes it, and without one behaves as Save As. A download browser downloads under the current name or `untitled.txt` (R-006, R-007).
- Save As: a write-back browser uses the save picker; a download browser uses `dialogs.prompt`, then downloads and keeps that name (R-008).
- If `restored` is true, Save behaves as Save As until one save succeeds (R-003).
- A failed or refused write shows a message and leaves the document dirty (R-006).

### Step 2.4 Recovery copy (R-003)

- [x] Check: type, wait 5 seconds, end the browser from Task Manager, reopen: Restore returns the text; Discard then reload shows no offer.

Interfaces:

- `js/storage.js` keys: `retro-notepad:recovery` as `{ v: 1, text, name, eol, owner }`; `retro-notepad:prefs` as `{ skin, muted }` (D-005, DC-02, DC-03).
- While dirty, write at most 2 seconds after a change, on a throttle that continuous typing cannot postpone; also write on `pagehide` and when the page becomes hidden (R-003).
- `owner` is a random id per page load. Saving, New or Open removes the copy only if this page owns it (DC-02).
- At launch, if a copy exists, a dialog offers Restore or Discard and ignores Escape. Restore loads it with `handle: null`, `dirty: true`, `restored: true` and takes ownership; Discard removes it (R-003).
- A failed write shows one message per session (DC-02).

### Step 2.5 Edit commands (R-011 to R-016)

- [x] Check: desktop: each Edit menu item behaves as its criteria state.

Interfaces:

- `js/commands/edit.js` (R-011 to R-016).
- Editor adds `getSelection()` returning `{ start, end, text }`, `select(start, end)`, `replaceRange(start, end, text)`, `undo()`, built on the method SP-001 proved (D-002).
- Cut and Copy use `navigator.clipboard.writeText`; Paste uses `readText` and passes the result through `toEditorText` before inserting (R-012, R-013, R-014).
- If the clipboard is unavailable or refuses, show: "Use the keyboard or long-press to cut, copy or paste." (R-014).
- Delete `spikes/sp-001/` (D-002).

### Step 2.6 Find and Replace (R-017 to R-022)

- [x] Check: `node --test` passes; a match far below the screen is selected and visible; one Undo reverses a three-match Replace All.

Interfaces:

- `findNext(text, query, from, matchCase)` returns `{ start, end }` or `null`, wrapping to the start; build a `RegExp` from the escaped query with flags `gu`, adding `i` when not matching case (R-017, R-019).
- `replaceSpan(text, query, replacement, matchCase)` returns `{ start, end, text, count }` covering first to last match, or `null`; `$` in the replacement has no special meaning (R-021).
- `js/find.js` runs a non-modal `dialog#find` with find field, match-case box, Find Next and Close; Replace adds a replacement field, Replace and Replace All (D-006).
- Search starts at the selection end. After a match, focus returns to the textarea with the match selected (R-017).
- Find Next with no earlier query opens the panel (R-018).
- Replace: if the selection is a match, replace it; otherwise select the next match and change nothing (R-020).
- Replace All makes one `replaceRange` call (R-022, D-002).
- `js/caret.js`: `createCaretLocator(textarea)` returns `{ locate(index) -> { x, y, height }, reveal(index) }`, using the method SP-002 recorded (D-003).
- `js/commands/search.js` (R-017 to R-021).

### Step 2.7 Go To, Time/Date, Word Wrap (R-023, R-024, R-025)

- [x] Check: going to 500 in a 100-line file lands on line 100; Time/Date inserts; wrap off scrolls sideways.

Interfaces:

- `parseLineNumber(input)` returns a positive integer or `null`; `lineStart(text, n)` clamps to the last line (R-023).
- Go To uses `dialogs.prompt`, moves the cursor, then `reveal` (R-023, D-003).
- Time/Date inserts `new Date().toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })` (R-024).
- Word Wrap in `js/commands/view.js` toggles the textarea `wrap` attribute between `soft` and `off` with matching `white-space`; it starts on and is not remembered (R-025).

### Step 2.8 Print and shortcuts (R-010, R-027)

- [x] Check: print preview is dark on white with all lines present; Ctrl+S runs the editor's Save; iPhone over LAN: every command so far except Cut, Copy and Paste runs by touch.

Interfaces:

- `pre#print` is filled with the document text on `beforeprint`; the Print command calls `window.print()` (R-010).
- `css/print.css` shows only `pre#print`: black on white, wrapping long lines, no skin font or case change (R-010).
- One `keydown` handler matches each command's `shortcut` and calls `preventDefault`: Ctrl+S, Ctrl+O, Ctrl+F, F3, Ctrl+H, Ctrl+G (R-027).
- Menus show each shortcut beside its item (R-027).

## S-003 Skin system with IBM 5150 and C64

Builds: R-028 to R-046, and the skin and mute commands of R-026.
Touches: skins, cursor, boot, sound, storage, commands, caret locator.
Not in this slice: the other nine skins (S-004); service worker (S-005); volume control, boot sounds, mouse pointers (not requested).

### Step 3.1 Reference sheets (R-029, R-030)

- [x] Check: `docs/skins/ibm5150.md` and `docs/skins/c64.md` have every field with a source link, and the user has recorded approval.

Interfaces:

- Fields: screen, text, border and cursor colors; font (from `docs/skins/fonts.md`); columns; uppercase display; cursor shape, blink time, label; bezel description; boot text with timings (total at most 3000 ms) and any image; click settings; source links (D-001, R-040).
- Each value cites an emulator or photo link; no image is copied into the repository (R-029, R-030).
- The sheet ends with "Approved by user: <date>", written only on the user's instruction (R-029, R-030).

### Step 3.2 Skin system with IBM 5150 (R-029, R-031, R-033, R-035, R-036)

- [x] Check: desktop: 80 characters fill one row and the 81st wraps; stored prefs naming an unknown skin give IBM; with `uppercase: true` set temporarily, typed `Hello` shows capitals and saves as `Hello`.

Interfaces:

- `skins/registry.js` exports `SKINS` (ids in menu order) and `DEFAULT_SKIN = 'ibm5150'` (D-001).
- `skins/<id>/skin.js` default export: `{ id, name, columns: number|null, uppercase: boolean, cursor: { shape: 'block'|'underline'|'bar', blinkMs, label: string|null }, boot: { durationMs, image: string|null, lines: [{ text, atMs }] }, click: { kind: 'noise'|'tone', wave: 'square'|'sine'|'triangle'|null, frequencyHz, durationMs, gain } }`, filled from the approved sheet (D-001).
- `skins/<id>/skin.css`: every selector starts `[data-skin="<id>"]`; sets `--screen-bg`, `--screen-fg`, `--border-bg`, `--cursor-color`, `--font`; styles `#bezel` (D-001).
- `js/skins.js`: `loadSkins()` imports each listed skin and links its stylesheet; `applySkin(id)` sets `data-skin` on the root element and returns the skin; an unknown id gives the default (R-031).
- At launch `js/main.js` calls `applySkin` with `prefs.skin` (R-031, DC-03).
- Text is 16 px. Textarea width is `columns` ch plus the measured scrollbar width, capped at the screen width; `columns: null` uses the full width (R-033, R-035).
- `uppercase` applies `text-transform` only (R-036).
- Font files go in `fonts/<font>/` with their license file (R-029).

### Step 3.3 C64 and switching (R-028, R-030, R-032, R-041)

- [x] Check: switching with unsaved text keeps text, cursor and unsaved state; reload keeps C64.

Interfaces:

- `skins/c64/` in the step 3.2 shape; `c64` added to `SKINS` (D-001).
- View menu lists one command `skin:<id>` per registry entry, `checked` on the active one (R-028).
- `chooseSkin(id)`: no-op if already active; otherwise keep selection and scroll, apply, restore them, save `prefs.skin`, notify `onChange(fn)` listeners (R-032, R-041, DC-03).
- The textarea element is never recreated or reassigned a value (R-041).

### Step 3.4 Machine cursor (R-034)

- [x] Check: the cursor sits at the insertion point after typing, clicking, scrolling and switching, including in the 1,000,000-byte file.

Interfaces:

- `js/cursor.js` places `#cursor` inside `#screen` from `locate(selectionEnd)`, shaped and blinking per `skin.cursor`, showing `label` if set (D-003, D-001).
- The native caret is transparent; the drawn cursor is hidden when text is selected or the textarea lacks focus (R-034).
- Update on input, selection change, scroll, resize, wrap toggle, skin change and font load (R-034).
- Delete `spikes/sp-002/` (D-003).

### Step 3.5 Boot screens (R-037 to R-040, R-042)

- [x] Check: a key skips the boot and is not typed; an untouched boot ends within 3 seconds; with reduced motion on, nothing animates.

Interfaces:

- `js/boot.js`: `showBoot(skin)` returns a promise, drawing `skin.boot` in `#boot` over the page (D-001).
- Called at launch before the recovery offer, and on every skin change (R-037, R-038).
- Ends after `min(durationMs, 3000)`, or on `keydown` (captured, `preventDefault`) or `click`; the textarea is blurred during boot and focused after, selection unchanged (R-039, R-040, R-041).
- With `prefers-reduced-motion: reduce`, all lines and the image appear at once, with no blinking (R-042).

### Step 3.6 Key clicks and mute (R-043 to R-046)

- [x] Check: silent before input; C64 and IBM sound different; mute survives reload; iPhone over LAN: typing clicks and 80-column text needs no sideways scrolling; the user accepts both skins against their sheets.

Interfaces:

- `js/sound.js` plays `skin.click` once per textarea `input` event: `noise` is white noise through a band-pass at `frequencyHz`, `tone` is an oscillator of `wave`; both decay over `durationMs` at `gain` (R-043, D-001).
- The audio context is created and resumed only inside the first `pointerup` or `keydown` (R-046).
- View command `mute`, `checked` when muted, saved as `prefs.muted`, default false (R-044, R-045, DC-03).

## S-004 The other nine skins

Builds: R-049 to R-057.
Touches: skins only.
Interfaces:

- Each skin is `docs/skins/<id>.md` (step 3.1 fields) plus `skins/<id>/` (step 3.2 shape), its font, and its id in `SKINS` (D-001).
- Ids: `vic20`, `amiga`, `apple2e`, `atari400`, `zx81`, `trs80coco`, `adam`, `bbcmicro`, `mac1984` (R-049 to R-057).
- Graphical boot screens are original SVG artwork named in `boot.image`; no vendor artwork is traced or copied (R-050, R-057).
- A letter shown inside the ZX81 cursor comes from `cursor.label` (R-053, D-001).
- The Macintosh uses `columns: null` with a proportional font (R-057).
- If `docs/skins/fonts.md` says "none found", or a skin needs a change under `js/` or `css/`, stop and ask (D-001).

Steps:

- [x] 4.1 Write all nine reference sheets, then get approval in one pass.
- [x] 4.2 VIC-20
- [x] 4.3 Amiga
- [x] 4.4 Apple IIe
- [x] 4.5 Atari 400
- [x] 4.6 Sinclair ZX81
- [x] 4.7 TRS-80 Color Computer
- [x] 4.8 Coleco Adam
- [x] 4.9 BBC Micro
- [x] 4.10 Macintosh (1984)

Check for each skin step: `node --test` passes, `git status --short` shows no change under `js/` or `css/`, and the user accepts it against its sheet on desktop.

Not in this slice: editor code changes; emulated windows, pointers or keyword entry (non_goals); DOS EDIT and OS/2 skins (later).

## S-005 Offline, install, publish (held)

Builds: R-047 and R-048, then confirms every requirement on four targets. Starts only on the user's go-ahead.
Touches: offline, page, `docs/CHECKS.md`.
Interfaces:

- `sw.js`: `VERSION`, cache name `retro-notepad-<VERSION>`, and a literal `FILES` list of relative paths. Install fetches each with `cache: 'reload'`; activate deletes other `retro-notepad-` caches; same-origin GETs are cache first, ignoring the query. No `skipWaiting` (D-007).
- `js/main.js` registers `./sw.js` when supported (R-048).
- `manifest.webmanifest`: name "Retro Notepad", `start_url` and `scope` `./`, `display` standalone, 192 and 512 px PNG icons; `index.html` adds a 180 px apple-touch-icon (R-047, D-008).
- Icons show a solid green block cursor centred on black, produced by a one-off standard-library Python script that is not committed (R-047).
- Add an empty `.nojekyll` (D-008).
- `tests/sw-files.test.js` fails if any file in `css/`, `js/`, `skins/`, `fonts/`, `icons/`, or `index.html` or the manifest, is missing from `FILES` (R-048).
- `docs/CHECKS.md`: one row per requirement, one column per target: pass, fail or not applicable (R-001 to R-057).
- The user creates the `vintage_editor` repository, then from the JiveRepo root runs `git subtree split --prefix=Websites/vintage_editor -b vintage-editor-split` and `git push https://github.com/jivejong/vintage_editor.git vintage-editor-split:main`, then sets Pages to deploy from branch `main`, root (D-008).
- A failed check is fixed within this slice; raise `VERSION` before republishing (D-007).

Steps:

- [x] 5.1 Offline and install on `localhost`. Check: `node --test` passes; with Offline ticked in Chrome DevTools, reload works with every skin, font and click.
- [x] 5.2 User publishes. Check: the live address loads.
- [x] 5.3 Four-target checks. Check: `docs/CHECKS.md` has no fail.

Not in this slice: any workflow file (SPEC constraint); update notices (not requested).

## Gate report (2026-12-06)

1. pass: all 57 active requirements are traced by a slice.
2. pass: every slice traces to requirements.
3. pass: D-001 to D-008 are ACTUAL with traces.
4. pass: undo and cursor questions became SP-001 and SP-002; Chrome on Android is settled by D-004 and update timing by D-007.
5. pass: all 29 SPEC constraints appear in AGENTS.md.
6. fail, waived: all five slices are size L, by user instruction of 2026-12-06. Steps with their own checks replace the one-session limit.
7. na: greenfield.
8. pass: the log holds its header, eight decisions and three plan changes. No spike has run yet.
9. pass: every slice has a detail block, and every Interfaces line names an ID.

Summary: a static page with a native textarea, skins as data, native undo, a drawn machine cursor, localStorage recovery, capability-based file access and a hand-written offline cache. Build order: spikes, editor, IBM 5150 and C64, nine more skins. Offline, install and publishing are held. Spikes can still overturn the undo and cursor decisions.
