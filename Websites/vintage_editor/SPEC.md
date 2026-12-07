<requirements_spec source="user_chat" version="0.3" project="Retro Notepad">

<goal>
<idea>A plain-text editor with the look and feel of 1980s computers.</idea>
<problem>The owner wants such an editor, and a public demonstration that AI-assisted vanilla JavaScript can deliver it without a framework.</problem>
<success>Every active requirement is checked on Chrome and Firefox on Windows, Safari on iPhone, and Chrome on Android; the repository has no third-party JavaScript.</success>
<actors>
<actor>The owner, using it as a tool and a demo.</actor>
<actor>Anyone who visits the published site.</actor>
</actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="user" status="active">
<title>Confirm before discarding</title>
<statement>The editor MUST get confirmation before New or Open discards unsaved changes.</statement>
<verification>
<criterion>Given unsaved changes, when I choose New and then cancel, then the text and cursor are unchanged.</criterion>
<criterion>Given unsaved changes, when I choose Open and confirm, then the chosen file replaces the text.</criterion>
<criterion>Given no unsaved changes, when I choose New, then an empty document appears with no prompt.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Warn on leaving</title>
<statement>The editor MUST trigger the browser's own warning on close or reload with unsaved changes, where the browser provides one.</statement>
<verification>
<criterion>Given unsaved changes in Chrome or Firefox on Windows, when I close the tab, then the browser asks first.</criterion>
<criterion>Given no unsaved changes, when I close the tab, then it closes with no prompt.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>Restore unsaved text</title>
<statement>The editor MUST offer to restore unsaved text at the next launch.</statement>
<verification>
<criterion>Given unsaved text typed at least 5 seconds ago, when the browser is force-closed and the app reopened, then accepting the offer shows that text, still counted as unsaved.</criterion>
<criterion>Given the offer, when I decline, then an empty document appears and the offer does not return.</criterion>
<criterion>Given no unsaved changes at close, when I reopen the app, then no offer appears.</criterion>
<criterion>Given restored text that came from a file, when I first choose Save, then it asks where to save, suggesting the original name.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>New</title>
<statement>The editor MUST start an empty untitled document on New.</statement>
<verification>
<criterion>Given a saved document, when I choose New, then the text area is empty.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>Open</title>
<statement>The editor MUST open a user-chosen UTF-8 text file.</statement>
<verification>
<criterion>Given a UTF-8 file with accented letters, when I open it, then the text matches the file.</criterion>
<criterion>Given the file chooser, when I cancel, then the document is unchanged.</criterion>
<criterion>Given a file that is not UTF-8 text, when I open it, then a message says it cannot be opened and the current document is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Save to the same file</title>
<statement>In a browser that lets a page write to a user-chosen file (a "picker browser"), Save MUST write to the file already chosen for the document.</statement>
<verification>
<criterion>Given an opened file, when I edit it and choose Save, then that file on disk holds the edit and no other file is created.</criterion>
<criterion>Given an untitled document, when I choose Save, then it asks for a location.</criterion>
<criterion>Given the write fails or permission is refused, when I choose Save, then a message says so and the document still counts as unsaved.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Save as a download</title>
<statement>In a browser that does not let a page write to a user-chosen file (a "download browser"), Save MUST download a copy of the document.</statement>
<verification>
<criterion>Given an opened file, when I choose Save, then a download with the same name holds the current text.</criterion>
<criterion>Given an untitled document, when I choose Save, then the download is named untitled.txt.</criterion>
<criterion>Given a Save download has started, when I choose New, then no prompt appears because the document counts as saved.</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="user" status="active">
<title>Save As</title>
<statement>The editor MUST save the document under a name the user chooses.</statement>
<verification>
<criterion>Given a picker browser, when I Save As to a new file and later Save, then the new file is written and the old one is unchanged.</criterion>
<criterion>Given a download browser, when I choose Save As, then it asks for a name and the download uses it.</criterion>
<criterion>Given the name prompt, when I cancel, then nothing is written.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="user" status="active">
<title>Keep line endings</title>
<statement>Save MUST keep the opened file's line-ending style.</statement>
<verification>
<criterion>Given a CRLF file, when I add a line and save, then every line ends in CRLF.</criterion>
<criterion>Given an LF file, when I add a line and save, then every line ends in LF.</criterion>
<criterion>Given a new document, when I save, then lines end in LF.</criterion>
<criterion>Given a file with mixed endings, when I save, then all lines use the first style found.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="user" status="active">
<title>Print</title>
<statement>The editor MUST print the document as plain text without skin styling.</statement>
<verification>
<criterion>Given any skin, when I print, then the preview shows dark text on white with no bezel, in the document's own letter case.</criterion>
<criterion>Given a line wider than the page, when I print, then it wraps rather than being cut off.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="user" status="active">
<title>Undo</title>
<statement>The editor MUST provide an Undo command.</statement>
<verification>
<criterion>Given I typed a word, when I choose Undo from the menu, then the typing is reversed.</criterion>
<criterion>Given nothing to undo, when I choose Undo, then nothing changes.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="user" status="active">
<title>Cut</title>
<statement>The editor MUST provide a Cut command.</statement>
<verification>
<criterion>Given a selection, when I choose Cut, then it leaves the document and can be pasted into another app.</criterion>
<criterion>Given no selection, when I choose Cut, then nothing changes.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="must" source="user" status="active">
<title>Copy</title>
<statement>The editor MUST provide a Copy command.</statement>
<verification>
<criterion>Given a selection, when I choose Copy, then it can be pasted into another app.</criterion>
<criterion>Given no selection, when I choose Copy, then the clipboard is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="must" source="user" status="active">
<title>Paste</title>
<statement>The editor MUST provide a Paste command.</statement>
<verification>
<criterion>Given text on the clipboard, when I choose Paste and accept any prompt the browser shows, then the text is inserted at the cursor, replacing any selection.</criterion>
<criterion>Given the browser refuses clipboard access, when I choose Paste, then a message says to paste with the keyboard or long-press.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="must" source="user" status="active">
<title>Delete</title>
<statement>The editor MUST provide a Delete command.</statement>
<verification>
<criterion>Given a selection, when I choose Delete, then it is removed and the clipboard is unchanged.</criterion>
<criterion>Given no selection, when I choose Delete, then nothing changes.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="must" source="user" status="active">
<title>Select All</title>
<statement>The editor MUST provide a Select All command.</statement>
<verification>
<criterion>Given a document, when I choose Select All, then all its text is selected.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="must" source="user" status="active">
<title>Find</title>
<statement>The editor MUST select the next occurrence of text the user searches for.</statement>
<verification>
<criterion>Given the text exists after the cursor, when I Find it, then that occurrence is selected and scrolled into view.</criterion>
<criterion>Given it exists only before the cursor, when I Find it, then the search wraps to the start and selects it.</criterion>
<criterion>Given it does not exist, when I Find it, then a "not found" message appears and the cursor does not move.</criterion>
</verification>
</requirement>

