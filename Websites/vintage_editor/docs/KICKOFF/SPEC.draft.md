# Retro Notepad: draft spec (requirements stage, Phase 1)

Working draft. All proposed values were confirmed by the user on 2026-12-06. SPEC.md is untouched until the gate.

## Goal

- Idea: a plain-text editor with the look and feel of 1980s computers.
- Problem: the owner wants such an editor, and a demonstration that AI-assisted vanilla JS can deliver it without a framework.
- Success: every active requirement is checked on Chrome and Firefox on Windows, Safari on iPhone and Chrome on Android; the repository has no third-party JavaScript.
- Actor: the owner, using it as a tool and a demo.
- Tier: T1, public (the code goes into a public repository). No deviations.

## Requirements

All have source `user` and status `active`. Priority is `must` unless marked `should`.
"Picker browser" means one that lets a page write to a file the user chose (Chrome on Windows). "Download browser" means one that does not (Firefox, iPhone Safari).

### Data safety

**R-001 Confirm before discarding.** The editor MUST get confirmation before New or Open discards unsaved changes.
- Given unsaved changes, when I choose New and then cancel, then the text and cursor are unchanged.
- Given unsaved changes, when I choose Open and confirm, then the chosen file replaces the text.
- Given no unsaved changes, when I choose New, then an empty document appears with no prompt.

**R-002 Warn on leaving.** The editor MUST trigger the browser's own warning on close or reload with unsaved changes, where the browser provides one.
- Given unsaved changes in Chrome or Firefox on Windows, when I close the tab, then the browser asks first.
- Given no unsaved changes, when I close the tab, then it closes with no prompt.

**R-003 Restore unsaved text.** The editor MUST offer to restore unsaved text at the next launch.
- Given unsaved text typed at least 5 seconds ago, when the browser is force-closed and the app reopened, then accepting the offer shows that text, still counted as unsaved.
- Given the offer, when I decline, then an empty document appears and the offer does not return.
- Given no unsaved changes at close, when I reopen the app, then no offer appears.
- Given restored text that came from a file, when I first choose Save, then it asks where to save, suggesting the original name.

### Files

**R-004 New.** The editor MUST start an empty untitled document on New.
- Given a saved document, when I choose New, then the text area is empty.

**R-005 Open.** The editor MUST open a user-chosen UTF-8 text file.
- Given a UTF-8 file with accented letters, when I open it, then the text matches the file.
- Given the file chooser, when I cancel, then the document is unchanged.
- Given a file that is not UTF-8 text, when I open it, then a message says it cannot be opened and the current document is unchanged.

**R-006 Save to the same file.** In a picker browser, Save MUST write to the file already chosen for the document.
- Given an opened file, when I edit it and choose Save, then that file on disk holds the edit and no other file is created.
- Given an untitled document, when I choose Save, then it asks for a location.
- Given the write fails or permission is refused, when I choose Save, then a message says so and the document still counts as unsaved.

**R-007 Save as a download.** In a download browser, Save MUST download a copy of the document.
- Given an opened file, when I choose Save, then a download with the same name holds the current text.
- Given an untitled document, when I choose Save, then the download is named untitled.txt.
- Given a Save download has started, when I choose New, then no prompt appears (the document counts as saved).

**R-008 Save As.** The editor MUST save the document under a name the user chooses.
- Given a picker browser, when I Save As to a new file and later Save, then the new file is written and the old one is unchanged.
- Given a download browser, when I choose Save As, then it asks for a name and the download uses it.
- Given the name prompt, when I cancel, then nothing is written.

**R-009 Keep line endings.** Save MUST keep the opened file's line-ending style.
- Given a CRLF file, when I add a line and save, then every line ends in CRLF.
- Given an LF file, when I add a line and save, then every line ends in LF.
- Given a new document, when I save, then lines end in LF.
- Given a file with mixed endings, when I save, then all lines use the first style found.

**R-010 Print.** The editor MUST print the document as plain text without skin styling.
- Given any skin, when I print, then the preview shows dark text on white with no bezel, in the document's own letter case.
- Given a line wider than the page, when I print, then it wraps rather than being cut off.

### Editing

