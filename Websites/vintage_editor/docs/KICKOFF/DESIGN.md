# DESIGN: Retro Notepad (SPEC version: 0.3)

## Shape

- One static page. All commands live in one table that drives the menus and the shortcuts.
- Editor: the textarea and every change made to it. It knows nothing about skins, boot or sound.
- Document: name, file handle, line-ending style, unsaved flag. Files: read and write it.
- Text logic (line endings, search, replace, line numbers): no page access, testable with Node.
- Storage: recovery copy and preferences. Dialogs: confirm, message, prompt, find and replace.
- Skins: a registry plus one folder of data per skin. Caret locator: finds the insertion point on screen.
- Boot: an overlay above the editor. Sound: listens for text input. Cursor: drawn over the textarea.
- Print: a plain copy of the text, shown only to the printer.
- Offline: a service worker caches the app's own files.

## Decisions

### D-001 A skin is data

Decision: each skin is one folder holding a stylesheet and a data file (column count, case display, boot content, click settings), listed once in a skin registry.
Options: one shared stylesheet and one manifest, which grows past the 300-line limit | one script module per skin, which lets skins carry code and mixes styles into script
Why: adding a skin touches only skin files, the registry and the offline file list (constraint: no editor code change). Boot content is text lines with an optional original image, so graphical boot screens need no code.
Basis: ACTUAL
Traces: R-028, R-029, R-030, R-038, R-043, R-049 to R-057 | constraint: adding a skin requires no change to editor code
Revisit when: a skin needs behavior that data cannot express.
Status: active

### D-002 Edits use the browser's own undo

Decision: every programmatic change goes through the browser's built-in text-insertion command, so Undo is the browser's own.
Options: our own undo history, which must also capture typing and holds copies of files up to 1 MB | direct value changes, which erase native undo
Why: R-022 needs replacements to be undoable with the least code. The command is officially deprecated, so SP-001 must confirm it on all targets.
Basis: ACTUAL
Traces: R-011, R-012, R-014, R-015, R-020, R-021, R-022, R-024
Revisit when: SP-001 fails, or a test target drops the command.
Status: active

### D-003 One caret locator, with the cursor drawn over the textarea

Decision: a hidden mirror of the text reports where the insertion point is, used both to draw the machine cursor and to scroll matches and lines into view.
Options: calculate from a character grid, which breaks on the proportional Macintosh font and must imitate browser wrapping | style the native caret, which cannot make block cursors on all targets
Why: R-034 needs machine cursors, and R-017 and R-023 need the same position to scroll into view.
Basis: ACTUAL
Traces: R-017, R-023, R-034, R-057
Revisit when: SP-002 fails, or every target supports block carets natively.
Status: active

### D-004 File access chosen by what the browser offers

Decision: use the file pickers that can write back when the browser has them, and otherwise a file input to open and a download to save, behind one open/save interface.
Options: file input and download everywhere, which fails R-006 | a third-party file library, which is forbidden
Why: the same code serves every target without naming browsers, so it does not matter in advance which kind Chrome on Android is.
Basis: ACTUAL
Traces: R-005, R-006, R-007, R-008, R-009
Revisit when: a target offers the pickers but cannot write through them.
Status: active

### D-005 Recovery and preferences in localStorage

Decision: keep the recovery copy and preferences in localStorage under keys prefixed for this app.
Options: IndexedDB, which holds more but needs asynchronous code that no requirement calls for
Why: a 1 MB document fits within the usual quota. GitHub Pages sites under one account share an origin, hence the prefix.
Basis: ACTUAL
Traces: R-003, R-032, R-045 | DC-02, DC-03
Revisit when: a 1 MB document cannot be stored, or typing visibly stalls while it is.
Status: active

### D-006 Dialogs are part of the page

Decision: confirmations, messages, prompts and find/replace use in-page dialog elements, not the browser's pop-up prompts.
Options: browser pop-ups, which can cost the user gesture that a file chooser needs after a confirmation and cannot offer match case
Why: R-001 followed by R-005 must confirm and then open the chooser. Find and replace needs its own panel anyway.
Basis: ACTUAL
Traces: R-001, R-003, R-005, R-008, R-017 to R-023
Revisit when: no trigger expected.
Status: active

### D-007 Hand-written service worker, new version on next launch

Decision: cache a listed set of files under a version name, serve from the cache, and let a new version take over only after the app is closed.
Options: network first, which can mix old and new files in one session | a caching library, which is forbidden
Why: R-048 needs full offline use, and the user chose next-launch updates. The version name is raised by hand because there is no build step.
Basis: ACTUAL
Traces: R-047, R-048 | user instruction 2026-12-06
Revisit when: a release ships without the version being raised.
Status: active

### D-008 The folder is published as it is

Decision: GitHub Pages serves the project folder unchanged from its own repository, every internal address is relative, and the user mirrors the folder there by hand with no workflow added.
Options: assume the site sits at the domain root, which breaks under a repository path | publish through an added workflow, which the user has ruled out for now
Why: installing and offline use must work under a Pages sub-path, and the user is avoiding workflows.
Basis: ACTUAL
Traces: R-047, R-048 | constraint: hosted on GitHub Pages | user instruction 2026-12-06
Revisit when: the site moves to its own domain.
Status: active

## Spikes

### SP-001 Can menu-driven edits keep native undo?

Blocks: R-011, R-022 / D-002
Timebox: one session
Exit: on all four targets, a throwaway page shows that insert, delete and a many-match Replace All made from a button can each be undone from a button, one press for Replace All; the time taken on a 1 MB file is recorded.
Result: Passed on all four targets (reported by user 2026-12-06); D-002 (execCommand insertText/delete/undo with preventDefault focus guard) is confirmed.

### SP-002 Can the insertion point be located accurately?

Blocks: R-017, R-023, R-034 / D-003
Timebox: one session
Exit: on all four targets, a drawn block cursor sits on the correct character with wrap on and off, after scrolling, with tabs, with uppercase display and with a proportional font; the typing delay on a 1 MB file is recorded.
Result: Passed on all four targets (reported by user 2026-12-06); D-003 (hidden mirror caret locator) is confirmed.

### SP-003 Which fonts may be redistributed?

Blocks: R-029, R-030, R-049 to R-057 / D-001
Timebox: one session
Exit: for each of the eleven machines, either a named font with its download address and a license text that allows redistribution in a public repository, or a statement that none was found.
Result: Completed in docs/skins/fonts.md (8 machines with redistributable fonts; 3 machines marked none found).

## Assumptions

- Before the site is published, phones are tested over the local network by plain HTTP; clipboard, install, offline and write-back saving need HTTPS and are checked after publishing.
- A file that begins with a UTF-8 byte-order mark loses it on save: accepted by the user on 2026-12-06.

## Open questions

- None that block design.

## Rejected (do not revisit without new evidence)

- Frameworks, libraries and build steps: forbidden by constraint.
- Replacing the textarea with a custom editing surface: forbidden by constraint.