<requirement id="R-018" priority="must" source="user" status="active">
<title>Find Next</title>
<statement>The editor MUST repeat the last search on Find Next.</statement>
<verification>
<criterion>Given two matches with the first selected, when I choose Find Next, then the second is selected.</criterion>
<criterion>Given no earlier search, when I choose Find Next, then the Find box opens.</criterion>
</verification>
</requirement>

<requirement id="R-019" priority="must" source="user" status="active">
<title>Match case</title>
<statement>Search MUST offer a match-case option.</statement>
<verification>
<criterion>Given the words "Cat" and "cat", when I search "cat" with match case on, then only "cat" is found.</criterion>
<criterion>Given match case off, when I search "cat", then both are found.</criterion>
</verification>
</requirement>

<requirement id="R-020" priority="must" source="user" status="active">
<title>Replace</title>
<statement>The editor MUST replace the selected match with the replacement text.</statement>
<verification>
<criterion>Given a selected match, when I choose Replace, then only that match changes.</criterion>
<criterion>Given no selected match, when I choose Replace, then the next match is selected and the text is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-021" priority="must" source="user" status="active">
<title>Replace All</title>
<statement>The editor MUST replace every match in the document on Replace All.</statement>
<verification>
<criterion>Given three matches, when I choose Replace All, then all three change.</criterion>
<criterion>Given no match, when I choose Replace All, then a "not found" message appears and the document is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-022" priority="must" source="user" status="active">
<title>Undo replacements</title>
<statement>Replacements MUST be reversible with Undo.</statement>
<verification>
<criterion>Given a Replace, when I Undo, then the original text returns.</criterion>
<criterion>Given a Replace All of three matches, when I Undo once, then all three originals return.</criterion>
</verification>
</requirement>