**R-011 Undo.** The editor MUST provide an Undo command.
- Given I typed a word, when I choose Undo from the menu, then the typing is reversed.
- Given nothing to undo, when I choose Undo, then nothing changes.

**R-012 Cut.** The editor MUST provide a Cut command.
- Given a selection, when I choose Cut, then it leaves the document and can be pasted into another app.
- Given no selection, when I choose Cut, then nothing changes.

**R-013 Copy.** The editor MUST provide a Copy command.
- Given a selection, when I choose Copy, then it can be pasted into another app.
- Given no selection, when I choose Copy, then the clipboard is unchanged.

**R-014 Paste.** The editor MUST provide a Paste command.
- Given text on the clipboard, when I choose Paste, then it is inserted at the cursor, replacing any selection. A browser's own paste prompt is acceptable.
- Given the browser refuses access, when I choose Paste, then a message says to paste with the keyboard or long-press.

**R-015 Delete.** The editor MUST provide a Delete command.
- Given a selection, when I choose Delete, then it is removed and the clipboard is unchanged.
- Given no selection, when I choose Delete, then nothing changes.

**R-016 Select All.** The editor MUST provide a Select All command.
- Given a document, when I choose Select All, then all its text is selected.

### Search and tools

**R-017 Find.** The editor MUST select the next occurrence of text the user searches for.
- Given the text exists after the cursor, when I Find it, then that occurrence is selected and scrolled into view.
- Given it exists only before the cursor, when I Find it, then the search wraps to the start and selects it.
- Given it does not exist, when I Find it, then a "not found" message appears and the cursor does not move.

**R-018 Find Next.** The editor MUST repeat the last search.
- Given two matches with the first selected, when I choose Find Next, then the second is selected.
- Given no earlier search, when I choose Find Next, then the Find box opens.

**R-019 Match case.** Search MUST offer a match-case option.
- Given "Cat" and "cat", when I search "cat" with match case on, then only "cat" is found.
- Given match case off, when I search "cat", then both are found.

**R-020 Replace.** The editor MUST replace the selected match with the replacement text.
- Given a selected match, when I choose Replace, then only that match changes.
- Given no selected match, when I choose Replace, then the next match is selected and nothing changes.

**R-021 Replace All.** The editor MUST replace every match in the document.
- Given three matches, when I choose Replace All, then all three change.
- Given no match, when I choose Replace All, then a "not found" message appears and the document is unchanged.

**R-022 Undo replacements.** Replacements MUST be reversible with Undo.
- Given a Replace, when I Undo, then the original text returns.
- Given a Replace All of three matches, when I Undo once, then all three originals return.

**R-023 Go To line.** The editor MUST move the cursor to a line number the user enters, counting lines as saved in the file.
- Given a 100-line document, when I go to 40, then the cursor is at the start of line 40, in view.
- Given the same document, when I go to 500, then the cursor moves to line 100.
- Given an entry of 0 or letters, when I confirm, then a message rejects it and the cursor does not move.

**R-024 Insert Time/Date.** The editor MUST insert the current local time with the date at the cursor.
- Given the cursor in text, when I choose Time/Date, then the current time and date appear there in the browser's local short format.

**R-025 Word Wrap.** The editor MUST let the user turn word wrap on or off.
- Given a line wider than the screen with wrap on, when I turn it off, then the line stays on one row and scrolls sideways, including on a phone.
- Given either setting, when I save, then no line breaks have been added to the file.
- Given a first launch, then wrap is on.

**R-026 Commands without a keyboard.** Every command MUST be reachable from on-screen controls.
- Given an iPhone with only touch, when I open the menus, then I can run New, Open, Save, Save As, Print, Undo, Cut, Copy, Paste, Delete, Select All, Find, Find Next, Replace, Replace All, Go To, Time/Date, Word Wrap, skin choice and mute.

**R-027 Keyboard shortcuts.** (should) The editor SHOULD offer keyboard shortcuts for commands.
- Given Chrome or Firefox on Windows, when I press Ctrl+S, Ctrl+O, Ctrl+F, F3, Ctrl+H or Ctrl+G, then the editor's Save, Open, Find, Find Next, Replace or Go To runs instead of the browser's.

### Skins

**R-028 Choose a skin.** The editor MUST let the user switch among the available skins.
- Given the IBM 5150 skin, when I choose C64, then the C64 look appears without the page reloading.

