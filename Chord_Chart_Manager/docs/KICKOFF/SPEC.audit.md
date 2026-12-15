<requirements_spec source="codebase_audit" version="0.1" project="Chord_Chart_Manager">
  <goal>
    <idea>An offline-capable PWA chord-chart library with transposition, auto-scroll and setlists, fed by a Word-document import pipeline.</idea>
    <problem>Docs state one performing musician (the owner), mostly on one Android tablet, at most 4 devices, uses it at rehearsals and gigs to replace a binder of about 30 Word documents (about 2,000 charts) with a searchable, transposable library that works with no network. Evidence: docs/v1/REQUIREMENTS.md §1; docs/AGENTS.md Recorded decisions; README.md:3-7. Code agrees on single-origin PWA, offline cache and queue, no auth.</problem>
    <success>Documented, not yet met: full library (about 2,000 charts, about 30 documents) loaded with no duplicates after a second load and at least 95% of 50 hand-checked songs rendering correctly (docs/TASKS.md T14 via docs/v1/REQUIREMENTS.md FR-099); physical-tablet checklist passes (docs/ANDROID_SETUP.md §Real-device acceptance checklist). README.md:1094 lists both as not yet verified.</success>
    <actors>
      <actor>Owner/performer using the PWA on an Android tablet (Chrome, installed) and desktop browsers; up to 4 devices</actor>
      <actor>Owner as operator running scripts/import-documents, backup and restore</actor>
      <actor>Express API server (app/server) and PostgreSQL 16 in Docker Compose on the owner's desktop</actor>
      <actor>Tailscale Serve: tailnet-only HTTPS proxy to 127.0.0.1:3000 (docs/ANDROID_SETUP.md)</actor>
      <actor>Google Gemini API (enrichment provider, pipeline only)</actor>
      <actor>Browser service worker and IndexedDB on each device</actor>
    </actors>
  </goal>
  <tier>unset</tier>
  <requirements>
    <!-- Library: find -->
    <requirement id="FR-001" priority="unset" source="codebase" confidence="confirmed">
      <title>Text search</title>
      <statement>Given text in the Songs search box, the list shows only songs whose title or artist contains it, case-insensitively, online and offline.</statement>
      <evidence kind="code" ref="app/src/tagMutations.js:82 filterSongList"/>
      <evidence kind="code" ref="app/src/hooks.js:56 useSongs"/>
      <evidence kind="doc" ref="README.md:99-110"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:295"/>
    </requirement>
    <requirement id="FR-002" priority="unset" source="codebase" confidence="confirmed">
      <title>Filter combination</title>
      <statement>Given selected filter values, values within one category (Genre, Vibe, Era) combine with OR and categories combine with AND.</statement>
      <evidence kind="code" ref="app/src/tagMutations.js:37 matchesSongTagFilters"/>
      <evidence kind="doc" ref="README.md:105-112"/>
      <evidence kind="test" ref="app/test/e2e/song-filters.spec.js:27"/>
    </requirement>
    <requirement id="FR-003" priority="unset" source="codebase" confidence="confirmed">
      <title>Genre filter scope</title>
      <statement>Given a Genre filter, a song matches when the Genre is its primary or any secondary assignment.</statement>
      <evidence kind="code" ref="app/src/tagMutations.js:40-43"/>
      <evidence kind="doc" ref="README.md:109-110"/>
      <evidence kind="test" ref="app/test/unit/offlineFilters.test.js:40"/>
    </requirement>
    <requirement id="FR-004" priority="unset" source="codebase" confidence="confirmed">
      <title>Same-name Genre and Vibe stay distinct</title>
      <statement>Given a Genre and a Vibe with the same name, they appear and filter as separate options.</statement>
      <evidence kind="code" ref="app/src/tagMutations.js:42-47 (Genre: and Feel: keys)"/>
      <evidence kind="doc" ref="README.md:111"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:61"/>
    </requirement>
    <requirement id="FR-005" priority="unset" source="codebase" confidence="confirmed">
      <title>Era derivation</title>
      <statement>Given a release_year, Era is its decade (1977 gives 1970s); a song without a year has no Era and matches no Era filter.</statement>
      <evidence kind="code" ref="app/src/tagMutations.js:32 eraForYear"/>
      <evidence kind="code" ref="app/server/db.js:20"/>
      <evidence kind="doc" ref="README.md:111-112"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:22"/>
    </requirement>
    <requirement id="FR-006" priority="unset" source="codebase" confidence="confirmed">
      <title>Song sorting</title>
      <statement>The Songs list sorts by Title (default), Date added, Artist, primary Genre, Era or alphabetically first Vibe, either direction; missing values sort last in both directions; ties break by title then ID; the choice persists per device in localStorage ccm-song-sort.</statement>
      <evidence kind="code" ref="app/src/lib/songSort.js:3 SONG_SORTS"/>
      <evidence kind="code" ref="app/src/lib/songSort.js:94 sortSongs"/>
      <evidence kind="doc" ref="README.md:117-122"/>
      <evidence kind="test" ref="app/test/e2e/song-sorting.spec.js:4"/>
    </requirement>
    <requirement id="FR-007" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart navigation follows visible order</title>
      <statement>Given a filtered or sorted list, opening a chart and swiping follows the visible list order.</statement>
      <evidence kind="code" ref="app/src/views/HomeView.jsx:135 onSelectSong(song, sortedSongs)"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:89-94"/>
      <evidence kind="doc" ref="README.md:120-121"/>
      <evidence kind="test" ref="app/test/e2e/song-filters.spec.js:27"/>
    </requirement>
    <requirement id="FR-008" priority="unset" source="codebase" confidence="confirmed">
      <title>Filter reset controls</title>
      <statement>A category's All control clears only that category; Clear all clears every category filter.</statement>
      <evidence kind="code" ref="app/src/components/TagPanel.jsx:68,81-83"/>
      <evidence kind="doc" ref="README.md:113-114"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:43"/>
    </requirement>
    <requirement id="FR-009" priority="unset" source="codebase" confidence="confirmed">
      <title>Song row key badge</title>
      <statement>Each Songs row shows the written key (or ?) and, when non-zero, the default capo.</statement>
      <evidence kind="code" ref="app/src/views/HomeView.jsx:142-145"/>
      <evidence kind="doc" ref="README.md:124-125"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:43"/>
    </requirement>
    <requirement id="FR-010" priority="unset" source="codebase" confidence="tested">
      <title>Filter option source</title>
      <statement>Online, filter options come from GET /api/tags (with song counts) plus values only present in pending local songs; offline, options are built from cached songs and cached facets, including definitions with no songs.</statement>
      <evidence kind="code" ref="app/src/hooks.js:195 useTags"/>
      <evidence kind="code" ref="app/src/tagMutations.js:97 buildCachedTagOptions"/>
      <evidence kind="test" ref="app/test/unit/offlineFilters.test.js (FR-002 FR-056 keeps cached unassigned category values available)"/>
    </requirement>
    <!-- Library: create, edit, delete -->
    <requirement id="FR-011" priority="unset" source="codebase" confidence="confirmed">
      <title>Editable song fields</title>
      <statement>The editor sets title, artist, written key, original key, default capo, BPM, release year, BeatBuddy structure, chart text, Genres and Vibes, online or offline.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:12-15,44-56"/>
      <evidence kind="doc" ref="README.md:176-184"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:782"/>
    </requirement>
    <requirement id="FR-012" priority="unset" source="codebase" confidence="confirmed">
      <title>Editor requires a title</title>
      <statement>Given an empty title, the editor refuses to save with "Title is required".</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:151"/>
      <evidence kind="doc" ref="README.md:225-226"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:75"/>
    </requirement>
    <requirement id="FR-013" priority="unset" source="codebase" confidence="code_only">
      <title>Server title and artist defaults</title>
      <statement>Given POST /api/songs without a title or artist, the server stores "Untitled" and artist "Unknown"; given PUT with artist blank it stores "Unknown"; given PUT with an empty title it stores the empty string.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:184,194 createSong"/>
      <evidence kind="code" ref="app/server/db_ext.js:289,308 updateSongFull"/>
      <evidence kind="doc" ref="README.md:564-565"/>
    </requirement>
    <requirement id="FR-014" priority="unset" source="codebase" confidence="confirmed">
      <title>Release year range</title>
      <statement>Given a release year that is not a whole number from 1 to 32767, the editor shows an error and the server answers 400.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:79 validatedReleaseYear"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:174-177"/>
      <evidence kind="doc" ref="README.md:181"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:145"/>
    </requirement>
    <requirement id="FR-015" priority="unset" source="codebase" confidence="confirmed">
      <title>Era is read-only</title>
      <statement>The editor shows Era derived from the release year as a read-only field; Era is never stored.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:383"/>
      <evidence kind="doc" ref="docs/AGENTS.md Recorded decisions (Era and release-year editing)"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:22"/>
    </requirement>
    <requirement id="FR-016" priority="unset" source="codebase" confidence="confirmed">
      <title>Assignments only from managed definitions</title>
      <statement>Given Genre or Vibe editing, only choosing an existing definition from that category's suggestions adds an assignment; typed text alone adds nothing; with no definition list available, assigned chips stay removable and additions are disabled.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:105-113,420"/>
      <evidence kind="code" ref="app/src/lib/tagDefinitionOptions.js matchingTagDefinitions"/>
      <evidence kind="doc" ref="README.md:186-190"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:150"/>
    </requirement>
    <requirement id="FR-017" priority="unset" source="codebase" confidence="confirmed">
      <title>Server validation of assignments</title>
      <statement>Given a song write naming an unknown or ambiguous definition, the server answers 422 UNKNOWN_TAG_DEFINITION or AMBIGUOUS_TAG_DEFINITION with the category; malformed tag input gets 400 INVALID_TAG_INPUT; a queued change rejected with such a 422 stays queued, marked for correction, and blocks further sync until corrected.</statement>
      <evidence kind="code" ref="app/server/tagDefinitionNames.js:56-59"/>
      <evidence kind="code" ref="app/server/db_ext.js:55-62"/>
      <evidence kind="code" ref="app/src/lib/cache.js:832-835,865-871"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-016"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:655"/>
    </requirement>
    <requirement id="FR-018" priority="unset" source="codebase" confidence="confirmed">
      <title>Primary Genre editing rules</title>
      <statement>In the editor, removing the primary Genre promotes the first remaining assignment, adding a secondary keeps the primary, the first Genre added to an empty list becomes primary, and removing all Genres clears the primary.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:88-103"/>
      <evidence kind="doc" ref="README.md:190-193"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:313"/>
    </requirement>
    <requirement id="FR-019" priority="unset" source="codebase" confidence="confirmed">
      <title>Implicit primary on save</title>
      <statement>Given a saved Genre list with no entry marked primary, the first entry becomes primary, on the client and on the server.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:159-162,230-233"/>
      <evidence kind="code" ref="app/src/tagMutations.js:19 normalizeSongTags"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-018"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:11"/>
    </requirement>
    <requirement id="FR-020" priority="unset" source="codebase" confidence="confirmed">
      <title>Artist autocomplete</title>
      <statement>Given text in Artist, suggestions are up to 8 case-insensitive prefix matches from cached songs including pending and local ones; it works offline and free text stays valid.</statement>
      <evidence kind="code" ref="app/src/lib/artistAutocomplete.js:15 matchingArtists"/>
      <evidence kind="code" ref="app/src/components/ArtistAutocomplete.jsx"/>
      <evidence kind="doc" ref="README.md:195-199"/>
      <evidence kind="test" ref="app/test/e2e/artist-autocomplete.spec.js:4"/>
    </requirement>
    <requirement id="FR-021" priority="unset" source="codebase" confidence="confirmed">
      <title>Song delete</title>
      <statement>Given Delete in the editor, the app asks for confirmation, queues the delete with the song's base version and syncs when online; a song created offline and deleted before its first sync is removed locally, with its dependent unsent setlist work, and never sent.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:278-310"/>
      <evidence kind="code" ref="app/src/lib/cache.js:313 cancelPendingLocalSong"/>
      <evidence kind="doc" ref="README.md:228-230"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:441"/>
    </requirement>
    <requirement id="FR-022" priority="unset" source="codebase" confidence="confirmed">
      <title>Unchanged chart preserved</title>
      <statement>Given a save whose chart text equals the stored text (including metadata-only saves), chart_source and chart_content are kept exactly.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:286,298"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:166-167"/>
      <evidence kind="doc" ref="README.md:225"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:114"/>
    </requirement>
    <requirement id="FR-023" priority="unset" source="codebase" confidence="confirmed">
      <title>Reading never writes</title>
      <statement>Opening a chart never changes its stored record.</statement>
      <evidence kind="code" ref="app/server/server.js:81-87"/>
      <evidence kind="doc" ref="README.md:226"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:114"/>
    </requirement>
    <requirement id="FR-024" priority="unset" source="codebase" confidence="code_only">
      <title>Online new song bypasses the queue</title>
      <statement>Given New song saved while the browser reports online, the client POSTs directly with a fresh operation_id; on failure it shows the error and stores nothing locally.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:234-236"/>
    </requirement>
    <requirement id="FR-025" priority="unset" source="codebase" confidence="code_only">
      <title>Online edits go through the queue</title>
      <statement>Given an online edit, Save key or delete of an existing song, the client writes the local projection to the queue, then syncs immediately; on sync failure the change stays queued and the screen shows the error.</statement>
      <evidence kind="code" ref="app/src/views/EditView.jsx:202-233,294-303"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:182-210"/>
    </requirement>
    <!-- Chart display -->
    <requirement id="FR-026" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart rendering</title>
      <statement>Given a song, the chart renders section labels and chords positioned above the matching lyric characters.</statement>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx"/>
      <evidence kind="doc" ref="README.md:3-5"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:251"/>
    </requirement>
    <requirement id="FR-027" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart text recognition</title>
      <statement>Given chart text, the parser recognizes [Section] and bare section names, chord-over-lyric pairs, inline {C} chords, chord-only progressions with repeat counts, (Chorus) x2 repeat markers, and tab lines.</statement>
      <evidence kind="code" ref="app/server/chartParser.js:254 parseChartBody"/>
      <evidence kind="doc" ref="README.md:201-224"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js"/>
    </requirement>
    <requirement id="FR-028" priority="unset" source="codebase" confidence="confirmed">
      <title>Overlapping chord labels</title>
      <statement>Given chord labels that would overlap, they display in original order on one row separated by pipes.</statement>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx:133"/>
      <evidence kind="doc" ref="README.md:156-158"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:203"/>
    </requirement>
    <requirement id="FR-029" priority="unset" source="codebase" confidence="confirmed">
      <title>Non-wrapping paired rows</title>
      <statement>Paired chord and lyric rows never wrap and scroll horizontally; a horizontal swipe starting on an overflowing row does not change songs.</statement>
      <evidence kind="code" ref="app/src/lib/chartSwipe.js:1 shouldIgnoreChartRowSwipe"/>
      <evidence kind="doc" ref="README.md:154-157"/>
      <evidence kind="test" ref="app/test/unit/chartSwipe.test.js:5"/>
    </requirement>
    <requirement id="FR-030" priority="unset" source="codebase" confidence="confirmed">
      <title>Blank lines</title>
      <statement>Given blank lines inside a chart, each run becomes one spacer; leading and trailing blanks are dropped; chord/lyric pairing does not cross a blank line.</statement>
      <evidence kind="code" ref="app/server/chartParser.js parseChartBody (if (!s) branch, trailing-spacer pop)"/>
      <evidence kind="doc" ref="README.md:222-223"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:752"/>
    </requirement>
    <requirement id="FR-031" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart header</title>
      <statement>The chart header shows title, artist, Genres (primary first), Vibes and Era, and a pinned row with key (written, plus sounding when capo is set), capo, BPM and BeatBuddy structure; the transpose bar shows the original key or Unknown.</statement>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:127-129,243-287,311-314"/>
      <evidence kind="doc" ref="README.md:132-135"/>
      <evidence kind="test" ref="app/test/e2e/chart-metadata-bar.spec.js:5"/>
    </requirement>
    <requirement id="FR-032" priority="unset" source="codebase" confidence="confirmed">
      <title>Malformed chord anchors</title>
      <statement>Given a stored chord offset inside a surrogate pair or combining grapheme, the chord displays at the grapheme's leading edge with a warning tooltip and the stored value is unchanged.</statement>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-031"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:251"/>
    </requirement>
    <requirement id="FR-033" priority="unset" source="codebase" confidence="confirmed">
      <title>Parser parity and UTF-16 columns</title>
      <statement>Chord pos values are zero-based UTF-16 code-unit columns; the JavaScript and Python parsers produce identical structures for ordinary chart text, and the browser uses the same JavaScript parser source as the server.</statement>
      <evidence kind="code" ref="app/server/chartParser.js:20-23 UMD"/>
      <evidence kind="code" ref="app/vite.config.js:7-37 sharedChartParser"/>
      <evidence kind="code" ref="pipeline/chart_parser.py:1654 parse_ordinary_chart_source"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.3, NFR-012"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js:123"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_ordinary_chord_columns_use_utf16_code_units"/>
    </requirement>
    <!-- Transposition -->
    <requirement id="FR-034" priority="unset" source="codebase" confidence="confirmed">
      <title>Transpose</title>
      <statement>Given the chart controls, minus/plus half moves one semitone and minus/plus 1 moves two; chord roots and slash basses change, lyrics do not, and spelling follows the conventional spelling of the resulting key.</statement>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:295-301"/>
      <evidence kind="code" ref="app/transpose.js:45 transposeChord, :116 keyAfter"/>
      <evidence kind="doc" ref="README.md:137-138"/>
      <evidence kind="test" ref="app/test/unit/transpose.test.js:11"/>
    </requirement>
    <requirement id="FR-035" priority="unset" source="codebase" confidence="confirmed">
      <title>Capo</title>
      <statement>Capo ranges 0 to 11; with a capo set, the key badge shows written and sounding keys.</statement>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:148,264-267"/>
      <evidence kind="code" ref="app/transpose.js:90 soundingKey"/>
      <evidence kind="doc" ref="README.md:139-140"/>
      <evidence kind="test" ref="app/test/unit/transpose.test.js:26"/>
    </requirement>
    <requirement id="FR-036" priority="unset" source="codebase" confidence="confirmed">
      <title>Conservative transposition</title>
      <statement>Only clearly recognized chord tokens transpose; prose, section labels, tablature, parenthesized or bracketed annotations and ambiguous tokens stay unchanged.</statement>
      <evidence kind="code" ref="app/server/chartParser.js:73 decoratedChordAnalysis, :160 transposeDecoratedRawLines"/>
      <evidence kind="doc" ref="README.md:149-150"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js (FR-034 does not transpose prose)"/>
    </requirement>
    <requirement id="FR-037" priority="unset" source="codebase" confidence="confirmed">
      <title>Starting key and reset</title>
      <statement>A chart opens at the entry override, else the song's preferred key, else the written key (else C), with the matching capo; Reset returns to that starting point.</statement>
      <evidence kind="code" ref="app/src/setlistOverrides.js:1 resolveStartingPerformance"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:74-86,149"/>
      <evidence kind="doc" ref="README.md:141"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:15"/>
    </requirement>
    <requirement id="FR-038" priority="unset" source="codebase" confidence="confirmed">
      <title>Save key</title>
      <statement>In song context, Save key stores the displayed key and capo as preferred_key and default_capo without changing chart text; offline it is queued.</statement>
      <evidence kind="code" ref="app/src/setlistOverrides.js:9 buildPerformanceSaveTarget"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:155-228"/>
      <evidence kind="doc" ref="README.md:142-147"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:76"/>
    </requirement>
    <requirement id="FR-039" priority="unset" source="codebase" confidence="confirmed">
      <title>Original key isolation</title>
      <statement>The original key displays separately and is never changed by transposition, capo or setlist overrides.</statement>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:311-314"/>
      <evidence kind="doc" ref="README.md:145-147"/>
      <evidence kind="test" ref="app/test/e2e/original-key.spec.js:4"/>
    </requirement>
    <!-- Performing -->
    <requirement id="FR-040" priority="unset" source="codebase" confidence="confirmed">
      <title>Swipe navigation</title>
      <statement>On an open chart, a horizontal swipe over 60 px and 1.5 times the vertical distance moves left to next and right to previous in the current list or setlist; neighbor titles show at the bottom.</statement>
      <evidence kind="code" ref="app/src/hooks.js:26 useSwipe"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:106,332-344"/>
      <evidence kind="doc" ref="README.md:151-153"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:109"/>
    </requirement>
    <requirement id="FR-041" priority="unset" source="codebase" confidence="confirmed">
      <title>Bottom navigation hidden</title>
      <statement>The Songs/Setlists/Settings navigation is hidden on chart and edit screens.</statement>
      <evidence kind="code" ref="app/src/App.jsx:238"/>
      <evidence kind="doc" ref="README.md:95-96"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:75"/>
    </requirement>
    <requirement id="FR-042" priority="unset" source="codebase" confidence="confirmed">
      <title>Auto-scroll controls</title>
      <statement>Each chart opens with auto-scroll paused at 10 CSS px/s; Start/Pause toggle it; Slower/Faster step by 5 between 5 and 40.</statement>
      <evidence kind="code" ref="app/src/lib/autoScroll.js:1-4"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:346-358"/>
      <evidence kind="doc" ref="README.md:160-164"/>
      <evidence kind="test" ref="app/test/e2e/chart-auto-scroll.spec.js:30"/>
    </requirement>
    <requirement id="FR-043" priority="unset" source="codebase" confidence="confirmed">
      <title>Auto-scroll behavior</title>
      <statement>While running, manual scrolling continues from the new position; it stops at the bottom (shows At bottom), pauses when the page is hidden until Start, and a frame gap over 1,000 ms holds position without a catch-up jump.</statement>
      <evidence kind="code" ref="app/src/lib/autoScroll.js:6,43-79"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:59-61"/>
      <evidence kind="doc" ref="README.md:164-169"/>
      <evidence kind="test" ref="app/test/unit/autoScroll.test.js"/>
    </requirement>
    <!-- Display preferences -->
    <requirement id="FR-044" priority="unset" source="codebase" confidence="confirmed">
      <title>Theme</title>
      <statement>Settings offers Light, Dark and System (default), System follows the device live, the choice persists per device in localStorage ccm-theme-preference, and unavailable storage falls back to System.</statement>
      <evidence kind="code" ref="app/src/lib/theme.js:1-60"/>
      <evidence kind="code" ref="app/index.html:10-27"/>
      <evidence kind="doc" ref="README.md:272-277"/>
      <evidence kind="test" ref="app/test/e2e/theme.spec.js:121"/>
    </requirement>
    <requirement id="FR-045" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart text size</title>
      <statement>Settings offers five chart sizes from 0.85x to 1.15x in 7.5% steps, persisted per device in localStorage ccm-chart-size; chords and lyrics scale together.</statement>
      <evidence kind="code" ref="app/src/lib/chartDisplay.js:1-8"/>
      <evidence kind="doc" ref="README.md:279-283"/>
      <evidence kind="test" ref="app/test/e2e/chart-display-size.spec.js:5"/>
    </requirement>
    <!-- Setlists -->
    <requirement id="FR-046" priority="unset" source="codebase" confidence="confirmed">
      <title>Create setlist</title>
      <statement>The user creates a setlist with a required name, optional date-only gig date and optional notes.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:40-55 validateMetadata, :123-131"/>
      <evidence kind="code" ref="app/src/views/SetlistListView.jsx:21-47"/>
      <evidence kind="doc" ref="README.md:243-244"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:9"/>
    </requirement>
    <requirement id="FR-047" priority="unset" source="codebase" confidence="confirmed">
      <title>Edit setlist metadata</title>
      <statement>The user edits name, date and notes; blank date or notes clears them; a blank name is rejected.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:40-55"/>
      <evidence kind="code" ref="app/src/setlistMutations.js:16"/>
      <evidence kind="doc" ref="README.md:251-253"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:15"/>
    </requirement>
    <requirement id="FR-048" priority="unset" source="codebase" confidence="confirmed">
      <title>Delete setlist</title>
      <statement>Deleting a setlist asks for confirmation and removes the setlist and its entries; songs stay in the library.</statement>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:109-122"/>
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:126 ON DELETE CASCADE"/>
      <evidence kind="doc" ref="README.md:254-255"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js"/>
    </requirement>
    <requirement id="FR-049" priority="unset" source="codebase" confidence="confirmed">
      <title>Add entry, duplicates allowed</title>
      <statement>The user adds any song, including one already in the setlist, as an entry with optional key override, capo override (0 to 11) and note; it is appended at the end.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:148-160"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:168-189,304"/>
      <evidence kind="doc" ref="README.md:245-247"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:572"/>
    </requirement>
    <requirement id="FR-050" priority="unset" source="codebase" confidence="confirmed">
      <title>Key override validation</title>
      <statement>A setlist key override must be one of C, B#, C#, Db, D, D#, Eb, E, Fb, E#, F, F#, Gb, G, G#, Ab, A, A#, Bb, B, Cb with optional m, else 400; song key fields have no such validation.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:5-6,73"/>
      <evidence kind="code" ref="app/src/setlistMutations.js:1-5,42-46"/>
      <evidence kind="doc" ref="README.md:257-260"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:307"/>
    </requirement>
    <requirement id="FR-051" priority="unset" source="codebase" confidence="confirmed">
      <title>Reorder</title>
      <statement>The user moves entries up or down; the full order is saved atomically and must list every current entry exactly once, else 400.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:179-193"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:193-207"/>
      <evidence kind="doc" ref="README.md:248-249"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:340"/>
    </requirement>
    <requirement id="FR-052" priority="unset" source="codebase" confidence="confirmed">
      <title>Remove entry</title>
      <statement>The user removes an entry and the remaining entries close the position gap.</statement>
      <evidence kind="code" ref="app/server/setlistMutations.js:170-178"/>
      <evidence kind="doc" ref="README.md:248-249"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js"/>
    </requirement>
    <requirement id="FR-053" priority="unset" source="codebase" confidence="confirmed">
      <title>Edit entry</title>
      <statement>The user edits an entry's key override, capo override and note in place; blank key or capo clears the override; capo 0 is an explicit override.</statement>
      <evidence kind="code" ref="app/src/setlistMutations.js:35 buildSetlistEntryPayload"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:67-85 validateEntryPatch"/>
      <evidence kind="doc" ref="README.md:256-261"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:28"/>
    </requirement>
    <requirement id="FR-054" priority="unset" source="codebase" confidence="confirmed">
      <title>Entry overrides when performing</title>
      <statement>Opening a song from a setlist applies the entry's overrides, falling back field by field to the song's preferred key and default capo; swiping applies the destination entry's overrides.</statement>
      <evidence kind="code" ref="app/src/setlistOverrides.js:1-7"/>
      <evidence kind="code" ref="app/src/App.jsx:139-145"/>
      <evidence kind="doc" ref="README.md:263-265"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:15"/>
    </requirement>
    <requirement id="FR-055" priority="unset" source="codebase" confidence="confirmed">
      <title>Save to setlist</title>
      <statement>In setlist context, Save to setlist stores the displayed key and capo on that entry only; song defaults and chart text are unchanged.</statement>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:161-180"/>
      <evidence kind="doc" ref="README.md:265-268"/>
      <evidence kind="test" ref="app/test/e2e/original-key.spec.js:4"/>
    </requirement>
    <requirement id="FR-056" priority="unset" source="codebase" confidence="code_only">
      <title>Setlist list order</title>
      <statement>Setlists list by gig date, newest first with undated last, then name; each row shows the date and song count.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:588-597 listSetlists"/>
      <evidence kind="code" ref="app/src/views/SetlistListView.jsx:113-128"/>
    </requirement>
    <!-- Offline and sync -->
    <requirement id="FR-057" priority="unset" source="codebase" confidence="confirmed">
      <title>Offline cache</title>
      <statement>After a successful sync, every song (with chart), every setlist with entries, and facets are cached in IndexedDB; search, filter, sort, chart reading and setlist reading work with no network.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:1056-1093 syncWithServer"/>
      <evidence kind="doc" ref="README.md:300-313"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:193"/>
    </requirement>
    <requirement id="FR-058" priority="unset" source="codebase" confidence="confirmed">
      <title>Offline song changes</title>
      <statement>Song create, edit, delete and Save key made offline are saved locally, shown immediately and queued.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:201 savePendingSong"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:238-270"/>
      <evidence kind="doc" ref="README.md:311"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:752"/>
    </requirement>
    <requirement id="FR-059" priority="unset" source="codebase" confidence="confirmed">
      <title>Offline setlist changes</title>
      <statement>Setlist create, metadata, delete, entry add, edit, remove and reorder made offline are saved locally, shown immediately and queued; unsent metadata and same-entry edits fold together, an unsent create plus delete cancels both, and only the latest unsent reorder is kept.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:438 queueSetlistMutation"/>
      <evidence kind="code" ref="app/src/setlistQueue.js:1 enqueueSetlistOperation"/>
      <evidence kind="doc" ref="README.md:236-237,312"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:545"/>
    </requirement>
    <requirement id="FR-060" priority="unset" source="codebase" confidence="confirmed">
      <title>Temporary local IDs</title>
      <statement>Records created offline get local-{uuid} IDs; on sync they map to server IDs, and queued or cached setlist entries that reference them are rewritten.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:363-366,748-810,889-940"/>
      <evidence kind="doc" ref="README.md:322-323"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:642"/>
    </requirement>
    <requirement id="FR-061" priority="unset" source="codebase" confidence="code_only">
      <title>Sync triggers</title>
      <statement>Sync runs when the app starts online, when the browser goes from offline to online, on Sync now, and after each online song or setlist change.</statement>
      <evidence kind="code" ref="app/src/hooks.js:271 useSync (auto-sync effect at :314)"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:65-75"/>
      <evidence kind="doc" ref="README.md:315-317"/>
    </requirement>
    <requirement id="FR-062" priority="unset" source="codebase" confidence="confirmed">
      <title>Push then pull</title>
      <statement>Sync pushes queued songs, then setlist operations, then pulls GET /api/export and GET /api/setlists and replaces the cache, keeping local records that still have queued work; a failed push suppresses the pull.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:1056-1073,137-157,395-417"/>
      <evidence kind="doc" ref="README.md:315-317"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:30"/>
    </requirement>
    <requirement id="FR-063" priority="unset" source="codebase" confidence="confirmed">
      <title>Server wins</title>
      <statement>Given a queued change answered 409 or 404 (and, for song update or delete, 400), the device discards it, keeps the server copy, and records a conflict notice that Settings shows and that survives reload; for a setlist the whole aggregate's queued work is discarded.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:873-881,1034-1040,942-974"/>
      <evidence kind="doc" ref="docs/AGENTS.md Recorded decisions (Conflict policy)"/>
      <evidence kind="doc" ref="README.md:319-321"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:545"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:648"/>
    </requirement>
    <requirement id="FR-064" priority="unset" source="codebase" confidence="confirmed">
      <title>Rejected local create stops sync</title>
      <statement>Given a queued local song create answered with 400, sync stops and the create stays queued.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:875-877"/>
      <evidence kind="doc" ref="docs/FOUND_BUGS.md #9"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:697"/>
    </requirement>
    <requirement id="FR-065" priority="unset" source="codebase" confidence="confirmed">
      <title>Version tokens</title>
      <statement>Version tokens are UTC timestamps with exactly six fractional digits, compared as exact strings; a missing or other-format token on song update or delete or setlist mutation gets 400; a stale one gets 409 (SONG_VERSION_CONFLICT for songs).</statement>
      <evidence kind="code" ref="app/server/db_ext.js:23-53,227,342"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:7,23-33"/>
      <evidence kind="code" ref="app/db/migrations/0002_monotonic_song_version.sql:4-6"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-063, FR-111"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:202"/>
    </requirement>
    <requirement id="FR-066" priority="unset" source="codebase" confidence="confirmed">
      <title>Idempotent writes</title>
      <statement>Song update and every setlist mutation require an operation_id UUID (400 otherwise); song create accepts one optionally; a replay returns the stored response (song update adds X-Operation-Replayed: true); reuse with a different body gets 409; song delete carries no operation_id.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:167-181,239-256"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:94-120"/>
      <evidence kind="code" ref="app/server/server.js:99,104-112"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-064"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:642"/>
    </requirement>
    <requirement id="FR-067" priority="unset" source="codebase" confidence="code_only">
      <title>Delete of a missing song</title>
      <statement>Given DELETE /api/songs/:id with a valid token for a song that no longer exists, the server returns {ok:true}.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:352-359"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2 DELETE /api/songs/:id"/>
    </requirement>
    <requirement id="FR-068" priority="unset" source="codebase" confidence="confirmed">
      <title>Cache-first display</title>
      <statement>Given a cached library, the Songs list and charts display from cache before any network response, then reconcile with the server copy.</statement>
      <evidence kind="code" ref="app/src/lib/songLoading.js loadChartSong"/>
      <evidence kind="code" ref="app/src/hooks.js:56-135"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-066"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:109"/>
    </requirement>
    <requirement id="FR-069" priority="unset" source="codebase" confidence="code_only">
      <title>One sync at a time across tabs</title>
      <statement>Where the browser has Web Locks, only one tab syncs at a time; without them sync runs unlocked.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:1047-1052 withSyncLock"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-067"/>
    </requirement>
    <requirement id="FR-070" priority="unset" source="codebase" confidence="confirmed">
      <title>Settings sync panel</title>
      <statement>Settings shows Online or Offline (browser connectivity), last-synced time, pending song and setlist change counts, replaced-change counts, the last sync error and Sync now; library totals show only when online.</statement>
      <evidence kind="code" ref="app/src/views/SettingsView.jsx:13-17,82-170"/>
      <evidence kind="doc" ref="README.md:295-296"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:1121"/>
    </requirement>
    <requirement id="FR-071" priority="unset" source="codebase" confidence="code_only">
      <title>Conflict notices are cumulative</title>
      <statement>Conflict notices are appended (deduplicated by entity, id and operation) and never cleared by the app.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:976-993 appendConflictNotices"/>
      <evidence kind="code" ref="app/src/hooks.js:271 useSync (reads last_sync_conflicts)"/>
    </requirement>
    <requirement id="FR-072" priority="unset" source="codebase" confidence="confirmed">
      <title>Offline creation time</title>
      <statement>A song created offline sorts by its local creation time until sync, then by the server's creation time.</statement>
      <evidence kind="code" ref="app/src/lib/offlineSongFields.js:2"/>
      <evidence kind="doc" ref="README.md:121-123"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:371"/>
    </requirement>
    <requirement id="FR-073" priority="unset" source="codebase" confidence="code_only">
      <title>Later editor save wins</title>
      <statement>Given two editors open on the same song, the later save replaces the earlier; fields are not merged.</statement>
      <evidence kind="code" ref="app/src/lib/cache.js:201-263 savePendingSong"/>
      <evidence kind="doc" ref="README.md:323-324"/>
    </requirement>
    <!-- Definitions -->
    <requirement id="FR-074" priority="unset" source="codebase" confidence="confirmed">
      <title>Manage definitions</title>
      <statement>Settings, Manage Genres and Manage Vibes, lists one category's definitions with song counts; the last list is cached for offline viewing.</statement>
      <evidence kind="code" ref="app/src/components/TagDefinitionManager.jsx:36-109"/>
      <evidence kind="code" ref="app/server/db_ext.js:443-453"/>
      <evidence kind="doc" ref="README.md:284-286"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:8"/>
    </requirement>
    <requirement id="FR-075" priority="unset" source="codebase" confidence="confirmed">
      <title>Definition changes are online-only</title>
      <statement>Creating, renaming and deleting definitions need a server response; offline or with the server unreachable, those controls are disabled with a message.</statement>
      <evidence kind="code" ref="app/src/components/TagDefinitionManager.jsx:26,41-58"/>
      <evidence kind="code" ref="app/server/server.js:41-59"/>
      <evidence kind="doc" ref="README.md:288-291"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:78"/>
    </requirement>
    <requirement id="FR-076" priority="unset" source="codebase" confidence="confirmed">
      <title>Delete an in-use definition</title>
      <statement>Deleting a definition requires mode remove or reassign (to another definition in the same category) and the current affected-song count (409 if it changed); affected songs' versions advance.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:471-584 mutateTagDefinition"/>
      <evidence kind="doc" ref="README.md:291-295"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:78"/>
    </requirement>
    <requirement id="FR-077" priority="unset" source="codebase" confidence="code_only">
      <title>Primary after definition removal</title>
      <statement>Given remove-mode deletion of a song's primary Genre, the song's remaining Genre with the lowest genre_id becomes primary; reassigning a primary to a Genre the song already has as secondary makes that one primary.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:537-568"/>
    </requirement>
    <requirement id="FR-078" priority="unset" source="codebase" confidence="confirmed">
      <title>Definition names</title>
      <statement>Definition names are trimmed with whitespace runs collapsed, 1 to 120 characters, unique per category ignoring case (duplicate create gets 409); a Genre and a Vibe may share a name.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:433-441,466"/>
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:21,27"/>
      <evidence kind="doc" ref="README.md:286-288"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:234"/>
    </requirement>
    <!-- Platform -->
    <requirement id="FR-079" priority="unset" source="codebase" confidence="confirmed">
      <title>Installable offline shell</title>
      <statement>The app is an installable PWA whose precached shell opens offline; navigation falls back to index.html except /api paths.</statement>
      <evidence kind="code" ref="app/vite.config.js:50-86"/>
      <evidence kind="doc" ref="README.md:325-326"/>
      <evidence kind="test" ref="app/test/e2e/app-shell.spec.js:3"/>
    </requirement>
    <requirement id="FR-080" priority="unset" source="codebase" confidence="confirmed">
      <title>Health check</title>
      <statement>GET /healthz returns 200 {"status":"ok"} when the database answers, otherwise 503 {"status":"db_unavailable"}.</statement>
      <evidence kind="code" ref="app/server/server.js:29-36"/>
      <evidence kind="doc" ref="README.md:739-740"/>
      <evidence kind="test" ref="app/test/t11-runner.cjs"/>
    </requirement>
    <requirement id="FR-081" priority="unset" source="codebase" confidence="confirmed">
      <title>Library stats</title>
      <statement>GET /api/stats returns totalSongs, totalTags (Genres plus Vibes) and totalSetlists.</statement>
      <evidence kind="code" ref="app/server/db_ext.js:624-632"/>
      <evidence kind="doc" ref="README.md:740"/>
      <evidence kind="test" ref="app/test/unit/t11MainCounts.test.js"/>
    </requirement>
    <requirement id="FR-082" priority="unset" source="codebase" confidence="confirmed">
      <title>Migrations at startup</title>
      <statement>On start the server applies pending NNNN_name.sql migrations in order, each in its own transaction under an advisory lock, before listening; it refuses a database with application tables and no recorded migrations, unknown or out-of-order recorded versions, and incompatible bookkeeping.</statement>
      <evidence kind="code" ref="app/server/migrationRunner.js:6-31,89-160"/>
      <evidence kind="code" ref="app/server/server.js:146-156"/>
      <evidence kind="doc" ref="README.md:59-61"/>
      <evidence kind="test" ref="app/test/unit/migrationRunner.test.js:61"/>
    </requirement>
    <requirement id="FR-083" priority="unset" source="codebase" confidence="confirmed">
      <title>API error shape</title>
      <statement>API errors are JSON {error, code?, category?}; a 500 returns "Internal error" and hides the message.</statement>
      <evidence kind="code" ref="app/server/server.js:135-143"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs"/>
    </requirement>
    <requirement id="FR-084" priority="unset" source="codebase" confidence="code_only">
      <title>SPA fallback</title>
      <statement>Any non-/api GET that is not a static file returns the app shell index.html.</statement>
      <evidence kind="code" ref="app/server/server.js:130-132"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2"/>
    </requirement>
    <!-- Pipeline: parse -->
    <requirement id="FR-085" priority="unset" source="codebase" confidence="confirmed">
      <title>Batch parse outputs</title>
      <statement>Given a folder of .docx files (Word lock files skipped), batch_parse writes songs.json, report.json and, with --per-doc, one JSON per document; --strict exits 1 on any document failure; no documents exits 2.</statement>
      <evidence kind="code" ref="pipeline/batch_parse.py:91-205"/>
      <evidence kind="doc" ref="README.md:389-398"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_parser_extracts_metadata_and_song_boundaries"/>
    </requirement>
    <requirement id="FR-086" priority="unset" source="codebase" confidence="confirmed">
      <title>Song boundaries</title>
      <statement>Only a nonempty Word outline heading starts a song; the heading supplies title, artist and key; missing values stay blank, not inferred.</statement>
      <evidence kind="code" ref="pipeline/chart_parser.py:481 parse_title, :1143 parse_songs"/>
      <evidence kind="doc" ref="README.md §How the parser reads Word documents (570-673)"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_only_effective_outline_headings_start_songs"/>
    </requirement>
    <requirement id="FR-087" priority="unset" source="codebase" confidence="confirmed">
      <title>Alternate-key headings</title>
      <statement>A heading key written D (E) means written in D, alternate key E, capo 2; an underivable pair is a blocking diagnostic.</statement>
      <evidence kind="code" ref="pipeline/chart_parser.py:443-458 _capo_for_keys"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-081"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_parenthesized_heading_key_sets_capo_without_becoming_artist"/>
    </requirement>
    <requirement id="FR-088" priority="unset" source="codebase" confidence="confirmed">
      <title>Opening metadata</title>
      <statement>Opening Capo N, key-BPM and orig key fields before the chart body fill capo, original key and BPM; conflicting values are a blocking diagnostic.</statement>
      <evidence kind="code" ref="pipeline/chart_parser.py:636-664,795 extract_opening_metadata"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-082"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_conflicting_opening_metadata_stays_visible_and_blocks_loader"/>
    </requirement>
    <requirement id="FR-089" priority="unset" source="codebase" confidence="confirmed">
      <title>Primary Genre provenance</title>
      <statement>Each parsed song carries primary_genre from the document's cover page, else the filename stem, with primary_genre_source cover_page or filename_fallback.</statement>
      <evidence kind="code" ref="pipeline/batch_parse.py:38-45,118-128"/>
      <evidence kind="doc" ref="README.md:526-529"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_primary_genre_provenance_is_explicit"/>
    </requirement>
    <!-- Pipeline: load -->
    <requirement id="FR-090" priority="unset" source="codebase" confidence="confirmed">
      <title>Loader preflight</title>
      <statement>Before any database connection, the loader rejects the whole batch for a missing or other parser_diagnostics_version, malformed warnings, any of the four blocking warning codes, a missing or non-text chart_source, a chart_source whose reparse differs from chart_content (strict, confidence included), or a primary Genre without valid provenance.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:108-165,803-812"/>
      <evidence kind="doc" ref="README.md:545-563"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_cli_preflight_rejects_before_database_connection"/>
    </requirement>
    <requirement id="FR-091" priority="unset" source="codebase" confidence="conflict">
      <title>Per-song validation blocks the batch</title>
      <statement>Given a song with blank title or artist, a duplicate identity, a cross-source input collision, or out-of-range bpm, release_year or capo, the loader opens the database connection, plans, then reports the batch as blocked and writes nothing.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:168-256,545-546,674-675,813-816"/>
      <evidence kind="doc" ref="README.md:545,564-565"/>
    </requirement>
    <requirement id="FR-092" priority="unset" source="codebase" confidence="confirmed">
      <title>Dry-run preview</title>
      <statement>--dry-run plans in a REPEATABLE READ read-only transaction and prints counts and identities for inserts, updates, unchanged songs, conflicts, held songs, songs missing from the document, baselines to record, collisions, unresolved categories and failures; it never prints chart text.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:664-678,735-746"/>
      <evidence kind="doc" ref="README.md:476-481"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_reimport_updates_only_what_the_document_changed_and_keeps_app_edits_and_enrichment"/>
    </requirement>
    <requirement id="FR-093" priority="unset" source="codebase" confidence="confirmed">
      <title>Chart diff file</title>
      <statement>Chart differences for updates and conflicts are written to update-diff-{UTC stamp}.txt beside songs.json, on dry runs and loads; no file is written when there are none.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:714-732,822-824"/>
      <evidence kind="doc" ref="README.md:479-480"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_chart_differences_go_to_a_private_file_and_an_unchanged_run_writes_none"/>
    </requirement>
    <requirement id="FR-094" priority="unset" source="codebase" confidence="confirmed">
      <title>Song matching</title>
      <statement>Songs match on title and artist ignoring case, curly versus straight quotes, dash style and repeated spaces, plus exact source_document (NULL matches NULL); the same title and artist from another source, or multiple matches, block the batch.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:58-62,89-91,489-525"/>
      <evidence kind="doc" ref="README.md:483-490"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_match_key_ignores_case_quote_and_dash_style_and_spacing"/>
    </requirement>
    <requirement id="FR-095" priority="unset" source="codebase" confidence="confirmed">
      <title>Three-way update</title>
      <statement>Given a matched song, each of title, written key, original key, alternate key, capo, BPM, BeatBuddy structure and chart text (with its structure) is updated only when the document changed since the stored baseline and the library still equals the baseline; with no baseline a blank document value leaves the library alone; preferred key, release year, secondary Genres, Vibes, setlists and the song ID are never changed.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:41-44,360-396,637-648"/>
      <evidence kind="doc" ref="README.md:491-511"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_three_way_merge_rules"/>
    </requirement>
    <requirement id="FR-096" priority="unset" source="codebase" confidence="confirmed">
      <title>Conflicts and take-document</title>
      <statement>When document and library both moved from the baseline to different values, the library value is kept and reported on every run; --take-document IDs take the document's values for those songs; named IDs with no conflict are reported.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:390-395,426-429,526,744-746"/>
      <evidence kind="doc" ref="README.md:512-514"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_conflict_keeps_the_library_until_the_song_is_named"/>
    </requirement>
    <requirement id="FR-097" priority="unset" source="codebase" confidence="confirmed">
      <title>Held renames</title>
      <statement>A new document song sharing a title, an artist or the chart with a song of the same document that the document no longer contains is held and reported, not inserted; --add-held inserts it.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:399-411,534-540"/>
      <evidence kind="doc" ref="README.md:515-517"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_respelled_title_updates_in_place_and_a_new_title_is_held_as_a_possible_rename"/>
    </requirement>
    <requirement id="FR-098" priority="unset" source="codebase" confidence="confirmed">
      <title>Removed songs</title>
      <statement>Library songs of an imported document that the document no longer contains are reported and never deleted.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:529-533"/>
      <evidence kind="doc" ref="README.md:518"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_songs_removed_from_a_document_are_reported_and_never_deleted"/>
    </requirement>
    <requirement id="FR-099" priority="unset" source="codebase" confidence="confirmed">
      <title>Primary Genre on update</title>
      <statement>A matched song with no primary Genre gets the document's Genre as primary when it matches a managed Genre, by adding or promoting; an existing primary is never replaced.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:436-445,650-661"/>
      <evidence kind="doc" ref="README.md:509-511"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_missing_primary_genre_is_set_from_the_document_and_an_existing_one_is_never_replaced"/>
    </requirement>
    <requirement id="FR-100" priority="unset" source="codebase" confidence="confirmed">
      <title>Inserts and categories</title>
      <statement>New songs are inserted with artists reused case-insensitively or created; only existing Genre and Vibe definitions are assigned (never created or renamed); the parsed primary Genre becomes primary when it resolves; unresolved labels are reported and skipped.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:463-487,584-626"/>
      <evidence kind="doc" ref="README.md:524-533"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_insert_only_loader_preview_skip_collisions_atomicity_and_concurrency"/>
    </requirement>
    <requirement id="FR-101" priority="unset" source="codebase" confidence="confirmed">
      <title>Import baselines</title>
      <statement>What the document said is stored per song in song_import_baselines on insert and update; --record-baseline only records baselines, changes no song, and refuses --enrich, --take-document and --add-held; a missing baseline table stops the import with a message to restart the app.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:314-320,418-423,629-634,788-794"/>
      <evidence kind="code" ref="app/db/migrations/0005_song_import_baselines.sql:4-8"/>
      <evidence kind="doc" ref="README.md:519-524"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_baselines_can_be_recorded_for_existing_songs_without_changing_them"/>
    </requirement>
    <requirement id="FR-102" priority="unset" source="codebase" confidence="confirmed">
      <title>Atomic load</title>
      <statement>A load commits all inserts, updates and baseline writes in one transaction or none; rerunning an unchanged document changes no row.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:689-706"/>
      <evidence kind="doc" ref="README.md:540-543"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_failure_rolls_back_updates_and_inserts_together"/>
    </requirement>
    <requirement id="FR-103" priority="unset" source="codebase" confidence="tested">
      <title>Suppressed error details</title>
      <statement>On a load or enrichment failure the loader prints only the SQLSTATE or exception type, never row content.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:757-761,839-847"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_cli_jsonb_failure_suppresses_chart_content_context"/>
    </requirement>
    <requirement id="FR-104" priority="unset" source="codebase" confidence="code_only">
      <title>Import advances versions</title>
      <statement>A loader update, including a primary-Genre-only change, advances the song's updated_at so devices re-sync it.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:647-661"/>
      <evidence kind="doc" ref="README.md:522-523"/>
    </requirement>
    <!-- Pipeline: enrich -->
    <requirement id="FR-105" priority="unset" source="codebase" confidence="confirmed">
      <title>Enrichment scope</title>
      <statement>Given --enrich and a committed load, enrichment runs over every song whose source_document is in songs.json; --enrich with --dry-run is refused; an enrichment failure leaves the load committed.</statement>
      <evidence kind="code" ref="pipeline/load_songs.py:749-761,788-790,825-826"/>
      <evidence kind="doc" ref="README.md:431-434"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_loader_enriches_only_when_asked_and_only_after_a_committed_load"/>
    </requirement>
    <requirement id="FR-106" priority="unset" source="codebase" confidence="confirmed">
      <title>Fill only gaps</title>
      <statement>Enrichment fills only NULL release_year, original_key and bpm, re-checked under a row lock, and never overwrites a value.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:420-446"/>
      <evidence kind="doc" ref="README.md:436-441"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_scratch_database_write_never_overwrites_a_value_or_category_filled_meanwhile"/>
    </requirement>
    <requirement id="FR-107" priority="unset" source="codebase" confidence="confirmed">
      <title>Enrichment label rules</title>
      <statement>Vibes are added only to a song with none (at most ENRICH_MAX_VIBES, default 3); Genres only to a song with no non-primary Genre, up to ENRICH_MAX_GENRES (default 3) in total counting the primary, as non-primary; only managed names are used.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:298-326,449-478"/>
      <evidence kind="doc" ref="README.md:436-441"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_a_song_whose_only_genre_is_its_primary_gets_secondary_genres_up_to_three_in_total"/>
    </requirement>
    <requirement id="FR-108" priority="unset" source="codebase" confidence="confirmed">
      <title>Gemini request content</title>
      <statement>Each song needing data gets one Gemini call (model gemini-3.1-flash-lite) carrying only title, artist, the missing field names and allowed Genre and Vibe names; chart text is never read or sent; the key goes only in the x-goog-api-key header.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:44-45,69-76,227-245,367"/>
      <evidence kind="doc" ref="README.md:442-450"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_requests_carry_identity_and_managed_names_only"/>
    </requirement>
    <requirement id="FR-109" priority="unset" source="codebase" confidence="tested">
      <title>Gemini value validation</title>
      <statement>Gemini values are kept only if valid: year an integer 1 to 32767, BPM rounded into 1 to 300, key one of 21 names with major or minor.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:192-208"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_invalid_gemini_values_are_not_kept"/>
    </requirement>
    <requirement id="FR-110" priority="unset" source="codebase" confidence="confirmed">
      <title>Enrichment limits</title>
      <statement>A run stops calling Gemini after ENRICH_GEMINI_CAP calls (default 1000) or 3 consecutive failures, and without GEMINI_API_KEY makes no request; unfilled songs are reported.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:79-109,353-380"/>
      <evidence kind="doc" ref="README.md:451-453"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_gemini_cap_stops_calls_and_reports_the_remaining_songs"/>
    </requirement>
    <requirement id="FR-111" priority="unset" source="codebase" confidence="confirmed">
      <title>Provider bounds</title>
      <statement>A request body over 16,384 bytes is not sent; output is capped at 1,024 tokens; responses over 1 MiB are rejected; the timeout is 20 s.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:46-49,85,178-182,362"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md NFR-011"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_gemini_requests_use_the_twenty_second_timeout_and_bounds"/>
    </requirement>
    <requirement id="FR-112" priority="unset" source="codebase" confidence="confirmed">
      <title>Enrichment report</title>
      <statement>Each run writes a new enrichment-report-{UTC stamp}.txt beside songs.json listing filled and unfilled fields with reasons; nothing reads it back.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:501-532"/>
      <evidence kind="doc" ref="README.md:454-456"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_the_report_distinguishes_no_usable_labels_from_an_unusable_answer"/>
    </requirement>
    <requirement id="FR-113" priority="unset" source="codebase" confidence="confirmed">
      <title>Rerun is a no-op when complete</title>
      <statement>Given a document whose songs have no gaps, enrichment makes no requests and no changes.</statement>
      <evidence kind="code" ref="pipeline/enrich_songs.py:308-309"/>
      <evidence kind="doc" ref="README.md:432-434"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_a_complete_song_makes_no_requests"/>
    </requirement>
    <!-- Operations -->
    <requirement id="FR-114" priority="unset" source="codebase" confidence="code_only">
      <title>One-command import</title>
      <statement>scripts/import-documents builds the pipeline image, parses pipeline/docs and prints the dry run; with -Apply or --apply it takes a backup (stopping if it fails), then loads with --enrich, or with --record-baseline and no enrichment.</statement>
      <evidence kind="code" ref="scripts/import-documents.ps1:33-51"/>
      <evidence kind="code" ref="scripts/import-documents.sh"/>
      <evidence kind="doc" ref="README.md:423-428"/>
    </requirement>
    <requirement id="FR-115" priority="unset" source="codebase" confidence="confirmed">
      <title>Backup</title>
      <statement>scripts/backup writes a pg_dump custom archive to backups/{DB}-YYYYMMDD-HHMMSS.dump, succeeds only if it is nonempty and pg_restore --list passes, and keeps the newest 14 per database by default.</statement>
      <evidence kind="code" ref="scripts/backup.sh:9,22-31"/>
      <evidence kind="code" ref="scripts/backup.ps1:3,39"/>
      <evidence kind="doc" ref="README.md:676"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:266"/>
    </requirement>
    <requirement id="FR-116" priority="unset" source="codebase" confidence="confirmed">
      <title>Restore</title>
      <statement>scripts/restore refuses without --yes or -Force, validates the archive, takes a safety backup (stopping if it fails), then runs pg_restore --clean --if-exists --exit-on-error.</statement>
      <evidence kind="code" ref="scripts/restore.sh:16-29"/>
      <evidence kind="doc" ref="README.md:688"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:266"/>
    </requirement>
    <requirement id="FR-117" priority="unset" source="codebase" confidence="code_only">
      <title>Safety backups follow normal retention</title>
      <statement>A restore's safety backup uses the ordinary name pattern and is pruned by later default backups.</statement>
      <evidence kind="code" ref="scripts/restore.sh:27"/>
      <evidence kind="code" ref="scripts/backup.sh:30"/>
      <evidence kind="doc" ref="README.md:688-690"/>
    </requirement>
    <!-- Documented, not achieved -->
    <requirement id="FR-118" priority="unset" source="codebase" confidence="doc_only">
      <title>Full corpus imported</title>
      <statement>The full library (about 2,000 charts in about 30 documents) is loaded with no duplicates after a second load, and at least 95% of 50 hand-checked songs render correctly.</statement>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-099 (TASKS T14)"/>
      <evidence kind="doc" ref="README.md:1094"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md 2026-12-12 entry (122 songs, Lite.docx only)"/>
    </requirement>
    <requirement id="FR-119" priority="unset" source="codebase" confidence="doc_only">
      <title>Physical tablet acceptance</title>
      <statement>The physical-tablet checklist passes: install, airplane-mode relaunch, offline search, open, transpose, capo, tag edit, and reconnect sync.</statement>
      <evidence kind="doc" ref="docs/ANDROID_SETUP.md §Real-device acceptance checklist"/>
      <evidence kind="doc" ref="README.md:1094-1095"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="false">
      PostgreSQL schema, migrations 0001-0005 (immutable, applied by the app). Tables: artists, genres, vibes (unique lower(name)); songs (title NOT NULL, artist_id, original_key, performance_key, preferred_key, alt_key, capo_fret smallint 0-11 default 0, bpm smallint gt 0, release_year smallint, bb_structure, chart_content jsonb NOT NULL, chart_source text NULL, source_document, created_at, updated_at); song_genres (PK song_id, genre_id; is_primary; one primary per song; cascade); song_vibes; setlists (name, gig_date date, notes); setlist_songs (PK setlist_id, position; id bigint identity unique; transposed_key; capo_fret 0-11 or NULL; notes; cascade); mutation_receipts (operation_id uuid PK, request_hash, entity_type song or setlist, resource_id, response jsonb; kept after resource delete, never pruned); song_enrichment_runs (no current reader or writer); song_import_baselines (song_id PK cascade, fields jsonb); schema_migrations (version varchar(4) PK, name, applied_at). Triggers: songs and setlists updated_at advance by at least 1 microsecond on each update; any setlist_songs change bumps the parent setlist.
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:11-151"/>
      <evidence kind="code" ref="app/db/migrations/0003_setlist_mutation_contract.sql:1-47"/>
      <evidence kind="code" ref="app/db/migrations/0005_song_import_baselines.sql:4-8"/>
      <evidence kind="code" ref="app/server/migrationRunner.js:101-115"/>
    </contract>
    <contract id="DC-02" external="true">
      HTTP JSON API, same origin, consumed by the PWA including older builds cached on devices. GET /healthz; GET /api/tags [{id g/v/e+n, name, category Genre, Feel (Vibes) or Era, song_count}]; GET/POST /api/tag-definitions; PUT and DELETE /api/tag-definitions/:category/:id (category Genre or Vibe; DELETE body {mode remove or reassign, replacement_id?, expected_song_count}); GET /api/stats {totalSongs,totalTags,totalSetlists}; GET /api/export {exported_at, facets {genres,vibes,artists,eras}, songs [full song]}; GET /api/songs {songs:[list row, no chart]}; GET/POST/PUT/DELETE /api/songs[/:id]; POST /api/setlists/mutations {operation_id, type create, metadata, delete, entry_add, entry_edit, entry_remove or reorder, setlist_id, base_updated_at, payload}; GET /api/setlists, /api/setlists/:id. Song responses carry alias fields chart_written_key, default_capo, beatbuddy_structure, feel, genre beside the column names, and updated_at as YYYY-MM-DDTHH:MM:SS.ffffffZ. Setlist entries carry entry_id as a string. Error codes clients branch on: 400 INVALID_TAG_INPUT, 422 UNKNOWN_TAG_DEFINITION, 422 AMBIGUOUS_TAG_DEFINITION, 409 SONG_VERSION_CONFLICT; header X-Operation-Replayed. No query parameters; no other routes.
      <evidence kind="code" ref="app/server/server.js:29-132"/>
      <evidence kind="code" ref="app/server/db_ext.js:106-118 mapSongOut"/>
      <evidence kind="code" ref="app/src/lib/api.js:49-81"/>
    </contract>
    <contract id="DC-03" external="false">
      chart_content JSON: {sections:[{label, lines:[line]}]}; lyric {type:"lyric", text, chords:[{sym, pos}], confidence}; progression {type:"progression", chords:[symbol strings], repeat?, note?}; raw {type:"raw", text, paired_to_next?, chord_spans?:[{symbol,start,end}]}; repeat {type:"repeat", ref, times?}; spacer {type:"spacer"}. pos is a zero-based UTF-16 column. Produced identically by the JS and Python parsers; stored in songs and in device IndexedDB.
      <evidence kind="code" ref="app/server/chartParser.js:15-18,217,230,394-410"/>
      <evidence kind="code" ref="pipeline/chart_parser.py:888,911"/>
      <evidence kind="code" ref="app/transpose.js:70-87"/>
    </contract>
    <contract id="DC-04" external="true">
      chart_source ordinary chart text, authored by the user and derived from Word: [Section] or bare section names, chord line over lyric line (spacing positions chords), inline {C} chords, progressions with repeat counts, (Chorus) x2 markers, tab lines, blank-line spacing. The generated CCM format is not accepted.
      <evidence kind="code" ref="app/server/chartParser.js:254 parseChartBody"/>
      <evidence kind="code" ref="pipeline/load_songs.py:146-163"/>
    </contract>
    <contract id="DC-05" external="false">
      Device storage, persisted across app updates. IndexedDB chart-manager version 1: stores songs (key id; indexes title, artist, genre), setlists (key id), meta (key key). Meta keys: pending_mutations, last_synced, last_sync_conflicts, facets, song_id_redirects, setlist_id_redirects, entry_id_redirects, managed_tag_definitions. Queue entries: song {entity, id, op_id, local_revision, sent?, sent_payload?, sent_revision?, rejected_code?, rejected_category?}; setlist {entity, setlist_id, type, payload, base_updated_at, op_id, local_revision, sent?}. Local records carry _sync, _pending, _local, _deleted. localStorage: ccm-theme-preference, ccm-chart-size, ccm-song-sort, ccm-invalidated-song:{id}. BroadcastChannel ccm-cache-change; Web Lock ccm-offline-sync.
      <evidence kind="code" ref="app/src/lib/cache.js:12-57,111-121,229,452"/>
      <evidence kind="code" ref="app/src/lib/songLoading.js:2"/>
      <evidence kind="code" ref="app/src/lib/songSort.js:12"/>
    </contract>
    <contract id="DC-06" external="false">
      songs.json (batch_parse to load_songs): array of {title, artist, performance_key, original_key, alt_key, capo_fret, bpm, bb_structure, primary_genre, primary_genre_source cover_page, filename_fallback or null, source_document, chart_content, chart_source, warnings:[{code, section, line, reason}], parser_diagnostics_version: 1}; loader also accepts additional_genres, vibes, release_year, preferred_key. Blocking codes: word_tab_placement_unresolved, plain_text_body_unresolved, opening_metadata_conflict, ordered_chord_token_unresolved.
      <evidence kind="code" ref="pipeline/chart_parser.py:1120-1136 Song"/>
      <evidence kind="code" ref="pipeline/batch_parse.py:118-128"/>
      <evidence kind="code" ref="pipeline/load_songs.py:108-165,195-204"/>
    </contract>
    <contract id="DC-07" external="false">
      report.json: {input_dir, docs_processed, docs_failed, total_songs, corpus_totals, docs, flagged_songs, failures}.
      <evidence kind="code" ref="pipeline/batch_parse.py:180-205"/>
    </contract>
    <contract id="DC-08" external="true">
      Operator text outputs in pipeline/parsed_out: update-diff-YYYYMMDD-HHMMSS.txt (contains chart text, private) and enrichment-report-YYYYMMDD-HHMMSS[-n].txt (identities and values only). Human-read; no program reads them.
      <evidence kind="code" ref="pipeline/load_songs.py:726-732"/>
      <evidence kind="code" ref="pipeline/enrich_songs.py:519-532"/>
    </contract>
    <contract id="DC-09" external="true">
      Gemini Interactions API: POST generativelanguage.googleapis.com/v1beta/interactions, header x-goog-api-key, body {model, input, system_instruction, store:false, response_format JSON schema, generation_config.max_output_tokens}; response expects status completed and one model_output step with one text part holding the JSON answer.
      <evidence kind="code" ref="pipeline/enrich_songs.py:44,227-267"/>
    </contract>
    <contract id="DC-10" external="true">
      Word .docx input in pipeline/docs: outline headings start songs; cover page may carry the Genre; filename stem is the fallback Genre; tabbed layouts read with Courier New cell geometry.
      <evidence kind="code" ref="pipeline/chart_parser.py:44-49,299 load_paragraphs,1647 parse_docx"/>
      <evidence kind="code" ref="pipeline/batch_parse.py:38-45"/>
    </contract>
    <contract id="DC-11" external="true">
      Backup archives: backups/{DB}-YYYYMMDD-HHMMSS.dump, pg_dump custom format; retention by that exact pattern.
      <evidence kind="code" ref="scripts/backup.sh:27-31"/>
    </contract>
    <contract id="DC-12" external="true">
      Configuration surface: DATABASE_URL, PORT (server); POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, DB_PORT (default 15432), APP_PORT (default 3000) (Compose); GEMINI_API_KEY, ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES (pipeline; Compose passes only GEMINI_API_KEY); VITE_API_URL (client build); CCM_T11_*, E2E_BASE_URL, E2E_SYSTEM_CHROME, PIPELINE_TEST_DATABASE (tests). Compose services db, app, pipeline (profile pipeline); volume pgdata.
      <evidence kind="code" ref="app/docker-compose.yml:10-67"/>
      <evidence kind="code" ref="app/.env.example"/>
      <evidence kind="code" ref="pipeline/enrich_songs.py:94-109"/>
      <evidence kind="code" ref="app/src/lib/api.js:18"/>
    </contract>
    <contract id="DC-13" external="true">
      PWA manifest generated by VitePWA: name Chart Manager, short_name Charts, start_url /, display standalone, root-relative icons 192 and 512 (512 maskable). Installed tablets key on this origin and start_url.
      <evidence kind="code" ref="app/vite.config.js:56-71"/>
    </contract>
  </data_contracts>
  <components>
    <component class="required" requirement="FR-080" ref="app/server/server.js">Express routes, static host, error handler, startup<evidence>Only server entry; Dockerfile CMD node server/server.js; every route has a caller in src/lib/api.js or the healthcheck</evidence></component>
    <component class="required" requirement="FR-057" ref="app/server/db.js:listSongs,exportAll,getFacets">Read queries for list, export and facets<evidence>listSongs used by server.js:78; exportAll by server.js:69; getFacets only via exportAll</evidence></component>
    <component class="required" requirement="FR-065" ref="app/server/db_ext.js:createSong,updateSongFull,deleteSong,getSongFull">Song CRUD with version checks and receipts<evidence>Called from server.js:83-108</evidence></component>
    <component class="incidental" requirement="FR-011" ref="app/server/db_ext.js:mapSongOut">Alias fields (chart_written_key, default_capo, beatbuddy_structure, feel, genre) duplicating column names<evidence>Client reads aliases (HomeView.jsx:142, SetlistView, ChartView); server accepts both spellings in EDITABLE (db_ext.js:134-148)</evidence></component>
    <component class="required" requirement="FR-076" ref="app/server/db_ext.js:listManagedTagDefinitions,createTagDefinition,mutateTagDefinition">Definition management<evidence>server.js:43-59; TagDefinitionManager.jsx via api.tagDefinitions</evidence></component>
    <component class="required" requirement="FR-010" ref="app/server/db_ext.js:getTags">Filter options with counts<evidence>server.js:37-39; hooks.js useTags</evidence></component>
    <component class="required" requirement="FR-017" ref="app/server/tagDefinitionNames.js">Name normalization and definition resolution with FOR SHARE row locks<evidence>Imported by db_ext.js:19-21; 422 codes asserted in e2e/tag-editing.spec.js:655</evidence></component>
    <component class="required" requirement="FR-059" ref="app/server/setlistMutations.js:applySetlistMutation">All setlist writes<evidence>server.js:115-117 is the only setlist write route</evidence></component>
    <component class="required" requirement="FR-082" ref="app/server/migrationRunner.js">Migration runner<evidence>server.js:147-149; unit/migrationRunner.test.js</evidence></component>
    <component class="incidental" requirement="FR-082" ref="app/server/migrate.js:main">npm run migrate CLI with --database<evidence>server/package.json migrate script; README.md:748-750; runMigrations also used by test/t11-runner.cjs</evidence></component>
    <component class="required" requirement="FR-027" ref="app/server/chartParser.js">Shared JS chart parser (UMD)<evidence>Required by db_ext.js:18; loaded in browser via /chartParser.js (index.html:31)</evidence></component>
    <component class="incidental" requirement="FR-033" ref="app/vite.config.js:bridgeSharedParserSource">Vite virtual-module bridge for the shared parser<evidence>Only mechanism serving the parser to the browser; unit/parserBridge.test.js</evidence></component>
    <component class="required" requirement="FR-066" ref="app/db/migrations/0003_setlist_mutation_contract.sql:mutation_receipts">Idempotency receipts<evidence>Read and written in db_ext.js:173,212,247,328 and setlistMutations.js:96,200</evidence></component>
    <component class="dead" requirement="none" ref="app/db/migrations/0004_song_enrichment_runs.sql">song_enrichment_runs table<evidence>grep for song_enrichment_runs outside migrations: no hits in app, pipeline, scripts or tests; its writer was deleted in 3e8df95</evidence></component>
    <component class="required" requirement="FR-101" ref="app/db/migrations/0005_song_import_baselines.sql">Import baselines table<evidence>load_songs.py:315,323-331,629-634</evidence></component>
    <component class="required" requirement="FR-011" ref="app/src/views">Home, Chart, Edit, SetlistList, Setlist, Settings views<evidence>All rendered from App.jsx:109-226</evidence></component>
    <component class="required" requirement="FR-074" ref="app/src/components/TagDefinitionManager.jsx">Definition manager screen<evidence>App.jsx:111-122</evidence></component>
    <component class="required" requirement="FR-008" ref="app/src/components/TagPanel.jsx">Filter panel<evidence>HomeView.jsx:98-105</evidence></component>
    <component class="dead" requirement="none" ref="app/src/components/TagPanel.jsx:24 ORDER entries Tempo and Vibe">Sort keys for categories no data source emits<evidence>getTags and buildCachedTagOptions emit only Genre, Feel, Era (db_ext.js:419-421; tagMutations.js:109-111)</evidence></component>
    <component class="required" requirement="FR-020" ref="app/src/components/ArtistAutocomplete.jsx">Artist combobox<evidence>EditView.jsx:349</evidence></component>
    <component class="required" requirement="FR-062" ref="app/src/lib/cache.js">IndexedDB cache, queue, push-then-pull sync, redirects, conflict log<evidence>Imported by hooks.js and every view; unit/offlineSync.test.js</evidence></component>
    <component class="incidental" requirement="FR-069" ref="app/src/lib/cache.js:1047 withSyncLock">Web Locks wrapper<evidence>Single caller syncWithServer; no test</evidence></component>
    <component class="incidental" requirement="FR-062" ref="app/src/lib/cache.js:19-33 BroadcastChannel ccm-cache-change">Cross-tab change notification<evidence>notifyCacheChange callers throughout cache.js; consumers via onCacheChange</evidence></component>
    <component class="required" requirement="FR-059" ref="app/src/setlistQueue.js">Setlist queue folding and ID resolution<evidence>Imported by cache.js:9-10; unit/setlistQueue.test.js</evidence></component>
    <component class="required" requirement="FR-053" ref="app/src/setlistMutations.js">Client setlist payload validation and error text<evidence>SetlistListView.jsx:5, SetlistView.jsx:7, ChartView.jsx:11</evidence></component>
    <component class="required" requirement="FR-054" ref="app/src/setlistOverrides.js">Starting key/capo and save target<evidence>ChartView.jsx:10</evidence></component>
    <component class="required" requirement="FR-002" ref="app/src/tagMutations.js">Local filtering, tag normalization, pending projections<evidence>hooks.js:9, cache.js:8, EditView.jsx:6</evidence></component>
    <component class="dead" requirement="none" ref="app/src/tagMutations.js:84-85 legacy tags filter; app/src/lib/cache.js:1110 query and tags params">Legacy name-list filter path<evidence>Only caller HomeView.jsx:14-17 passes q and tag_filters; no caller passes tags or query</evidence></component>
    <component class="required" requirement="FR-072" ref="app/src/lib/offlineSongFields.js">Offline created_at and primary-Genre projection<evidence>EditView.jsx:7, songSort.js:1</evidence></component>
    <component class="incidental" requirement="FR-068" ref="app/src/lib/songLoading.js">Cache-first chart loading with conditional cache writes and localStorage invalidation markers<evidence>hooks.js:138 useSong; unit/songLoading.test.js (40-plus FR-066 cases)</evidence></component>
    <component class="incidental" requirement="FR-068" ref="app/src/lib/latestRequestGate.js">Stale async result guard<evidence>Single caller hooks.js useSongs</evidence></component>
    <component class="dead" requirement="none" ref="app/src/hooks.js:176-189 useSong refresh">Refresh callback returned by useSong<evidence>Only consumer ChartView.jsx:35 destructures song, loading, loadError, setSong; docs/FOUND_BUGS.md #12 notes it unused</evidence></component>
    <component class="required" requirement="FR-043" ref="app/src/lib/autoScroll.js">Auto-scroll controller<evidence>ChartView.jsx:12-13; unit/autoScroll.test.js</evidence></component>
    <component class="required" requirement="FR-044" ref="app/src/lib/theme.js">Theme preference<evidence>App.jsx:11-12; index.html inline duplicate of the read logic</evidence></component>
    <component class="required" requirement="FR-045" ref="app/src/lib/chartDisplay.js">Chart size preference<evidence>App.jsx:13</evidence></component>
    <component class="required" requirement="FR-006" ref="app/src/lib/songSort.js">Song sorting<evidence>HomeView.jsx:5</evidence></component>
    <component class="required" requirement="FR-029" ref="app/src/lib/chartSwipe.js">Swipe guard for scrollable rows<evidence>ChartView.jsx:5</evidence></component>
    <component class="required" requirement="FR-026" ref="app/src/lib/chartRenderer.jsx">Chart renderer with measured anchors and pipe groups<evidence>ChartView.jsx:3</evidence></component>
    <component class="required" requirement="FR-016" ref="app/src/lib/managedTagDefinitions.js, app/src/lib/tagDefinitionOptions.js">Definition loading and matching for the editor<evidence>EditView.jsx:9-10</evidence></component>
    <component class="required" requirement="FR-031" ref="app/src/lib/songMetadata.js:assignedGenreNames">Genre display ordering<evidence>ChartView.jsx:14, HomeView.jsx:6</evidence></component>
    <component class="required" requirement="FR-034" ref="app/transpose.js">Transposition and key math<evidence>ChartView.jsx:6; unit/transpose.test.js</evidence></component>
    <component class="incidental" requirement="FR-011" ref="app/src/App.jsx:navigationSession">Navigation token against save/navigation races<evidence>Checked in App.jsx onSaved and onBack handlers</evidence></component>
    <component class="incidental" requirement="FR-068" ref="app/src/lib/cache.js:1078-1085; app/src/hooks.js:166-171; app/src/components/TagDefinitionManager.jsx:99-105">Test-only window events and globals in product code<evidence>Consumers are E2E specs only (grep __CCM_TEST_ and ccm:song-load-settled)</evidence></component>
    <component class="speculative" requirement="none" ref="app/src/lib/api.js:18 VITE_API_URL">Cross-origin API base override<evidence>Not set in Dockerfile, compose or .env.example; docs require same origin</evidence></component>
    <component class="speculative" requirement="none" ref="app/src/views/SettingsView.jsx:172-185">Settings Server panel telling users to set VITE_API_URL to a LAN IP<evidence>Serves only the unused override above; contradicts README.md:752-768</evidence></component>
    <component class="dead" requirement="none" ref="app/public/manifest.json">Static manifest file<evidence>No reference in index.html, vite.config.js, src or test; VitePWA generates the served manifest (vite.config.js:56-71)</evidence></component>
    <component class="required" requirement="FR-079" ref="app/vite.config.js:VitePWA">Service worker, precache, API NetworkFirst cache<evidence>Build plugin; e2e/app-shell.spec.js</evidence></component>
    <component class="required" requirement="FR-086" ref="pipeline/chart_parser.py">Word parser and ordinary-text parser<evidence>Imported by batch_parse.py:35 and load_songs.py:27</evidence></component>
    <component class="incidental" requirement="FR-086" ref="pipeline/chart_parser.py:44-49,128-298 tab-stop geometry">Courier New cell metrics, twip mapping, style-chain checks for tabbed paragraphs<evidence>Called from load_paragraphs; about 20 test_pipeline tab tests</evidence></component>
    <component class="required" requirement="FR-085" ref="pipeline/batch_parse.py">Batch parse CLI<evidence>import-documents.ps1:35</evidence></component>
    <component class="required" requirement="FR-095" ref="pipeline/load_songs.py">Loader: preflight, plan, merge, apply, baselines<evidence>import-documents.ps1:36,48-50</evidence></component>
    <component class="incidental" requirement="FR-102" ref="pipeline/load_songs.py:283-311,549-555 lock ordering">Definition FOR SHARE locks plus SHARE ROW EXCLUSIVE table locks for the load<evidence>Single caller load(); concurrency test in test_pipeline</evidence></component>
    <component class="required" requirement="FR-105" ref="pipeline/enrich_songs.py">Gemini enrichment step and report<evidence>Imported by load_songs.py:28; called at :754</evidence></component>
    <component class="incidental" requirement="FR-110" ref="pipeline/enrich_songs.py:85-86 outage_failures, timeout_seconds">Fixed settings not exposed to configuration<evidence>from_env does not read them (enrich_songs.py:104-109)</evidence></component>
    <component class="speculative" requirement="FR-110" ref="pipeline/enrich_songs.py:94-109 ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES">Enrichment settings<evidence>Compose pipeline service passes only GEMINI_API_KEY (docker-compose.yml:56-58), so the documented workflow cannot set them</evidence></component>
    <component class="incidental" requirement="FR-085" ref="pipeline/Dockerfile:9-12">Runtime image installs requirements-test.txt (pytest) and copies tests<evidence>Same image runs import and tests (README.md:1035)</evidence></component>
    <component class="required" requirement="FR-115" ref="scripts/backup.ps1, scripts/backup.sh">Backup<evidence>Called by import-documents and restore</evidence></component>
    <component class="required" requirement="FR-116" ref="scripts/restore.ps1, scripts/restore.sh">Restore<evidence>Operator entry point; t11-api refusal tests</evidence></component>
    <component class="required" requirement="FR-114" ref="scripts/import-documents.ps1, scripts/import-documents.sh">One-command import<evidence>Operator entry point; README.md:423</evidence></component>
    <component class="required" requirement="FR-080" ref="app/docker-compose.yml, app/Dockerfile">Local stack and app image<evidence>README Quick start; HEALTHCHECK uses /healthz</evidence></component>
    <component class="required" requirement="FR-085" ref="pipeline/Dockerfile">Pipeline image<evidence>Compose pipeline service build</evidence></component>
    <component class="speculative" requirement="none" ref="app/docker-compose.prod.yml">GCP e2-micro production overrides<evidence>No script or doc invokes it; app/DEPLOY.md says GCP instructions are retired; kept by owner choice (OPEN_QUESTIONS Q17-C)</evidence></component>
    <component class="speculative" requirement="none" ref="infra/ (untracked)">Kubernetes/Terraform planning<evidence>.gitignore:42; AGENTS.md: cloud out of scope</evidence></component>
    <component class="incidental" requirement="FR-082" ref="app/test/t11-runner.cjs, t11-guards.cjs, t11-global-setup.cjs, playwright.config.js:5-9">Guarded scratch-database harness for API and E2E<evidence>npm run test:t11; playwright.config.js refuses non-isolated targets</evidence></component>
    <component class="incidental" requirement="none" ref="app/README.md, pipeline/README.md">Sub-READMEs duplicating root README content<evidence>Both tracked and edited in eab6c93; root README.md covers the same sections</evidence></component>
    <component class="incidental" requirement="none" ref="docs/ (gitignored)">Requirements, decisions, logs, handoffs<evidence>.gitignore:41</evidence></component>
  </components>
  <constraints>
    <constraint basis="observed" area="environment">Runs as Docker Compose: postgres:16-alpine, node:22-alpine app image serving dist/ and /api on port 3000, python:3.10-slim pipeline under profile pipeline.<evidence kind="code" ref="app/docker-compose.yml:11,27-30,50-55"/><evidence kind="code" ref="app/Dockerfile:4,22"/><evidence kind="code" ref="pipeline/Dockerfile:1"/></constraint>
    <constraint basis="observed" area="environment">Host ports bind to 127.0.0.1 only (app 3000, db 15432 by default).<evidence kind="code" ref="app/docker-compose.yml:18,36"/></constraint>
    <constraint basis="observed" area="technical">Client calls relative /api URLs on the same origin unless VITE_API_URL is set at build time; service worker needs a secure origin.<evidence kind="code" ref="app/src/lib/api.js:18"/></constraint>
    <constraint basis="observed" area="technical">No authentication or authorization on any route.<evidence kind="code" ref="app/server/server.js:16-132"/></constraint>
    <constraint basis="observed" area="technical">Request bodies limited to 2 MB.<evidence kind="code" ref="app/server/server.js:17"/></constraint>
    <constraint basis="observed" area="technical">Service worker serves /api GETs NetworkFirst with a 4 s network timeout before falling back to its cache.<evidence kind="code" ref="app/vite.config.js:79-83"/></constraint>
    <constraint basis="observed" area="technical">Schema comments size the data at about 2,000 songs; the prod override sizes for a 1 GB host.<evidence kind="code" ref="app/db/migrations/0001_baseline.sql:160"/><evidence kind="code" ref="app/docker-compose.prod.yml:16-17"/></constraint>
    <constraint basis="observed" area="technical">Gemini bounds: 16,384-byte request, 1,024 output tokens, 1 MiB response, 20 s timeout, cap 1000 calls per run.<evidence kind="code" ref="pipeline/enrich_songs.py:46-49,82,85"/></constraint>
    <constraint basis="observed" area="technical">Migration files must be NNNN_lowercase_name.sql, contiguous, starting 0001_baseline.sql.<evidence kind="code" ref="app/server/migrationRunner.js:10-29"/></constraint>
    <constraint basis="observed" area="technical">Runtimes: React 18, Vite 7, vite-plugin-pwa 1, Vitest 4, Playwright 1.62, Express 4, pg 8, psycopg 3.2 or newer, pytest 8.<evidence kind="code" ref="app/package.json"/><evidence kind="code" ref="app/server/package.json"/><evidence kind="code" ref="pipeline/requirements.txt"/><evidence kind="code" ref="pipeline/requirements-test.txt"/></constraint>
    <constraint basis="observed" area="working">E2E runs refuse any target not marked isolated by the T11 harness; API and E2E tests run against a scratch database.<evidence kind="code" ref="app/playwright.config.js:5-9"/></constraint>
    <constraint basis="observed" area="working">Every operational script ships as a PowerShell and a POSIX shell pair.<evidence kind="code" ref="scripts/backup.ps1"/><evidence kind="code" ref="scripts/backup.sh"/></constraint>
    <constraint basis="observed" area="working">Source .docx, parsed output, dumps, backups/, .env, docs/ and infra/ are gitignored.<evidence kind="code" ref=".gitignore:1-42"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="state">Song capo_fret and bpm are not range-checked by the editor or server; an out-of-range value hits a CHECK or smallint limit and returns 500. A queued song update answered 500 is not server-wins, so sync throws on it every time and later queued work never pushes.<evidence kind="code" ref="app/server/db_ext.js:199-200,299-301"/><evidence kind="code" ref="app/src/views/EditView.jsx:155-158"/><evidence kind="code" ref="app/src/lib/cache.js:875-877"/></debt>
    <debt severity="high" area="state">Add-song in a setlist queues key and capo overrides without client validation; the server answers 400; pushPendingSetlists rethrows anything but 404 and 409, so that entry blocks every later sync and no UI discards it.<evidence kind="code" ref="app/src/views/SetlistView.jsx:168-189"/><evidence kind="code" ref="app/src/lib/cache.js:472-489,1034"/><evidence kind="code" ref="app/server/setlistMutations.js:73-76"/></debt>
    <debt severity="medium" area="state">Online New song is POSTed directly, not queued; when the browser reports online but the server is unreachable, the song exists only in the open form.<evidence kind="code" ref="app/src/views/EditView.jsx:234-236"/></debt>
    <debt severity="medium" area="io">Client fetch has no timeout or abort; a hung server leaves sync and saves pending indefinitely (non-GET requests bypass the service worker timeout).<evidence kind="code" ref="app/src/lib/api.js:20-41"/></debt>
    <debt severity="medium" area="io">pg Pool has no error listener and no connection or statement timeouts; an idle-client error can crash the process.<evidence kind="code" ref="app/server/db.js:10-12"/></debt>
    <debt severity="medium" area="state">Conflict notices accumulate in last_sync_conflicts with no clear path; the Settings count only grows.<evidence kind="code" ref="app/src/lib/cache.js:976-993"/></debt>
    <debt severity="low" area="io">Non-numeric :id path parameters become NaN in SQL and return 500 instead of 400 or 404.<evidence kind="code" ref="app/server/server.js:83,97,107,123"/></debt>
    <debt severity="low" area="io">Without dist/, static and SPA fallback serve public/, which has no index.html.<evidence kind="code" ref="app/server/server.js:21-23,130-132"/></debt>
    <debt severity="low" area="schema">Unique index on definitions is lower(name) only; names differing by whitespace runs can coexist and then make assignment resolution 422 AMBIGUOUS.<evidence kind="code" ref="app/db/migrations/0001_baseline.sql:21,27"/><evidence kind="code" ref="app/server/tagDefinitionNames.js:52-59"/></debt>
    <debt severity="low" area="schema">Artists resolve by lower(name) only; quote or dash variants create a second artist row (recorded as a known limit in docs/EngineeringLog.md 2026-12-01).<evidence kind="code" ref="pipeline/load_songs.py:259-264,590"/><evidence kind="code" ref="app/server/db_ext.js:121-130"/></debt>
    <debt severity="low" area="auth">Compose supplies a committed default database password when .env is absent (loopback-bound).<evidence kind="code" ref="app/docker-compose.yml:14,32,57"/></debt>
    <debt severity="low" area="io">Swallowed errors: Settings stats fetch, useTags online failure and artist cache read fail silently.<evidence kind="code" ref="app/src/views/SettingsView.jsx:15"/><evidence kind="code" ref="app/src/hooks.js:228-230"/><evidence kind="code" ref="app/src/components/ArtistAutocomplete.jsx:17"/></debt>
    <debt severity="low" area="io">filterSongList parses a string tag_filters with an unguarded JSON.parse.<evidence kind="code" ref="app/src/tagMutations.js:86-88"/></debt>
    <debt severity="low" area="concurrency">A load holds SHARE ROW EXCLUSIVE locks on artists, songs, song_genres, song_vibes and song_import_baselines for its whole transaction, blocking app writes meanwhile.<evidence kind="code" ref="pipeline/load_songs.py:33,553-554"/></debt>
    <debt severity="low" area="schema">Schema comments describe an outdated chart_content line shape and is_primary as the binder genre "at migration time".<evidence kind="code" ref="app/db/migrations/0001_baseline.sql:35-38,57-67,95-97"/></debt>
  </assumptions_and_debt>
  <discrepancies>
    <discrepancy id="X-01">
      <doc ref="docs/v1/REQUIREMENTS.md:166">chart_content chords are {chord, pos}; 0001_baseline.sql comment shows {lyric, chords}.</doc>
      <code ref="app/server/chartParser.js:16,217,230; pipeline/chart_parser.py:888">Chords are {sym, pos}; lines are typed (lyric, progression, raw, repeat, spacer).</code>
    </discrepancy>
    <discrepancy id="X-02">
      <doc ref="docs/v1/REQUIREMENTS.md:143,168">GET /api/songs/:id returns generated [[CCM-CHART:2]] text for NULL chart_source; that format is readable and emitted.</doc>
      <code ref="app/server/db_ext.js:375-398; app/server/chartParser.js">getSongFull returns chart_source as stored (null stays null); no CCM code exists. (REQUIREMENTS.md:93-94 also says it is gone.)</code>
    </discrepancy>
    <discrepancy id="X-03">
      <doc ref="docs/v1/REQUIREMENTS.md:140-157">Routes GET /api/health, GET /api/facets, POST/DELETE /api/songs/:id/tags, legacy setlist REST routes, and GET /api/songs query filters exist.</doc>
      <code ref="app/server/server.js:29-132">None of these routes or parameters exist. (REQUIREMENTS.md:88-90 also says they were removed.)</code>
    </discrepancy>
    <discrepancy id="X-04">
      <doc ref="docs/v1/REQUIREMENTS.md:172-173">Meta key dirty_songs is read for migration; localStorage keys are ccm-theme-preference, ccm-chart-size, ccm-song-sort.</doc>
      <code ref="app/src/lib/cache.js; app/src/lib/songLoading.js:2">dirty_songs is never read; an additional localStorage key family ccm-invalidated-song:{id} is written.</code>
    </discrepancy>
    <discrepancy id="X-05">
      <doc ref="docs/v1/REQUIREMENTS.md §2.6, §5.1-5.2; docs/HANDOFF.md">Enrichment lives in server modules and app/scripts (geminiSpendLedger.js, cohort runner, operator CLIs), baselineValidation.js and migrationSql.js exist, tagDefinitionNames.js holds advisory name locks, cache.js has mergeExistingOfflineEdit.</doc>
      <code ref="app/server/ (6 files); pipeline/enrich_songs.py; app/server/tagDefinitionNames.js">None of those files or functions exist; enrichment is pipeline/enrich_songs.py; tagDefinitionNames.js uses FOR SHARE row locks only.</code>
    </discrepancy>
    <discrepancy id="X-06">
      <doc ref="docs/v1/REQUIREMENTS.md:192">Env vars include MUSICBRAINZ_CONTACT and GETSONGBPM_API_KEY; ENRICH_* not listed.</doc>
      <code ref="app/.env.example; app/docker-compose.yml:56-58; pipeline/enrich_songs.py:94-109">Neither MUSICBRAINZ_CONTACT nor GETSONGBPM_API_KEY is referenced; ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES are read.</code>
    </discrepancy>
    <discrepancy id="X-07">
      <doc ref="README.md:540-543">Apply has no --truncate or update mode; a rerun inserts zero rows for existing matches.</doc>
      <code ref="pipeline/load_songs.py:637-661,698-701">Apply updates matched songs per the three-way merge.</code>
    </discrepancy>
    <discrepancy id="X-08">
      <doc ref="README.md:545,564-565">Before opening the database, the loader rejects a batch containing a song with no artist.</doc>
      <code ref="pipeline/load_songs.py:168-173,803-816,674-675">Blank title or artist is a per-song failure; main opens the connection and the plan then reports the batch blocked.</code>
    </discrepancy>
    <discrepancy id="X-09">
      <doc ref="pipeline/batch_parse.py:13-14">The loader only assigns an explicit cover-page Genre.</doc>
      <code ref="pipeline/load_songs.py:195-204,475-476">The loader uses primary_genre from either cover_page or filename_fallback (README.md:526-529 agrees with the code).</code>
    </discrepancy>
    <discrepancy id="X-10">
      <doc ref="app/src/lib/api.js:8-12; app/src/views/SettingsView.jsx:172-185">Set VITE_API_URL to the server's LAN IP so the tablet reaches it over wifi.</doc>
      <code ref="app/src/lib/api.js:14-18">Default is relative same-origin URLs; README.md:752-768 and docs/ANDROID_SETUP.md require one HTTPS origin via Tailscale Serve.</code>
    </discrepancy>
    <discrepancy id="X-11">
      <doc ref="README.md:470-472">Links docs/STAGE_B_CLOSEOUT_STAGE_C1_HANDOFF_2026-10-20.md.</doc>
      <code ref="docs/">No such file exists; docs/ is gitignored, so every README link into docs/ breaks outside this working copy.</code>
    </discrepancy>
    <discrepancy id="X-12">
      <doc ref="README.md:1103">docs/HANDOFF.md is the current development checkpoint.</doc>
      <code ref="docs/HANDOFF.md">Its newest content is dated 2026-10-27 and describes removed code (advisory locks, two-editor merge, CCM compatibility, legacy MusicBrainz/GetSongBPM enricher, Stage B planning).</code>
    </discrepancy>
    <discrepancy id="X-13">
      <doc ref="docs/v1/REQUIREMENTS.md:33-34">app/README.md and pipeline/README.md were merged into the root README on 2026-10-29; citations are historical.</doc>
      <code ref="app/README.md; pipeline/README.md">Both are still tracked and were edited in eab6c93 (2026-12-01).</code>
    </discrepancy>
    <discrepancy id="X-14">
      <doc ref="docs/v1/REQUIREMENTS.md:307 FR-068">Settings shows connectivity/server status.</doc>
      <code ref="app/src/views/SettingsView.jsx:89-94; app/src/hooks.js:13-23">Status is navigator.onLine only; no server reachability check; library totals appear only when online.</code>
    </discrepancy>
    <discrepancy id="X-15">
      <doc ref="docs/v1/REQUIREMENTS.md:45 and tallies">Vitest: 450 passed, 6 failed, 34 files.</doc>
      <code ref="app/test/unit (observed run 2026-12-14)">21 files, 159 passed, 0 failed (README.md:1086 also says 159).</code>
    </discrepancy>
    <discrepancy id="X-16">
      <doc ref="docs/REFACTOR_REPORT.md:103-110">FOUND_BUGS #9, #12, #13 are still open.</doc>
      <code ref="docs/FOUND_BUGS.md #9, #12, #13; app/src/lib/cache.js:873-877; app/vite.config.js:17-22">#9 and #13 are fixed in code; #12 is closed as not a bug.</code>
    </discrepancy>
    <discrepancy id="X-17">
      <doc ref="app/docker-compose.prod.yml:1">PRODUCTION (GCP e2-micro Always Free).</doc>
      <code ref="app/DEPLOY.md">GCP instructions are retired; local Compose is the verified baseline.</code>
    </discrepancy>
    <discrepancy id="X-18">
      <doc ref="README.md:348-350">The pipeline container installs requirements.txt.</doc>
      <code ref="pipeline/Dockerfile:9-10">It installs requirements-test.txt (adds pytest) and copies tests into the image.</code>
    </discrepancy>
  </discrepancies>
  <open_questions>
    <question blocks="FR-058 FR-063">Out-of-range song capo or BPM returns 500 and a queued update with it blocks all later sync. Which fix is intended?<option>Validate capo 0-11 and BPM range in the editor and server (400), and treat 400 as server-wins as today</option><option>Also treat a 500 on a queued update as server-wins</option><option>Leave as is</option></question>
    <question blocks="FR-049 FR-059">A setlist entry added with an invalid key or capo is rejected 400 and blocks all later sync. Which is intended?<option>Validate in Add song with buildSetlistEntryPayload before queueing</option><option>Treat a setlist 400 as server-wins (discard the aggregate's queued work)</option><option>Both</option></question>
    <question blocks="FR-024">Online New song is not queued; with the server unreachable it is lost when the form closes. Should creates go through the queue like edits?<option>Queue every create (local- ID, then sync)</option><option>Keep the direct POST</option></question>
    <question blocks="FR-071">Conflict notices are never cleared. What should clear them?<option>Clear on the next successful sync</option><option>Add a dismiss control in Settings</option><option>Keep them forever</option></question>
    <question blocks="FR-091">The loader opens the database before rejecting a blank-artist batch; README says it rejects before opening. Which is right?<option>Move per-song validation before the connection</option><option>Correct the README</option></question>
    <question blocks="FR-107 FR-019">Enrichment can give a song with no Genre up to 3 non-primary Genres; the next editor save makes the first one primary. Intended?<option>Leave as is</option><option>Enrichment marks one primary when the song has none</option><option>The editor stops promoting implicitly</option></question>
    <question blocks="FR-077">Removing a primary Genre in Settings promotes the lowest genre_id; the editor promotes by list order. Should they use one rule?<option>Unify on the editor's rule</option><option>Unify on lowest ID</option><option>Leave as is</option></question>
    <question blocks="FR-110">ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES and ENRICH_MAX_VIBES cannot be set through the Compose pipeline service. Keep them configurable?<option>Pass them through docker-compose.yml</option><option>Drop them and keep fixed defaults</option></question>
    <question blocks="FR-050">Setlist key overrides are validated; song written, original and preferred keys are not. Validate song keys too?<option>Yes, same key list</option><option>No, free text stays</option></question>
    <question blocks="">The song_enrichment_runs table (migration 0004) has no reader or writer. What happens to it and its rows?<option>Keep as provenance</option><option>Drop it in a new migration after archiving its rows</option></question>
    <question blocks="">public/manifest.json is unused (VitePWA generates the manifest). Delete it?<option>Delete</option><option>Keep</option></question>
    <question blocks="">The Settings Server panel and the api.js comment tell users to set VITE_API_URL to a LAN IP. Remove or rewrite?<option>Remove the panel and comment</option><option>Rewrite them to point at the Tailscale HTTPS setup</option><option>Keep</option></question>
    <question blocks="">Which documents are authoritative going forward: README.md, app/README.md, pipeline/README.md, docs/HANDOFF.md, docs/v1/REQUIREMENTS.md?<option>Root README plus the new SPEC; archive the rest</option><option>Keep all and update them</option></question>
    <question blocks="">Dead code candidates: useSong refresh, the legacy tags and query filter params, TagPanel Tempo and Vibe sort keys, test-only window events in product code. Remove?<option>Remove all</option><option>Remove some (name which)</option><option>Keep</option></question>
    <question blocks="">Should the client add request timeouts and the server add pool error handling and query timeouts? If so, what bounds?<option>Yes, with given bounds</option><option>No</option></question>
    <question blocks="FR-118">Do the T14 thresholds (no duplicates after a second load, at least 95% of 50 hand-checked charts) still define success for the full import?<option>Yes</option><option>Change them</option></question>
    <question blocks="FR-119">Is the physical-tablet checklist still required before acceptance?<option>Yes</option><option>No, current tablet use is enough</option></question>
    <question blocks="">pytest (177 claimed) and the T11 API and E2E suites were not run in this audit. Authorize a run against a scratch database to confirm them?<option>Yes</option><option>No</option></question>
    <question blocks="">docker-compose.prod.yml is kept (Q17-C) but labeled GCP production. Rename or relabel it?<option>Relabel for a generic Linux host</option><option>Leave as is</option></question>
  </open_questions>
  <gate_report stage="requirements_code" date="2026-12-14">
    <check n="1" result="pass">All 119 requirements cite evidence; each confirmed item cites doc, code and test; each tested item cites code and test.</check>
    <check n="2" result="pass">All 66 components have a class and evidence.</check>
    <check n="3" result="pass">doc_only FR-118 and FR-119 are in open_questions; conflict FR-091 is in X-08 and open_questions.</check>
    <check n="4" result="pass">No secret values appear; no .env or credential file was read; the Compose default password is described, not quoted.</check>
    <check n="5" result="na">docs/ is gitignored, so git status cannot list the output; git status shows no change under Chord_Chart_Manager/.</check>
    <summary>The code implements a single-origin PWA with an offline IndexedDB queue, push-then-pull sync and server-wins conflicts, setlists with per-entry overrides, managed Genre/Vibe definitions, and a Python pipeline that parses Word documents, three-way updates re-imported songs and fills gaps with Gemini. Most behavior has doc, code and test agreement. Main risks: invalid capo or BPM (500) and invalid setlist overrides (400) can block the sync queue permanently; online creates are not queued. docs/v1/REQUIREMENTS.md §2 and §5 still describe removed routes, CCM text, the {chord,pos} shape and deleted enrichment modules. Verified by running: Vitest unit tests (159 passed). Not run: pytest (psycopg is not installed on the host, and installing it would mutate state), the T11 API and E2E suites (they create a scratch database). Owner intent on the 19 open questions is unknown.</summary>
  </gate_report>
</requirements_spec>