<requirement id="R-023" priority="must" source="user" status="active">
<title>Go To line</title>
<statement>The editor MUST move the cursor to a line number the user enters, counting lines as saved in the file.</statement>
<verification>
<criterion>Given a 100-line document, when I go to 40, then the cursor is at the start of line 40, in view.</criterion>
<criterion>Given a 100-line document, when I go to 500, then the cursor moves to line 100.</criterion>
<criterion>Given an entry of 0 or letters, when I confirm, then a message rejects it and the cursor does not move.</criterion>
</verification>
</requirement>

<requirement id="R-024" priority="must" source="user" status="active">
<title>Insert Time/Date</title>
<statement>The editor MUST insert the current local time with the date at the cursor.</statement>
<verification>
<criterion>Given the cursor in text, when I choose Time/Date, then the current time and date appear there in the browser's local short format.</criterion>
</verification>
</requirement>

<requirement id="R-025" priority="must" source="user" status="active">
<title>Word Wrap</title>
<statement>The editor MUST let the user turn word wrap on or off.</statement>
<verification>
<criterion>Given a line wider than the screen, on desktop or phone, when I turn wrap off, then the line stays on one row and scrolls sideways.</criterion>
<criterion>Given either setting, when I save, then no line breaks have been added to the file.</criterion>
<criterion>Given a first launch, when the editor appears, then wrap is on.</criterion>
</verification>
</requirement>

<requirement id="R-026" priority="must" source="user" status="active">
<title>Commands without a keyboard</title>
<statement>Every command MUST be reachable from on-screen controls.</statement>
<verification>
<criterion>Given an iPhone with only touch, when I use the on-screen controls, then I can run New, Open, Save, Save As, Print, Undo, Cut, Copy, Paste, Delete, Select All, Find, Find Next, Replace, Replace All, Go To, Time/Date, Word Wrap, skin choice and mute.</criterion>
</verification>
</requirement>

<requirement id="R-027" priority="should" source="user" status="active">
<title>Keyboard shortcuts</title>
<statement>The editor SHOULD offer keyboard shortcuts for commands.</statement>
<verification>
<criterion>Given Chrome or Firefox on Windows, when I press Ctrl+S, Ctrl+O, Ctrl+F, F3, Ctrl+H or Ctrl+G, then the editor's Save, Open, Find, Find Next, Replace or Go To (in that order) runs instead of the browser's action.</criterion>
</verification>
</requirement>

<requirement id="R-028" priority="must" source="user" status="active">
<title>Choose a skin</title>
<statement>The editor MUST let the user switch among the available skins.</statement>
<verification>
<criterion>Given the IBM 5150 skin, when I choose C64, then the C64 look appears without the page reloading.</criterion>
</verification>
</requirement>

<requirement id="R-029" priority="must" source="user" status="active">
<title>IBM 5150 skin</title>
<statement>The editor MUST offer an IBM 5150 skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-030" priority="must" source="user" status="active">
<title>C64 skin</title>
<statement>The editor MUST offer a C64 skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-031" priority="must" source="user" status="active">
<title>Default skin</title>
<statement>IBM 5150 MUST be the skin when none is remembered.</statement>
<verification>
<criterion>Given a first run, when the app opens, then the IBM 5150 skin is used.</criterion>
<criterion>Given a remembered skin that no longer exists, when the app opens, then IBM 5150 is used.</criterion>
</verification>
</requirement>

<requirement id="R-032" priority="must" source="user" status="active">
<title>Remember the skin</title>
<statement>The editor MUST remember the chosen skin between visits.</statement>
<verification>
<criterion>Given I chose C64, when I close and reopen the app, then C64 is used.</criterion>
</verification>
</requirement>

<requirement id="R-033" priority="must" source="user" status="active">
<title>Machine column width</title>
<statement>On a screen wide enough to fit its column count with text at 16 px, a skin with a fixed column count MUST wrap text at that count.</statement>
<verification>
<criterion>Given the C64 skin with wrap on in a desktop window, when I type a long line, then it wraps at the column count on the C64 reference sheet.</criterion>
</verification>
</requirement>

<requirement id="R-034" priority="must" source="user" status="active">
<title>Machine cursor</title>
<statement>Each skin MUST show its machine's cursor at the insertion point.</statement>
<verification>
<criterion>Given the C64 skin, when I move through the text by keys or taps, then the C64-style cursor follows the insertion point.</criterion>
<criterion>Given the C64 skin, when I select text, then the selection is highlighted and the machine cursor is hidden.</criterion>
</verification>
</requirement>