**R-029 IBM 5150 skin.** The editor MUST offer an IBM 5150 skin.
- Given the skin on a desktop window, when compared with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match it.

**R-030 C64 skin.** The editor MUST offer a C64 skin.
- Given the skin on a desktop window, when compared with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match it.

**R-031 Default skin.** IBM 5150 MUST be the skin when none is remembered.
- Given a first run, when the app opens, then the IBM 5150 skin is used.
- Given a remembered skin that no longer exists, when the app opens, then IBM 5150 is used.

**R-032 Remember the skin.** The editor MUST remember the chosen skin between visits.
- Given I chose C64, when I close and reopen the app, then C64 is used.

**R-033 Machine column width.** On screens wide enough, a skin with a fixed column count MUST wrap text at that count.
- Given the C64 skin with wrap on in a desktop window, when I type a long line, then it wraps at the column count on the C64 reference sheet.

**R-034 Machine cursor.** Each skin MUST show its machine's cursor at the insertion point.
- Given the C64 skin, when I move through the text by keys or taps, then the C64-style cursor follows the insertion point.
- Given a selection, then the selection is highlighted and the machine cursor is hidden.

**R-035 Narrow screens.** On narrow screens, text MUST stay at a minimum size, wrapping before the machine's column count.
- Given an iPhone in portrait with an 80-column skin and wrap on, then text is at least 16 px and no sideways scrolling is needed.

**R-036 Text is never changed by a skin.** A skin MUST NOT change the document's text.
- Given an uppercase-only skin, when I type "Hello" then save, copy or print, then the result is "Hello".

### Boot screens

**R-037 Boot at launch.** The editor MUST show the active skin's boot screen at launch.
- Given C64 is remembered, when I open the app, then the C64 boot screen appears first.

**R-038 Boot on switching.** The editor MUST show the new skin's boot screen when the skin changes.
- Given IBM 5150, when I choose C64, then the C64 boot screen appears.
- Given C64 is active, when I choose C64, then no boot screen appears.

**R-039 Skip boot.** A boot screen MUST end on a key press or tap.
- Given a boot screen, when I press a key or tap, then the editor appears at once and that key is not typed into the document.

**R-040 Boot length.** A boot screen MUST end by itself within 3 seconds.
- Given a boot screen, when I do nothing, then the editor is usable within 3 seconds.

**R-041 Switching keeps the session.** Switching skins MUST preserve the editing session.
- Given unsaved text with the cursor mid-line, when I switch skins, then the text, cursor position and unsaved state are the same.

**R-042 Reduced motion.** The editor MUST NOT animate boot screens when the user prefers reduced motion.
- Given reduced motion is set in the operating system, when a boot screen appears, then the finished screen is shown without animation.

### Sound

**R-043 Key clicks.** The editor MUST play the active skin's key click on text input.
- Given an iPhone on-screen keyboard, when I type, then each character clicks.
- Given the cursor, when I move it with arrow keys, then there is no click.
- Given text, when I press Backspace, then it clicks; when I paste, then it clicks once.
- Given C64 and IBM 5150, when I type in each, then the clicks sound different.

**R-044 Mute.** The editor MUST offer a mute control.
- Given mute is on, when I type, then there is no sound.
- Given a first run, then sound is on.

**R-045 Remember mute.** The editor MUST remember the mute setting between visits.
- Given I muted, when I reopen the app, then it is still muted.

**R-046 Silent until used.** The editor MUST NOT make sound before the user's first interaction.
- Given a fresh launch, when I have not clicked, tapped or typed, then nothing is heard.

### Install and offline

**R-047 Installable.** The editor MUST be installable as an app.
- Given Chrome on Windows or Android, or Safari on iPhone, when I install it, then it opens in its own window from its own icon. Install in Firefox is not required.

**R-048 Offline.** The editor MUST work fully without a network after the first visit.
- Given one visit online, when I disconnect and reopen the app, then every command, skin, font and sound works.

### The other nine skins (all should)

Each statement is "The editor SHOULD offer a {machine} skin", with one criterion: given the skin on a desktop window, when compared with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match it.

