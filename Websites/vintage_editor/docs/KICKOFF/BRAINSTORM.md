# Retro Notepad: Requirements (draft 1)

## Purpose
A plain-text editor with the look and feel of 1980s computers. It also demonstrates that AI-assisted vanilla JS can deliver this without React or any other framework.

## Constraints
- C1. HTML, CSS and JavaScript only. No frameworks, runtime dependencies or build step.
- C2. Installable PWA that works fully offline. Served over HTTPS or localhost.
- C3. Works on desktop and mobile browsers.
- C4. All assets are local. Every font has a recorded license that permits this use.
- C5. The editing surface is a native `<textarea>`.
- C6. Single page. Switching skins never reloads or navigates, and the textarea is never replaced.
- C7. Small, readable files using native ES modules. Proposed layout, open to change in design:
  `index.html`, `manifest.webmanifest`, `sw.js`, `css/` (base, skins), `js/` (editor, files, skins, boot, sound), `fonts/`, `icons/`.

## Editor
- E1. New, Open, Save, Save As, Print. Print produces plain text without the skin.
- E2. Undo, Cut, Copy, Paste, Delete, Select All.
- E3. Find, Find Next, Replace, Replace All, with a match-case option. Replacements can be undone.
- E4. Go To line, Insert Time/Date, Word Wrap toggle.
- E5. Warn before discarding unsaved changes.
- E6. Autosave a recovery copy locally and offer to restore it.
- E7. UTF-8 text. Keep the opened file's line endings (CRLF or LF) on save.
- E8. Where file pickers exist, Save writes back to the opened file. Elsewhere, open with a file input and save as a download.
- E9. Every command is reachable by menu or touch. Keyboard shortcuts are extras, because browsers reserve some (for example Ctrl+N in a Chrome tab).

## Skins
C64, VIC-20, Amiga, IBM 5150, Apple IIe, Atari 400, Sinclair ZX81, TRS-80 Color Computer, Coleco Adam, BBC Micro, Macintosh (1984). IBM 5150 is the default.

- S1. Each skin defines colors, font, column width, cursor, bezel, boot screen and key click.
- S2. Adding a skin requires no change to editor code.
- S3. A skin never changes the text. Uppercase-only looks and wrapping are display effects.
- S4. The chosen skin is remembered.
- S5. On narrow screens readability wins: text keeps a minimum size and wraps before the machine's native column count.
- S6. Each machine's screen and boot text are checked against emulator or photo references before they are built.
- S7. Artwork is original. No vendor logos or icons are copied.
- S8. A skin may use a proportional font with no fixed column count (Macintosh).

## Boot screens
- B1. Shown at launch and when switching from one skin to another. Launch shows the remembered skin, or IBM 5150 on first run.
- B2. Skippable by key press or tap, and short.
- B3. Switching never loses text, cursor position or unsaved state.
- B4. Animation is skipped when the user prefers reduced motion.

## Sound
- A1. Key clicks are synthesized with Web Audio, with a character per skin.
- A2. Mute control, remembered between visits.
- A3. Clicks follow text input, so they also work with on-screen keyboards.
- A4. No sound before the user's first interaction (browser autoplay rules).

## Out of scope for version 1
Tabs, rich text, cloud sync, machine emulation (no BASIC). DOS EDIT and OS/2 skins (possible later "90s pack").

## Build order
1. Editor and file handling, unskinned.
2. Skin system, proven with C64 and IBM 5150 (including boot and sound).
3. PWA install and offline support.
4. Remaining nine skins.

## Done means
- Every requirement above is checked on Chrome, Firefox, Safari and one phone of each major platform.
- The repository has no third-party JavaScript.

## Risks
- Programmatic edits to a textarea can wipe native undo (affects E3). Prototype this first.
- Block cursors need an overlay, since textarea caret styling is limited (affects S1).
- 80-column skins will not look native on a phone (see S5).