<requirement id="R-035" priority="must" source="user" status="active">
<title>Narrow screens</title>
<statement>On a screen too narrow to fit the skin's column count with text at 16 px, text MUST stay at least 16 px, wrapping before that count.</statement>
<verification>
<criterion>Given an iPhone in portrait with an 80-column skin and wrap on, when I view a long line, then text is at least 16 px and no sideways scrolling is needed.</criterion>
</verification>
</requirement>

<requirement id="R-036" priority="must" source="user" status="active">
<title>Skins never change text</title>
<statement>A skin MUST NOT change the document's text.</statement>
<verification>
<criterion>Given an uppercase-only skin and the typed word "Hello", when I save, copy or print, then the result is "Hello".</criterion>
</verification>
</requirement>

<requirement id="R-037" priority="must" source="user" status="active">
<title>Boot at launch</title>
<statement>The editor MUST show the active skin's boot screen at launch.</statement>
<verification>
<criterion>Given C64 is remembered, when I open the app, then the C64 boot screen appears first.</criterion>
</verification>
</requirement>

<requirement id="R-038" priority="must" source="user" status="active">
<title>Boot on switching</title>
<statement>The editor MUST show the new skin's boot screen when the skin changes.</statement>
<verification>
<criterion>Given IBM 5150, when I choose C64, then the C64 boot screen appears.</criterion>
<criterion>Given C64 is active, when I choose C64, then no boot screen appears.</criterion>
</verification>
</requirement>

<requirement id="R-039" priority="must" source="user" status="active">
<title>Skip boot</title>
<statement>A boot screen MUST end on a key press or tap.</statement>
<verification>
<criterion>Given a boot screen, when I press a key or tap, then the editor replaces the boot screen without waiting for it to finish and that key is not typed into the document.</criterion>
</verification>
</requirement>

<requirement id="R-040" priority="must" source="user" status="active">
<title>Boot length</title>
<statement>A boot screen MUST end by itself within 3 seconds.</statement>
<verification>
<criterion>Given a boot screen, when I do nothing, then I can type in the editor within 3 seconds.</criterion>
</verification>
</requirement>

<requirement id="R-041" priority="must" source="user" status="active">
<title>Switching keeps the session</title>
<statement>Switching skins MUST preserve the editing session.</statement>
<verification>
<criterion>Given unsaved text with the cursor mid-line, when I switch skins, then the text, cursor position and unsaved state are the same.</criterion>
</verification>
</requirement>

<requirement id="R-042" priority="must" source="user" status="active">
<title>Reduced motion</title>
<statement>The editor MUST NOT animate boot screens when the user prefers reduced motion.</statement>
<verification>
<criterion>Given reduced motion is set in the operating system, when a boot screen appears, then the finished screen is shown without animation.</criterion>
</verification>
</requirement>

<requirement id="R-043" priority="must" source="user" status="active">
<title>Key clicks</title>
<statement>The editor MUST play the active skin's key click on text input.</statement>
<verification>
<criterion>Given an iPhone on-screen keyboard, when I type, then each character clicks.</criterion>
<criterion>Given text, when I move the cursor with arrow keys, then there is no click.</criterion>
<criterion>Given text, when I press Backspace, then it clicks.</criterion>
<criterion>Given text on the clipboard, when I paste, then it clicks once.</criterion>
<criterion>Given the C64 and IBM 5150 skins, when I type in each, then the clicks sound different.</criterion>
</verification>
</requirement>

<requirement id="R-044" priority="must" source="user" status="active">
<title>Mute</title>
<statement>The editor MUST offer a mute control.</statement>
<verification>
<criterion>Given mute is on, when I type, then there is no sound.</criterion>
<criterion>Given a first run, when I type, then sound is on.</criterion>
</verification>
</requirement>

<requirement id="R-045" priority="must" source="user" status="active">
<title>Remember mute</title>
<statement>The editor MUST remember the mute setting between visits.</statement>
<verification>
<criterion>Given I muted, when I reopen the app, then it is still muted.</criterion>
</verification>
</requirement>

<requirement id="R-046" priority="must" source="user" status="active">
<title>Silent until used</title>
<statement>The editor MUST NOT make sound before the user's first interaction.</statement>
<verification>
<criterion>Given a fresh launch, when I have not clicked, tapped or typed, then nothing is heard.</criterion>
</verification>
</requirement>