| R-ID  | Machine              | Note                                   |
| ----- | -------------------- | -------------------------------------- |
| R-049 | VIC-20               |                                        |
| R-050 | Amiga                |                                        |
| R-051 | Apple IIe            |                                        |
| R-052 | Atari 400            |                                        |
| R-053 | Sinclair ZX81        |                                        |
| R-054 | TRS-80 Color Computer |                                       |
| R-055 | Coleco Adam          |                                        |
| R-056 | BBC Micro            |                                        |
| R-057 | Macintosh (1984)     | Proportional font, no fixed column count |

## Data contracts

- DC-01 Document file: UTF-8 plain text, line endings CRLF or LF as in R-009.
- DC-02 Recovery copy: the unsaved text with its file name and line-ending style, kept on the device until saved or declined. With two windows open, only the most recently edited one is recoverable.
- DC-03 Preferences: chosen skin and mute, kept on the device between visits.

## Non-goals

- Tabs: one document at a time.
- Rich text: plain text only.
- Cloud sync: files and recovery stay on the device.
- Machine emulation or BASIC: the skins are look and feel only.

## Later

- DOS EDIT and OS/2 skins, as a possible "90s pack" (could).

## Constraints

| Basis | Area        | Constraint |
| ----- | ----------- | ---------- |
| given | technical   | HTML, CSS and JavaScript only. No frameworks, runtime dependencies or build step. |
| given | technical   | Installable PWA, served over HTTPS or localhost. |
| given | technical   | Works on desktop and mobile browsers. |
| given | technical   | All assets are local. Every font has a recorded license that permits this use. |
| given | technical   | The editing surface is a native `<textarea>`. |
| given | technical   | Single page. Switching skins never reloads or navigates, and the textarea is never replaced. |
| given | technical   | Small, readable files using native ES modules; no source file over 300 lines (limit chosen 2026-12-06). Proposed layout, open to change in design: `index.html`, `manifest.webmanifest`, `sw.js`, `css/` (base, skins), `js/` (editor, files, skins, boot, sound), `fonts/`, `icons/`. |
| given | technical   | Adding a skin requires no change to editor code. |
| given | technical   | Key clicks are synthesized with Web Audio. |
| given | technical   | Artwork is original. No vendor logos or icons are copied. |
| given | working     | Each machine's screen and boot text are checked against emulator or photo references before they are built. |
| given | working     | Build order: editor and file handling; skin system proven with C64 and IBM 5150, including boot and sound; PWA install and offline; the other nine skins. |
| given | environment | Test targets: Chrome and Firefox on Windows, Safari on iPhone, Chrome on Android. No Mac. |
| chosen | technical | MIT license in the project folder. Each font keeps its own license, which must allow redistribution in a public repository. |
| chosen | technical | Reference photos and screenshots are linked, not committed. |
| chosen | technical | No analytics or tracking. Documents never leave the device. |
| chosen | technical | Files up to 1 MB must open, edit and save. No speed target. |
| chosen | technical | No installed test packages. Automated tests, if any, use Node's built-in test runner. |
| chosen | environment | Hosted on GitHub Pages over HTTPS, at no cost. |
| chosen | environment | Local development serves the folder with `python -m http.server`. |
| chosen | environment | No time limit for the project. |
| chosen | working | The coding agent is Claude Code, using a cheaper model than the planning model. |
| chosen | working | The user runs all git write commands. The agent proposes commit messages with no co-author trailer. |
| chosen | working | The user reviews at the end of each slice. |

## Assumptions

- Each skin gets a written reference sheet (colors, font, columns, cursor, bezel, boot text, key click) before it is built; the user judges the match. Status: open.
- Anyone who visits the published site is also a user. Status: open.
- A screen is "narrow" when it cannot fit the skin's column count at 16 px. Status: open.

## Open questions

- Programmatic edits to a textarea can wipe native undo; prototype first (blocks: design; R-011, R-022).
- Block cursors need an overlay because textarea caret styling is limited (blocks: design; R-034).
- 80-column skins will not look native on a phone (blocks: nothing; handled by R-035).
- Is Chrome on Android a picker browser or a download browser? Check on the phone (blocks: design; R-006, R-007).
- May a newly published version take effect on the next launch? (blocks: design)
- Should the screen show the file name and unsaved state? Not asked for (blocks: nothing).