<requirement id="R-047" priority="must" source="user" status="active">
<title>Installable</title>
<statement>The editor MUST be installable as an app.</statement>
<verification>
<criterion>Given Chrome on Windows or Android, or Safari on iPhone, when I install it, then it opens in its own window from its own icon; install in Firefox is not required.</criterion>
</verification>
</requirement>

<requirement id="R-048" priority="must" source="user" status="active">
<title>Offline</title>
<statement>The editor MUST work without a network after the first visit.</statement>
<verification>
<criterion>Given one visit online, when I disconnect and reopen the app, then every command, skin, font and sound works.</criterion>
</verification>
</requirement>

<requirement id="R-049" priority="should" source="user" status="active">
<title>VIC-20 skin</title>
<statement>The editor SHOULD offer a VIC-20 skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-050" priority="should" source="user" status="active">
<title>Amiga skin</title>
<statement>The editor SHOULD offer an Amiga skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-051" priority="should" source="user" status="active">
<title>Apple IIe skin</title>
<statement>The editor SHOULD offer an Apple IIe skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-052" priority="should" source="user" status="active">
<title>Atari 400 skin</title>
<statement>The editor SHOULD offer an Atari 400 skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-053" priority="should" source="user" status="active">
<title>Sinclair ZX81 skin</title>
<statement>The editor SHOULD offer a Sinclair ZX81 skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-054" priority="should" source="user" status="active">
<title>TRS-80 Color Computer skin</title>
<statement>The editor SHOULD offer a TRS-80 Color Computer skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-055" priority="should" source="user" status="active">
<title>Coleco Adam skin</title>
<statement>The editor SHOULD offer a Coleco Adam skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-056" priority="should" source="user" status="active">
<title>BBC Micro skin</title>
<statement>The editor SHOULD offer a BBC Micro skin.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, font, column count, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

<requirement id="R-057" priority="should" source="user" status="active">
<title>Macintosh (1984) skin</title>
<statement>The editor SHOULD offer a Macintosh (1984) skin that uses a proportional font with no fixed column count.</statement>
<verification>
<criterion>Given the skin in a desktop window, when the owner compares it with its reference sheet, then colors, proportional font, cursor, bezel, boot screen and key click match.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Document file: UTF-8 plain text, with CRLF or LF line endings as in R-009.</contract>
<contract id="DC-02">Recovery copy: the unsaved text with its file name and line-ending style, kept on the device until saved or declined. With two windows open, only the most recently edited one is recoverable.</contract>
<contract id="DC-03">Preferences: chosen skin and mute setting, kept on the device between visits.</contract>
</data_contracts>

<non_goals>
<item>Tabs: one document at a time.</item>
<item>Rich text: plain text only.</item>
<item>Cloud sync: files and the recovery copy stay on the device.</item>
<item>Machine emulation or BASIC: the skins are look and feel only.</item>
</non_goals>

<later>
<item priority="could">DOS EDIT and OS/2 skins, as a possible "90s pack".</item>
</later>

<constraints>
<constraint basis="given" area="technical">HTML, CSS and JavaScript only. No frameworks, runtime dependencies or build step.</constraint>
<constraint basis="given" area="technical">Installable PWA, served over HTTPS or localhost.</constraint>
<constraint basis="given" area="technical">Works on desktop and mobile browsers.</constraint>
<constraint basis="given" area="technical">All assets are local. Every font has a recorded license that permits this use.</constraint>
<constraint basis="given" area="technical">The editing surface is a native textarea element.</constraint>
<constraint basis="given" area="technical">Single page. Switching skins never reloads or navigates, and the textarea is never replaced.</constraint>
<constraint basis="given" area="technical">Small, readable files using native ES modules. Proposed layout, open to change in design: index.html, manifest.webmanifest, sw.js, css/ (base, skins), js/ (editor, files, skins, boot, sound), fonts/, icons/.</constraint>
<constraint basis="chosen" area="technical">No source file over 300 lines.</constraint>
<constraint basis="given" area="technical">Adding a skin requires no change to editor code.</constraint>
<constraint basis="given" area="technical">Key clicks are synthesized with Web Audio.</constraint>
<constraint basis="given" area="technical">Artwork is original. No vendor logos or icons are copied.</constraint>
<constraint basis="chosen" area="technical">MIT license in the project folder. Each font keeps its own license, which must allow redistribution in a public repository.</constraint>
<constraint basis="chosen" area="technical">Reference photos and screenshots are linked, not committed.</constraint>
<constraint basis="chosen" area="technical">No analytics or tracking. Documents never leave the device.</constraint>
<constraint basis="chosen" area="technical">Files up to 1 MB must open, edit and save. No speed target.</constraint>
<constraint basis="chosen" area="technical">No installed test packages. Automated tests, if any, use Node's built-in test runner.</constraint>
<constraint basis="chosen" area="environment">Test targets: Chrome and Firefox on Windows, Safari on iPhone, Chrome on Android. No Mac.</constraint>
<constraint basis="chosen" area="environment">Hosted on GitHub Pages over HTTPS, at no cost.</constraint>
<constraint basis="chosen" area="environment">Local development serves the folder with python -m http.server.</constraint>
<constraint basis="chosen" area="environment">No time limit for the project.</constraint>
<constraint basis="given" area="working">Each machine's screen and boot text are checked against emulator or photo references before they are built.</constraint>
<constraint basis="given" area="working">Build order: spikes; editor and file handling; skin system proven with C64 and IBM 5150, including boot and sound; the other nine skins; PWA install, offline support and publishing, held until the user starts them.</constraint>
<constraint basis="chosen" area="working">The coding agent is Claude Code, using a cheaper model than the planning model.</constraint>
<constraint basis="chosen" area="working">The user runs all git write commands. The agent proposes commit messages with no co-author trailer.</constraint>
<constraint basis="chosen" area="working">The user reviews at the end of each slice.</constraint>
<constraint basis="chosen" area="technical">The recovery copy and preferences are kept in localStorage under keys prefixed for this app.</constraint>
<constraint basis="chosen" area="technical">Files are read and written with the File System Access pickers where present, otherwise a file input and a download.</constraint>
<constraint basis="chosen" area="technical">Offline use is a hand-written service worker; a new version takes over on the next launch.</constraint>
<constraint basis="chosen" area="environment">Publishing is a manual push of the project folder to its own repository by the user. No GitHub Actions workflow is added or edited.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">Each skin gets a written reference sheet (colors, font, columns, cursor, bezel, boot text, key click) before it is built, and the owner judges whether the skin matches it.</assumption>
<assumption status="confirmed">Anyone who visits the published site is also a user; the tier stays T1.</assumption>
<assumption status="confirmed">A screen is narrow when it cannot fit the skin's column count with text at 16 px.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="design">Programmatic edits to a textarea can wipe native undo; prototype first (affects R-011, R-022).</question>
<question blocks="design">Block cursors need an overlay because textarea caret styling is limited (affects R-034).</question>
<question blocks="design">Is Chrome on Android a picker browser or a download browser? Check on the phone (affects R-006, R-007).</question>
<question blocks="design">May a newly published version take effect on the next launch?</question>
<question blocks="nothing">80-column skins will not look native on a phone; R-035 covers the behavior.</question>
<question blocks="nothing">Should the screen show the file name and unsaved state? Not asked for.</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-06" r_ids="R-001 to R-057">First approved spec, converted from the draft requirements.</entry>
<entry version="0.2" date="2026-12-06" r_ids="none">Design stage: added four chosen constraints (storage, file access, offline updates, manual publishing). No requirement changed.</entry>
<entry version="0.3" date="2026-12-06" r_ids="none">User instruction at planning: build order now holds PWA install, offline and publishing until after the nine skins. No requirement changed.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-06">
<check n="1" result="na">No handoff packet; the source was the owner's draft requirements.</check>
<check n="2" result="fixed">Three criteria lacked a "when" step; added.</check>
<check n="3" result="fixed">Replaced "at once" and "usable" with observable results, and defined narrow and wide screens.</check>
<check n="4" result="pass">Technology appears only in constraints.</check>
<check n="5" result="pass">Four non-goals.</check>
<check n="6" result="na">No packet. Every item of the draft is placed in requirements, constraints, non_goals, later or open_questions.</check>
<check n="7" result="pass">Every constraint has a basis.</check>
<check n="8" result="pass">No open question blocks a requirement.</check>
<check n="9" result="pass">All proposed defaults and assumptions were confirmed on 2026-12-06.</check>
<summary>57 requirements: 47 must, 10 should. T1, public. Musts cover editing, files, data safety, the IBM 5150 and C64 skins, boot screens, key clicks and offline install. Nine further skins and keyboard shortcuts are should. Tabs, rich text, cloud sync and emulation are excluded. DOS EDIT and OS/2 skins are later.</summary>
</gate_report>

</requirements_spec>
