<requirements_spec source="reconciled_truth" version="1.28" project="Chord_Chart_Manager">
  <goal>
    <idea>Manage the owner's chord charts for gigs, with fast access to a large repertoire.</idea>
    <problem>The owner, a performing musician, needs a large repertoire of chord charts managed in one place and reachable quickly on a gig, from the browser and the mobile (Android tablet) PWA, including with no network.</problem>
    <success>The import pipeline runs end to end without error (R-118), and accurate charts are accessible from the browser and mobile UI (R-119).</success>
    <visibility>public repository; the application stays tailnet-only (DEC-1)</visibility>
    <actors>
      <actor>Owner/performer using the PWA on an Android tablet (Chrome, installed) and desktop browsers; up to 4 devices</actor>
      <actor>Owner as operator running scripts/import-documents, backup and restore</actor>
      <actor>Express API server (app/server) and PostgreSQL 16 in Docker Compose on the owner's desktop</actor>
      <actor>Tailscale Serve: tailnet-only HTTPS proxy to 127.0.0.1:3000 (docs/ANDROID_SETUP.md)</actor>
      <actor>Google Gemini API (enrichment provider, pipeline only)</actor>
      <actor>Browser service worker and IndexedDB on each device</actor>
    </actors>
  </goal>
  <tier>T1</tier>
  <requirements>
    <requirement id="R-001" priority="MUST" origin="code" source="codebase_audit:FR-001">
      <title>Text search</title>
      <statement>Search MUST match songs whose title or artist contains the typed text, case-insensitively, online and offline.</statement>
      <verification>Given text in the Songs search box, the list shows only songs whose title or artist contains it, case-insensitively, online and offline.</verification>
      <evidence kind="code" ref="app/src/tagMutations.js:82 filterSongList"/>
      <evidence kind="code" ref="app/src/hooks.js:56 useSongs"/>
      <evidence kind="doc" ref="README.md:99-110"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:315"/>
    </requirement>
    <requirement id="R-002" priority="MUST" origin="code" source="codebase_audit:FR-002">
      <title>Filter combination</title>
      <statement>Filters MUST combine with OR within a category (Genre, Vibe, Era) and AND across categories.</statement>
      <verification>Given selected filter values, values within one category (Genre, Vibe, Era) combine with OR and categories combine with AND.</verification>
      <evidence kind="code" ref="app/src/tagMutations.js:37 matchesSongTagFilters"/>
      <evidence kind="doc" ref="README.md:105-112"/>
      <evidence kind="test" ref="app/test/e2e/song-filters.spec.js:27"/>
    </requirement>
    <requirement id="R-003" priority="MUST" origin="code" source="codebase_audit:FR-003">
      <title>Genre filter scope</title>
      <statement>A Genre filter MUST match a song's primary and secondary Genres.</statement>
      <verification>Given a Genre filter, a song matches when the Genre is its primary or any secondary assignment.</verification>
      <evidence kind="code" ref="app/src/tagMutations.js:40-43"/>
      <evidence kind="doc" ref="README.md:109-110"/>
      <evidence kind="test" ref="app/test/unit/offlineFilters.test.js:40"/>
    </requirement>
    <requirement id="R-004" priority="MUST" origin="code" source="codebase_audit:FR-004">
      <title>Same-name Genre and Vibe stay distinct</title>
      <statement>A Genre and a Vibe with the same name MUST remain separate filter options.</statement>
      <verification>Given a Genre and a Vibe with the same name, they appear and filter as separate options.</verification>
      <evidence kind="code" ref="app/src/tagMutations.js:42-47 (Genre: and Feel: keys)"/>
      <evidence kind="doc" ref="README.md:111"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:50"/>
    </requirement>
    <requirement id="R-005" priority="MUST" origin="code" source="codebase_audit:FR-005">
      <title>Era derivation</title>
      <statement>Era MUST be derived from release_year by decade; a song without a year MUST match no Era filter.</statement>
      <verification>Given a release_year, Era is its decade (1977 gives 1970s); a song without a year has no Era and matches no Era filter.</verification>
      <evidence kind="code" ref="app/src/tagMutations.js:32 eraForYear"/>
      <evidence kind="code" ref="app/server/db.js:20"/>
      <evidence kind="doc" ref="README.md:111-112"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:22"/>
    </requirement>
    <requirement id="R-006" priority="SHOULD" origin="code" source="codebase_audit:FR-006">
      <title>Song sorting</title>
      <statement>The Songs list SHOULD sort by Title, Date added, Artist, primary Genre, Era or first Vibe in either direction, missing values last, ties by title then ID, with the choice persisted per device. A strip beside the list SHOULD let the owner jump to the songs under a letter (for the Title, Artist, Genre and Vibe sorts), a decade (Era) or a month (Date added), whichever the list is sorted on.</statement>
      <verification>The Songs list sorts by Title (default), Date added, Artist, primary Genre, Era or alphabetically first Vibe, either direction; missing values sort last in both directions; ties break by title then ID; the choice persists per device in localStorage ccm-song-sort. With 20 or more songs in the list, a strip at the right edge shows # and A to Z in the order the list is shown (reversed when descending), with ? last for songs with no value; for Era it shows the decades and for Date added the months present, in list order. Tapping an entry, or dragging along the strip on a touch screen, scrolls the list so that the first song under it is at the top; a letter with no songs is dimmed and goes to the next letter that has some. The strip is hidden while the tag filter panel is open and on screens less than 480 pixels high, and the rows leave room for it.</verification>
      <evidence kind="code" ref="app/src/lib/songSort.js:3 SONG_SORTS"/>
      <evidence kind="code" ref="app/src/lib/songSort.js:94 sortSongs"/>
      <evidence kind="code" ref="app/src/lib/songIndex.js songIndexEntries, jumpTarget; app/src/components/SongIndexRail.jsx; app/src/views/HomeView.jsx"/>
      <evidence kind="test" ref="app/test/unit/songIndex.test.js; app/test/e2e/song-index.spec.js"/>
      <evidence kind="doc" ref="README.md:117-122"/>
    </requirement>
    <requirement id="R-007" priority="MUST" origin="code" source="codebase_audit:FR-007">
      <title>Chart navigation follows visible order</title>
      <statement>Chart navigation MUST follow the visible (filtered and sorted) list order.</statement>
      <verification>Given a filtered or sorted list, opening a chart and swiping follows the visible list order.</verification>
      <evidence kind="code" ref="app/src/views/HomeView.jsx:135 onSelectSong(song, sortedSongs)"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:89-94"/>
      <evidence kind="doc" ref="README.md:120-121"/>
      <evidence kind="test" ref="app/test/e2e/song-filters.spec.js:27"/>
    </requirement>
    <requirement id="R-008" priority="SHOULD" origin="code" source="codebase_audit:FR-008">
      <title>Filter reset controls</title>
      <statement>Each filter category SHOULD offer an All control that clears only it, plus a Clear all control.</statement>
      <verification>A category's All control clears only that category; Clear all clears every category filter.</verification>
      <evidence kind="code" ref="app/src/components/TagPanel.jsx:68,81-83"/>
      <evidence kind="doc" ref="README.md:113-114"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:43"/>
    </requirement>
    <requirement id="R-009" priority="MUST" origin="code" source="codebase_audit:FR-009">
      <title>Song row key badge</title>
      <statement>Each Songs row MUST show the written key and any non-zero default capo.</statement>
      <verification>Each Songs row shows the written key (or ?) and, when non-zero, the default capo.</verification>
      <evidence kind="code" ref="app/src/views/HomeView.jsx:142-145"/>
      <evidence kind="doc" ref="README.md:124-125"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:43"/>
    </requirement>
    <requirement id="R-010" priority="SHOULD" origin="code" source="codebase_audit:FR-010">
      <title>Filter option source</title>
      <statement>Filter options SHOULD come from the server with counts when online, merged with pending local values, and from cached songs and facets offline.</statement>
      <verification>Online, filter options come from GET /api/tags (with song counts) plus values only present in pending local songs; offline, options are built from cached songs and cached facets, including definitions with no songs.</verification>
      <evidence kind="code" ref="app/src/hooks.js:195 useTags"/>
      <evidence kind="code" ref="app/src/tagMutations.js:97 buildCachedTagOptions"/>
      <evidence kind="test" ref="app/test/unit/offlineFilters.test.js (FR-002 FR-056 keeps cached unassigned category values available)"/>
    </requirement>
    <requirement id="R-011" priority="MUST" origin="code" source="codebase_audit:FR-011">
      <title>Editable song fields</title>
      <statement>The editor MUST edit title, artist, written key, original key, default capo, BPM, release year, BeatBuddy structure, chart text, Genres and Vibes, online or offline.</statement>
      <verification>The editor sets title, artist, written key, original key, default capo, BPM, release year, BeatBuddy structure, chart text, Genres and Vibes, online or offline.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:12-15,44-56"/>
      <evidence kind="doc" ref="README.md:176-184"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:340"/>
    </requirement>
    <requirement id="R-012" priority="MUST" origin="code" source="codebase_audit:FR-012">
      <title>Editor requires a title</title>
      <statement>The editor MUST refuse to save an empty title.</statement>
      <verification>Given an empty title, the editor refuses to save with "Title is required".</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:151"/>
      <evidence kind="doc" ref="README.md:225-226"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:75"/>
    </requirement>
    <requirement id="R-013" priority="SHOULD" origin="code" source="codebase_audit:FR-013">
      <title>Server title and artist defaults</title>
      <statement>The server SHOULD store a missing title as Untitled and a missing artist as Unknown.</statement>
      <verification>Given POST /api/songs without a title or artist, the server stores "Untitled" and artist "Unknown"; given PUT with artist blank it stores "Unknown"; given PUT with an empty title it stores the empty string.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:184,194 createSong"/>
      <evidence kind="code" ref="app/server/db_ext.js:289,308 updateSongFull"/>
      <evidence kind="doc" ref="README.md:564-565"/>
    </requirement>
    <requirement id="R-014" priority="MUST" origin="code" source="codebase_audit:FR-014">
      <title>Release year range</title>
      <statement>Release year MUST be a whole number from 1 to 32767; otherwise the editor shows an error and the server answers 400.</statement>
      <verification>Given a release year that is not a whole number from 1 to 32767, the editor shows an error and the server answers 400.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:79 validatedReleaseYear"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:174-177"/>
      <evidence kind="doc" ref="README.md:181"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:145"/>
    </requirement>
    <requirement id="R-015" priority="MUST" origin="code" source="codebase_audit:FR-015">
      <title>Era is read-only</title>
      <statement>Era MUST be shown read-only and never stored.</statement>
      <verification>The editor shows Era derived from the release year as a read-only field; Era is never stored.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:383"/>
      <evidence kind="doc" ref="docs/AGENTS.md Recorded decisions (Era and release-year editing)"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:22"/>
    </requirement>
    <requirement id="R-016" priority="MUST" origin="code" source="codebase_audit:FR-016">
      <title>Assignments only from managed definitions</title>
      <statement>Genre and Vibe assignments MUST be added only by choosing an existing managed definition; with no definition list, additions MUST be disabled and chips stay removable.</statement>
      <verification>Given Genre or Vibe editing, only choosing an existing definition from that category's suggestions adds an assignment; typed text alone adds nothing; with no definition list available, assigned chips stay removable and additions are disabled.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:105-113,420"/>
      <evidence kind="code" ref="app/src/lib/tagDefinitionOptions.js matchingTagDefinitions"/>
      <evidence kind="doc" ref="README.md:186-190"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:150"/>
    </requirement>
    <requirement id="R-017" priority="MUST" origin="code" source="codebase_audit:FR-017">
      <title>Server validation of assignments</title>
      <statement>The server MUST answer 422 UNKNOWN_TAG_DEFINITION or AMBIGUOUS_TAG_DEFINITION for unknown or ambiguous definitions and 400 INVALID_TAG_INPUT for malformed input; a queued change rejected with 422 MUST stay queued for correction.</statement>
      <verification>Given a song write naming an unknown or ambiguous definition, the server answers 422 UNKNOWN_TAG_DEFINITION or AMBIGUOUS_TAG_DEFINITION with the category; malformed tag input gets 400 INVALID_TAG_INPUT; a queued change rejected with such a 422 stays queued, marked for correction, and blocks further sync until corrected.</verification>
      <evidence kind="code" ref="app/server/tagDefinitionNames.js:56-59"/>
      <evidence kind="code" ref="app/server/db_ext.js:55-62"/>
      <evidence kind="code" ref="app/src/lib/cache.js:832-835,865-871"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-016"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:655"/>
    </requirement>
    <requirement id="R-018" priority="MUST" origin="code" source="codebase_audit:FR-018">
      <title>Primary Genre editing rules</title>
      <statement>The editor MUST keep exactly one primary Genre while Genres exist: removing the primary promotes the first remaining, adding keeps the primary, removing all clears it.</statement>
      <verification>In the editor, removing the primary Genre promotes the first remaining assignment, adding a secondary keeps the primary, the first Genre added to an empty list becomes primary, and removing all Genres clears the primary.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:88-103"/>
      <evidence kind="doc" ref="README.md:190-193"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:313"/>
    </requirement>
    <requirement id="R-019" priority="SHOULD" origin="code" source="codebase_audit:FR-019">
      <title>Implicit primary on save</title>
      <statement>A saved Genre list with no primary SHOULD make its first entry primary, on client and server.</statement>
      <verification>Given a saved Genre list with no entry marked primary, the first entry becomes primary, on the client and on the server.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:159-162,230-233"/>
      <evidence kind="code" ref="app/src/tagMutations.js:19 normalizeSongTags"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-018"/>
      <evidence kind="test" ref="app/test/unit/tagMutations.test.js:11"/>
    </requirement>
    <requirement id="R-020" priority="SHOULD" origin="code" source="codebase_audit:FR-020">
      <title>Artist autocomplete</title>
      <statement>The Artist field SHOULD suggest up to 8 case-insensitive prefix matches from cached songs, offline too, while accepting free text.</statement>
      <verification>Given text in Artist, suggestions are up to 8 case-insensitive prefix matches from cached songs including pending and local ones; it works offline and free text stays valid.</verification>
      <evidence kind="code" ref="app/src/lib/artistAutocomplete.js:15 matchingArtists"/>
      <evidence kind="code" ref="app/src/components/ArtistAutocomplete.jsx"/>
      <evidence kind="doc" ref="README.md:195-199"/>
    </requirement>
    <requirement id="R-021" priority="MUST" origin="code" source="codebase_audit:FR-021">
      <title>Song delete</title>
      <statement>Song delete MUST ask for confirmation and be queued with its base version; a never-synced local song MUST be removed locally and never sent.</statement>
      <verification>Given Delete in the editor, the app asks for confirmation, queues the delete with the song's base version and syncs when online; a song created offline and deleted before its first sync is removed locally, with its dependent unsent setlist work, and never sent.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:278-310"/>
      <evidence kind="code" ref="app/src/lib/cache.js:313 cancelPendingLocalSong"/>
      <evidence kind="doc" ref="README.md:228-230"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:441"/>
    </requirement>
    <requirement id="R-022" priority="MUST" origin="code" source="codebase_audit:FR-022">
      <title>Unchanged chart preserved</title>
      <statement>Saving unchanged chart text MUST keep chart_source and chart_content exactly.</statement>
      <verification>Given a save whose chart text equals the stored text (including metadata-only saves), chart_source and chart_content are kept exactly.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:286,298"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:166-167"/>
      <evidence kind="doc" ref="README.md:225"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:114"/>
    </requirement>
    <requirement id="R-023" priority="MUST" origin="code" source="codebase_audit:FR-023">
      <title>Reading never writes</title>
      <statement>Opening a chart MUST NOT write to its record.</statement>
      <verification>Opening a chart never changes its stored record.</verification>
      <evidence kind="code" ref="app/server/server.js:81-87"/>
      <evidence kind="doc" ref="README.md:226"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:114"/>
    </requirement>
    <requirement id="R-024" priority="MUST" origin="both" source="codebase_audit:FR-024">
      <title>Online new song bypasses the queue</title>
      <statement>Every new song MUST be saved locally with a local ID and created through the sync queue, online or offline.</statement>
      <verification>Given New song saved while the browser reports online but the server is unreachable, the song appears in the list with a local ID and is created on the next successful sync.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:174-198"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:430"/>
    </requirement>
    <requirement id="R-025" priority="MUST" origin="code" source="codebase_audit:FR-025">
      <title>Online edits go through the queue</title>
      <statement>Online song edits, Save key and deletes MUST go through the queue and sync immediately; on sync failure the change MUST stay queued and the error be shown.</statement>
      <verification>Given an online edit, Save key or delete of an existing song, the client writes the local projection to the queue, then syncs immediately; on sync failure the change stays queued and the screen shows the error.</verification>
      <evidence kind="code" ref="app/src/views/EditView.jsx:202-233,294-303"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:182-210"/>
    </requirement>
    <requirement id="R-026" priority="MUST" origin="code" source="codebase_audit:FR-026">
      <title>Chart rendering</title>
      <statement>Charts MUST render section labels and chords above the matching lyric characters.</statement>
      <verification>Given a song, the chart renders section labels and chords positioned above the matching lyric characters.</verification>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx"/>
      <evidence kind="doc" ref="README.md:3-5"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:203"/>
    </requirement>
    <requirement id="R-027" priority="MUST" origin="code" source="codebase_audit:FR-027">
      <title>Chart text recognition</title>
      <statement>The parser MUST recognize section names, chord-over-lyric pairs, inline chords, progressions with repeat counts, repeat markers and tab lines.</statement>
      <verification>Given chart text, the parser recognizes [Section] and bare section names, chord-over-lyric pairs, inline {C} chords, chord-only progressions with repeat counts, (Chorus) x2 repeat markers, and tab lines.</verification>
      <evidence kind="code" ref="app/server/chartParser.js:254 parseChartBody"/>
      <evidence kind="doc" ref="README.md:201-224"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js"/>
    </requirement>
    <requirement id="R-028" priority="SHOULD" origin="code" source="codebase_audit:FR-028">
      <title>Overlapping chord labels</title>
      <statement>Overlapping chord labels SHOULD display in order on one row separated by pipes.</statement>
      <verification>Given chord labels that would overlap, they display in original order on one row separated by pipes.</verification>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx:133"/>
      <evidence kind="doc" ref="README.md:156-158"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:203"/>
    </requirement>
    <requirement id="R-029" priority="MUST" origin="code" source="codebase_audit:FR-029">
      <title>Non-wrapping paired rows</title>
      <statement>Paired chord and lyric rows MUST not wrap; a horizontal swipe starting on an overflowing row MUST NOT change songs.</statement>
      <verification>Paired chord and lyric rows never wrap and scroll horizontally; a horizontal swipe starting on an overflowing row does not change songs.</verification>
      <evidence kind="code" ref="app/src/lib/chartSwipe.js:1 shouldIgnoreChartRowSwipe"/>
      <evidence kind="doc" ref="README.md:154-157"/>
      <evidence kind="test" ref="app/test/unit/chartSwipe.test.js:5"/>
    </requirement>
    <requirement id="R-030" priority="MUST" origin="code" source="codebase_audit:FR-030">
      <title>Blank lines</title>
      <statement>A run of blank lines MUST become one spacer; a blank line before a section label MUST stay as the last line of the section above it, and an import or a save MUST NOT add one that is not there; leading and trailing blanks of a chart MUST be dropped; pairing MUST NOT cross a blank line.</statement>
      <verification>Given blank lines inside a chart, each run becomes one spacer; a blank line before a section label is kept as the last line of the section above and none is added where the text has none; leading and trailing blanks of the chart are dropped; chord/lyric pairing does not cross a blank line.</verification>
      <evidence kind="code" ref="app/server/chartParser.js parseChartBody (if (!s) branch; newSection keeps the spacer)"/>
      <evidence kind="code" ref="pipeline/chart_parser.py start_section"/>
      <evidence kind="doc" ref="README.md:222-223"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:704"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js:30"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py:1361"/>
    </requirement>
    <requirement id="R-031" priority="MUST" origin="code" source="codebase_audit:FR-031">
      <title>Chart header</title>
      <statement>The chart header MUST show title, artist, Genres, Vibes, Era and a pinned row with key (written and sounding), capo, BPM and BeatBuddy structure, plus the original key.</statement>
      <verification>The chart header shows title, artist, Genres (primary first), Vibes and Era, and a pinned row with key (written, plus sounding when capo is set), capo, BPM and BeatBuddy structure; the transpose bar shows the original key or Unknown.</verification>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:127-129,243-287,311-314"/>
      <evidence kind="doc" ref="README.md:132-135"/>
      <evidence kind="test" ref="app/test/e2e/chart-metadata-bar.spec.js:5"/>
    </requirement>
    <requirement id="R-032" priority="SHOULD" origin="code" source="codebase_audit:FR-032">
      <title>Malformed chord anchors</title>
      <statement>A chord offset inside a surrogate pair or combining grapheme SHOULD display at the grapheme's leading edge with a warning, leaving stored data unchanged.</statement>
      <verification>Given a stored chord offset inside a surrogate pair or combining grapheme, the chord displays at the grapheme's leading edge with a warning tooltip and the stored value is unchanged.</verification>
      <evidence kind="code" ref="app/src/lib/chartRenderer.jsx"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-031"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:203"/>
    </requirement>
    <requirement id="R-033" priority="MUST" origin="code" source="codebase_audit:FR-033">
      <title>Parser parity and UTF-16 columns</title>
      <statement>Chord positions MUST be UTF-16 columns, and the JavaScript and Python parsers MUST produce identical structures for ordinary chart text; the browser MUST use the server's parser source.</statement>
      <verification>Chord pos values are zero-based UTF-16 code-unit columns; the JavaScript and Python parsers produce identical structures for ordinary chart text, and the browser uses the same JavaScript parser source as the server.</verification>
      <evidence kind="code" ref="app/server/chartParser.js:20-23 UMD"/>
      <evidence kind="code" ref="app/vite.config.js:7-37 sharedChartParser"/>
      <evidence kind="code" ref="pipeline/chart_parser.py:1654 parse_ordinary_chart_source"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.3, NFR-012"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js:127"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_ordinary_chord_columns_use_utf16_code_units"/>
    </requirement>
    <requirement id="R-034" priority="MUST" origin="code" source="codebase_audit:FR-034">
      <title>Transpose</title>
      <statement>Transposition MUST move by a semitone or whole step, change only chords, and spell for the resulting key.</statement>
      <verification>Given the chart controls, minus/plus half moves one semitone and minus/plus 1 moves two; chord roots and slash basses change, lyrics do not, and spelling follows the conventional spelling of the resulting key.</verification>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:295-301"/>
      <evidence kind="code" ref="app/transpose.js:45 transposeChord, :116 keyAfter"/>
      <evidence kind="doc" ref="README.md:137-138"/>
      <evidence kind="test" ref="app/test/unit/transpose.test.js:11"/>
    </requirement>
    <requirement id="R-035" priority="MUST" origin="code" source="codebase_audit:FR-035">
      <title>Capo</title>
      <statement>Capo MUST range 0 to 11, and the key badge MUST show written and sounding keys when a capo is set.</statement>
      <verification>Capo ranges 0 to 11; with a capo set, the key badge shows written and sounding keys.</verification>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:148,264-267"/>
      <evidence kind="code" ref="app/transpose.js:90 soundingKey"/>
      <evidence kind="doc" ref="README.md:139-140"/>
      <evidence kind="test" ref="app/test/unit/transpose.test.js:26"/>
    </requirement>
    <requirement id="R-036" priority="MUST" origin="code" source="codebase_audit:FR-036">
      <title>Conservative transposition</title>
      <statement>Only clearly recognized chord tokens MUST transpose; prose, labels, tab and annotations MUST stay unchanged.</statement>
      <verification>Only clearly recognized chord tokens transpose; prose, section labels, tablature, parenthesized or bracketed annotations and ambiguous tokens stay unchanged.</verification>
      <evidence kind="code" ref="app/server/chartParser.js:73 decoratedChordAnalysis, :160 transposeDecoratedRawLines"/>
      <evidence kind="doc" ref="README.md:149-150"/>
      <evidence kind="test" ref="app/test/unit/chartParser.test.js (FR-034 does not transpose prose)"/>
    </requirement>
    <requirement id="R-037" priority="MUST" origin="code" source="codebase_audit:FR-037">
      <title>Starting key and reset</title>
      <statement>A chart MUST open at the entry override, else preferred key, else written key, with the matching capo; Reset MUST return there.</statement>
      <verification>A chart opens at the entry override, else the song's preferred key, else the written key (else C), with the matching capo; Reset returns to that starting point.</verification>
      <evidence kind="code" ref="app/src/setlistOverrides.js:1 resolveStartingPerformance"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:74-86,149"/>
      <evidence kind="doc" ref="README.md:141"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:15"/>
    </requirement>
    <requirement id="R-038" priority="MUST" origin="code" source="codebase_audit:FR-038">
      <title>Save key</title>
      <statement>Save key MUST store preferred_key and default_capo without changing chart text, queued when offline.</statement>
      <verification>In song context, Save key stores the displayed key and capo as preferred_key and default_capo without changing chart text; offline it is queued.</verification>
      <evidence kind="code" ref="app/src/setlistOverrides.js:9 buildPerformanceSaveTarget"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:155-228"/>
      <evidence kind="doc" ref="README.md:142-147"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:76"/>
    </requirement>
    <requirement id="R-039" priority="MUST" origin="code" source="codebase_audit:FR-039">
      <title>Original key isolation</title>
      <statement>The original key MUST be shown separately and never changed by transposition, capo or overrides.</statement>
      <verification>The original key displays separately and is never changed by transposition, capo or setlist overrides.</verification>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:311-314"/>
      <evidence kind="doc" ref="README.md:145-147"/>
      <evidence kind="test" ref="app/test/e2e/original-key.spec.js:4"/>
    </requirement>
    <requirement id="R-040" priority="MUST" origin="code" source="codebase_audit:FR-040">
      <title>Swipe navigation</title>
      <statement>Swipe left and right MUST move to the next and previous song in the current list or setlist, with neighbor titles shown. Without touch, selecting a neighbor title or pressing the right or left arrow key MUST do the same.</statement>
      <verification>On an open chart, a horizontal swipe over 60 px and 1.5 times the vertical distance moves left to next and right to previous in the current list or setlist; neighbor titles show at the bottom. Selecting the right title or pressing the right arrow key moves to the next song, and the left title or left arrow key to the previous one. After an edit is saved the chart stays in the same list or setlist.</verification>
      <evidence kind="code" ref="app/src/hooks.js:26 useSwipe"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:106,332-344"/>
      <evidence kind="doc" ref="README.md:151-153"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:109"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:193"/>
    </requirement>
    <requirement id="R-041" priority="SHOULD" origin="code" source="codebase_audit:FR-041">
      <title>Bottom navigation hidden</title>
      <statement>Bottom navigation SHOULD be hidden on chart and edit screens.</statement>
      <verification>The Songs/Setlists/Settings navigation is hidden on chart and edit screens.</verification>
      <evidence kind="code" ref="app/src/App.jsx:238"/>
      <evidence kind="doc" ref="README.md:95-96"/>
      <evidence kind="test" ref="app/test/e2e/songs-list-controls.spec.js:75"/>
    </requirement>
    <requirement id="R-042" priority="MUST" origin="code" source="codebase_audit:FR-042">
      <title>Auto-scroll controls</title>
      <statement>Auto-scroll MUST open paused at 10 CSS px/s with Start/Pause and Slower/Faster in steps of 5 between 5 and 40.</statement>
      <verification>Each chart opens with auto-scroll paused at 10 CSS px/s; Start/Pause toggle it; Slower/Faster step by 5 between 5 and 40.</verification>
      <evidence kind="code" ref="app/src/lib/autoScroll.js:1-4"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:346-358"/>
      <evidence kind="doc" ref="README.md:160-164"/>
      <evidence kind="test" ref="app/test/e2e/chart-auto-scroll.spec.js:30"/>
    </requirement>
    <requirement id="R-043" priority="MUST" origin="code" source="codebase_audit:FR-043">
      <title>Auto-scroll behavior</title>
      <statement>Auto-scroll MUST continue from manual scroll positions, stop at the bottom, pause on a hidden page, and ignore frame gaps over 1,000 ms.</statement>
      <verification>While running, manual scrolling continues from the new position; it stops at the bottom (shows At bottom), pauses when the page is hidden until Start, and a frame gap over 1,000 ms holds position without a catch-up jump.</verification>
      <evidence kind="code" ref="app/src/lib/autoScroll.js:6,43-79"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:59-61"/>
      <evidence kind="doc" ref="README.md:164-169"/>
      <evidence kind="test" ref="app/test/unit/autoScroll.test.js"/>
    </requirement>
    <requirement id="R-044" priority="SHOULD" origin="code" source="codebase_audit:FR-044">
      <title>Theme</title>
      <statement>Settings SHOULD offer Light, Dark and System themes, default System, persisted per device.</statement>
      <verification>Settings offers Light, Dark and System (default), System follows the device live, the choice persists per device in localStorage ccm-theme-preference, and unavailable storage falls back to System.</verification>
      <evidence kind="code" ref="app/src/lib/theme.js:1-60"/>
      <evidence kind="code" ref="app/index.html:10-27"/>
      <evidence kind="doc" ref="README.md:272-277"/>
    </requirement>
    <requirement id="R-045" priority="SHOULD" origin="code" source="codebase_audit:FR-045">
      <title>Chart text size</title>
      <statement>Settings SHOULD offer five chart text sizes from 0.85x to 1.15x, persisted per device, and every chart SHOULD offer smaller and larger buttons, in the bar with the auto-scroll controls, that step through the same sizes.</statement>
      <verification>Settings offers five chart sizes from 0.85x to 1.15x in 7.5% steps, persisted per device in localStorage ccm-chart-size; chords and lyrics scale together. In the bar at the bottom of the chart screen, beside the auto-scroll controls, a smaller button and a larger button move one size at a time and are disabled at the smallest and largest size; the choice is the same setting that Settings shows and it persists across a reload.</verification>
      <evidence kind="code" ref="app/src/lib/chartDisplay.js:1-45"/>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:340-347"/>
      <evidence kind="doc" ref="README.md:286-292"/>
      <evidence kind="test" ref="app/test/unit/chartDisplay.test.js:17"/>
      <evidence kind="test" ref="app/test/e2e/chart-text-size.spec.js:5"/>
    </requirement>
    <requirement id="R-046" priority="MUST" origin="code" source="codebase_audit:FR-046">
      <title>Create setlist</title>
      <statement>Users MUST be able to create a setlist with a required name, optional date-only gig date and notes.</statement>
      <verification>The user creates a setlist with a required name, optional date-only gig date and optional notes.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:40-55 validateMetadata, :123-131"/>
      <evidence kind="code" ref="app/src/views/SetlistListView.jsx:21-47"/>
      <evidence kind="doc" ref="README.md:243-244"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:9"/>
    </requirement>
    <requirement id="R-047" priority="MUST" origin="code" source="codebase_audit:FR-047">
      <title>Edit setlist metadata</title>
      <statement>Users MUST be able to edit setlist name, date and notes; blanks clear date and notes; a blank name is rejected.</statement>
      <verification>The user edits name, date and notes; blank date or notes clears them; a blank name is rejected.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:40-55"/>
      <evidence kind="code" ref="app/src/setlistMutations.js:16"/>
      <evidence kind="doc" ref="README.md:251-253"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:15"/>
    </requirement>
    <requirement id="R-048" priority="MUST" origin="code" source="codebase_audit:FR-048">
      <title>Delete setlist</title>
      <statement>Deleting a setlist MUST ask for confirmation and remove its entries but not the songs.</statement>
      <verification>Deleting a setlist asks for confirmation and removes the setlist and its entries; songs stay in the library.</verification>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:109-122"/>
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:126 ON DELETE CASCADE"/>
      <evidence kind="doc" ref="README.md:254-255"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js"/>
    </requirement>
    <requirement id="R-049" priority="MUST" origin="both" source="codebase_audit:FR-049">
      <title>Add entry, duplicates allowed</title>
      <statement>Users MUST be able to add any song, including duplicates, with optional key override, capo override (0 to 11) and note; Add song MUST validate key and capo before queueing.</statement>
      <verification>Given Add song with key override H or capo 12, the app shows an error and queues nothing; given a valid entry, it is appended, including a song already in the setlist.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:148-160"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:168-189,304"/>
      <evidence kind="doc" ref="README.md:245-247"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:566"/>
    </requirement>
    <requirement id="R-050" priority="MUST" origin="code" source="codebase_audit:FR-050">
      <title>Key override validation</title>
      <statement>Setlist key overrides MUST be one of the 21 key spellings with optional m, else 400; song key fields stay free text.</statement>
      <verification>A setlist key override must be one of C, B#, C#, Db, D, D#, Eb, E, Fb, E#, F, F#, Gb, G, G#, Ab, A, A#, Bb, B, Cb with optional m, else 400; song key fields have no such validation.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:5-6,73"/>
      <evidence kind="code" ref="app/src/setlistMutations.js:1-5,42-46"/>
      <evidence kind="doc" ref="README.md:257-260"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:307"/>
    </requirement>
    <requirement id="R-051" priority="MUST" origin="code" source="codebase_audit:FR-051">
      <title>Reorder</title>
      <statement>Reorder MUST save the full order atomically and require every current entry exactly once.</statement>
      <verification>The user moves entries up or down; the full order is saved atomically and must list every current entry exactly once, else 400.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:179-193"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:193-207"/>
      <evidence kind="doc" ref="README.md:248-249"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:340"/>
    </requirement>
    <requirement id="R-052" priority="MUST" origin="code" source="codebase_audit:FR-052">
      <title>Remove entry</title>
      <statement>Removing an entry MUST close the position gap.</statement>
      <verification>The user removes an entry and the remaining entries close the position gap.</verification>
      <evidence kind="code" ref="app/server/setlistMutations.js:170-178"/>
      <evidence kind="doc" ref="README.md:248-249"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js"/>
    </requirement>
    <requirement id="R-053" priority="MUST" origin="code" source="codebase_audit:FR-053">
      <title>Edit entry</title>
      <statement>Entry key, capo and note MUST be editable in place; blank clears an override; capo 0 is explicit.</statement>
      <verification>The user edits an entry's key override, capo override and note in place; blank key or capo clears the override; capo 0 is an explicit override.</verification>
      <evidence kind="code" ref="app/src/setlistMutations.js:35 buildSetlistEntryPayload"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:67-85 validateEntryPatch"/>
      <evidence kind="doc" ref="README.md:256-261"/>
      <evidence kind="test" ref="app/test/unit/setlistMutations.test.js:28"/>
    </requirement>
    <requirement id="R-054" priority="MUST" origin="code" source="codebase_audit:FR-054">
      <title>Entry overrides when performing</title>
      <statement>Opening from a setlist MUST apply the entry overrides with field-by-field fallback to song defaults, also when swiping.</statement>
      <verification>Opening a song from a setlist applies the entry's overrides, falling back field by field to the song's preferred key and default capo; swiping applies the destination entry's overrides.</verification>
      <evidence kind="code" ref="app/src/setlistOverrides.js:1-7"/>
      <evidence kind="code" ref="app/src/App.jsx:139-145"/>
      <evidence kind="doc" ref="README.md:263-265"/>
      <evidence kind="test" ref="app/test/unit/setlistOverrides.test.js:15"/>
    </requirement>
    <requirement id="R-055" priority="MUST" origin="code" source="codebase_audit:FR-055">
      <title>Save to setlist</title>
      <statement>Save to setlist MUST store key and capo on that entry only.</statement>
      <verification>In setlist context, Save to setlist stores the displayed key and capo on that entry only; song defaults and chart text are unchanged.</verification>
      <evidence kind="code" ref="app/src/views/ChartView.jsx:161-180"/>
      <evidence kind="doc" ref="README.md:265-268"/>
      <evidence kind="test" ref="app/test/e2e/original-key.spec.js:4"/>
    </requirement>
    <requirement id="R-056" priority="SHOULD" origin="code" source="codebase_audit:FR-056">
      <title>Setlist list order</title>
      <statement>Setlists SHOULD list newest gig date first, undated last, then by name, with date and song count.</statement>
      <verification>Setlists list by gig date, newest first with undated last, then name; each row shows the date and song count.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:588-597 listSetlists"/>
      <evidence kind="code" ref="app/src/views/SetlistListView.jsx:113-128"/>
    </requirement>
    <requirement id="R-057" priority="MUST" origin="code" source="codebase_audit:FR-057">
      <title>Offline cache</title>
      <statement>After a sync, songs with charts, setlists with entries, and facets MUST be cached so search, filter, sort and reading work offline.</statement>
      <verification>After a successful sync, every song (with chart), every setlist with entries, and facets are cached in IndexedDB; search, filter, sort, chart reading and setlist reading work with no network.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:1056-1093 syncWithServer"/>
      <evidence kind="doc" ref="README.md:300-313"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:213"/>
    </requirement>
    <requirement id="R-058" priority="MUST" origin="code" source="codebase_audit:FR-058">
      <title>Offline song changes</title>
      <statement>Offline song create, edit, delete and Save key MUST be saved locally, shown immediately and queued.</statement>
      <verification>Song create, edit, delete and Save key made offline are saved locally, shown immediately and queued.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:201 savePendingSong"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:238-270"/>
      <evidence kind="doc" ref="README.md:311"/>
      <evidence kind="test" ref="app/test/e2e/chart-alignment.spec.js:704"/>
    </requirement>
    <requirement id="R-059" priority="MUST" origin="code" source="codebase_audit:FR-059">
      <title>Offline setlist changes</title>
      <statement>Offline setlist operations MUST be saved locally, shown immediately and queued, with unsent operations folded as observed.</statement>
      <verification>Setlist create, metadata, delete, entry add, edit, remove and reorder made offline are saved locally, shown immediately and queued; unsent metadata and same-entry edits fold together, an unsent create plus delete cancels both, and only the latest unsent reorder is kept.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:438 queueSetlistMutation"/>
      <evidence kind="code" ref="app/src/setlistQueue.js:1 enqueueSetlistOperation"/>
      <evidence kind="doc" ref="README.md:236-237,312"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:545"/>
    </requirement>
    <requirement id="R-060" priority="MUST" origin="code" source="codebase_audit:FR-060">
      <title>Temporary local IDs</title>
      <statement>Offline-created records MUST use local IDs that are mapped to server IDs on sync, rewriting dependent entries.</statement>
      <verification>Records created offline get local-{uuid} IDs; on sync they map to server IDs, and queued or cached setlist entries that reference them are rewritten.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:363-366,748-810,889-940"/>
      <evidence kind="doc" ref="README.md:322-323"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:642"/>
    </requirement>
    <requirement id="R-061" priority="MUST" origin="code" source="codebase_audit:FR-061">
      <title>Sync triggers</title>
      <statement>Sync MUST run on app start when online, on reconnect, on Sync now, and after each online change.</statement>
      <verification>Sync runs when the app starts online, when the browser goes from offline to online, on Sync now, and after each online song or setlist change.</verification>
      <evidence kind="code" ref="app/src/hooks.js:271 useSync (auto-sync effect at :314)"/>
      <evidence kind="code" ref="app/src/views/SetlistView.jsx:65-75"/>
      <evidence kind="doc" ref="README.md:315-317"/>
    </requirement>
    <requirement id="R-062" priority="MUST" origin="code" source="codebase_audit:FR-062">
      <title>Push then pull</title>
      <statement>Sync MUST push songs, then setlists, then pull a full snapshot that replaces the cache while keeping records with queued work; a failed push MUST suppress the pull.</statement>
      <verification>Sync pushes queued songs, then setlist operations, then pulls GET /api/export and GET /api/setlists and replaces the cache, keeping local records that still have queued work; a failed push suppresses the pull.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:1056-1073,137-157,395-417"/>
      <evidence kind="doc" ref="README.md:315-317"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:30"/>
    </requirement>
    <requirement id="R-063" priority="MUST" origin="both" source="codebase_audit:FR-063">
      <title>Server wins</title>
      <statement>A queued change answered 409 or 404, a song update or delete answered 400, and a setlist operation answered 400 MUST be discarded in favor of the server copy and reported in Settings.</statement>
      <verification>Given a queued setlist operation answered 400, sync discards that setlist's queued work, keeps the server copy, records a conflict notice, and continues with other work.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:873-881,1034-1040,942-974"/>
      <evidence kind="doc" ref="docs/AGENTS.md Recorded decisions (Conflict policy)"/>
      <evidence kind="doc" ref="README.md:319-321"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:545"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:648"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:588"/>
    </requirement>
    <requirement id="R-064" priority="MUST" origin="code" source="codebase_audit:FR-064">
      <title>Rejected local create stops sync</title>
      <statement>A queued local song create answered 400 MUST stop sync and stay queued.</statement>
      <verification>Given a queued local song create answered with 400, sync stops and the create stays queued.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:875-877"/>
      <evidence kind="doc" ref="docs/FOUND_BUGS.md #9"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:697"/>
    </requirement>
    <requirement id="R-065" priority="MUST" origin="code" source="codebase_audit:FR-065">
      <title>Version tokens</title>
      <statement>Version tokens MUST be UTC timestamps with exactly six fractional digits compared as strings; missing or malformed gets 400, stale gets 409.</statement>
      <verification>Version tokens are UTC timestamps with exactly six fractional digits, compared as exact strings; a missing or other-format token on song update or delete or setlist mutation gets 400; a stale one gets 409 (SONG_VERSION_CONFLICT for songs).</verification>
      <evidence kind="code" ref="app/server/db_ext.js:23-53,227,342"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:7,23-33"/>
      <evidence kind="code" ref="app/db/migrations/0002_monotonic_song_version.sql:4-6"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-063, FR-111"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:202"/>
    </requirement>
    <requirement id="R-066" priority="MUST" origin="code" source="codebase_audit:FR-066">
      <title>Idempotent writes</title>
      <statement>Song updates and setlist mutations MUST carry an operation_id; replays MUST return the stored result and reuse with a different body MUST get 409.</statement>
      <verification>Song update and every setlist mutation require an operation_id UUID (400 otherwise); song create accepts one optionally; a replay returns the stored response (song update adds X-Operation-Replayed: true); reuse with a different body gets 409; song delete carries no operation_id.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:167-181,239-256"/>
      <evidence kind="code" ref="app/server/setlistMutations.js:94-120"/>
      <evidence kind="code" ref="app/server/server.js:99,104-112"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-064"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:642"/>
    </requirement>
    <requirement id="R-067" priority="SHOULD" origin="code" source="codebase_audit:FR-067">
      <title>Delete of a missing song</title>
      <statement>Deleting an already-deleted song with a valid token SHOULD return ok.</statement>
      <verification>Given DELETE /api/songs/:id with a valid token for a song that no longer exists, the server returns {ok:true}.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:352-359"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2 DELETE /api/songs/:id"/>
    </requirement>
    <requirement id="R-068" priority="MUST" origin="code" source="codebase_audit:FR-068">
      <title>Cache-first display</title>
      <statement>Cached songs and charts MUST display before any network response, then reconcile.</statement>
      <verification>Given a cached library, the Songs list and charts display from cache before any network response, then reconcile with the server copy.</verification>
      <evidence kind="code" ref="app/src/lib/songLoading.js loadChartSong"/>
      <evidence kind="code" ref="app/src/hooks.js:56-135"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-066"/>
      <evidence kind="test" ref="app/test/e2e/chart-cache-open.spec.js:109"/>
    </requirement>
    <requirement id="R-069" priority="SHOULD" origin="code" source="codebase_audit:FR-069">
      <title>One sync at a time across tabs</title>
      <statement>Where Web Locks exist, only one tab SHOULD sync at a time.</statement>
      <verification>Where the browser has Web Locks, only one tab syncs at a time; without them sync runs unlocked.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:1047-1052 withSyncLock"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-067"/>
    </requirement>
    <requirement id="R-070" priority="MUST" origin="code" source="codebase_audit:FR-070">
      <title>Settings sync panel</title>
      <statement>Settings MUST show connectivity, last sync, pending counts, conflict counts, the last sync error and Sync now, with library totals when online.</statement>
      <verification>Settings shows Online or Offline (browser connectivity), last-synced time, pending song and setlist change counts, replaced-change counts, the last sync error and Sync now; library totals show only when online.</verification>
      <evidence kind="code" ref="app/src/views/SettingsView.jsx:13-17,82-170"/>
      <evidence kind="doc" ref="README.md:295-296"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:1121"/>
    </requirement>
    <requirement id="R-071" priority="SHOULD" origin="both" source="codebase_audit:FR-071">
      <title>Conflict notices are cumulative</title>
      <statement>Conflict notices SHOULD persist until the user dismisses them in Settings.</statement>
      <verification>Given conflict notices in Settings, Dismiss clears them, and they survive reload until dismissed.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:976-993 appendConflictNotices"/>
      <evidence kind="code" ref="app/src/hooks.js:271 useSync (reads last_sync_conflicts)"/>
      <evidence kind="code" ref="app/src/lib/cache.js:954 clearConflictNotices; app/src/views/SettingsView.jsx:120 Dismiss"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:1114"/>
    </requirement>
    <requirement id="R-072" priority="MUST" origin="code" source="codebase_audit:FR-072">
      <title>Offline creation time</title>
      <statement>An offline-created song MUST sort by its local creation time until synced.</statement>
      <verification>A song created offline sorts by its local creation time until sync, then by the server's creation time.</verification>
      <evidence kind="code" ref="app/src/lib/offlineSongFields.js:2"/>
      <evidence kind="doc" ref="README.md:121-123"/>
      <evidence kind="test" ref="app/test/unit/offlineSync.test.js:371"/>
    </requirement>
    <requirement id="R-073" priority="SHOULD" origin="code" source="codebase_audit:FR-073">
      <title>Later editor save wins</title>
      <statement>When two editors save the same song, the later save SHOULD win without merging.</statement>
      <verification>Given two editors open on the same song, the later save replaces the earlier; fields are not merged.</verification>
      <evidence kind="code" ref="app/src/lib/cache.js:201-263 savePendingSong"/>
      <evidence kind="doc" ref="README.md:323-324"/>
    </requirement>
    <requirement id="R-074" priority="MUST" origin="code" source="codebase_audit:FR-074">
      <title>Manage definitions</title>
      <statement>Manage Genres and Manage Vibes MUST list definitions with song counts, cached for offline viewing. A category list that finishes loading after the user has switched to another category MUST NOT replace the visible list.</statement>
      <verification>Settings, Manage Genres and Manage Vibes, lists one category's definitions with song counts; the last list is cached for offline viewing. Given Manage Genres opened and then Manage Vibes before the Genres request returns, the Genres result does not change the Vibes view.</verification>
      <evidence kind="code" ref="app/src/components/TagDefinitionManager.jsx:36-109"/>
      <evidence kind="code" ref="app/server/db_ext.js:443-453"/>
      <evidence kind="doc" ref="README.md:284-286"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:8"/>
    </requirement>
    <requirement id="R-075" priority="MUST" origin="code" source="codebase_audit:FR-075">
      <title>Definition changes are online-only</title>
      <statement>Definition create, rename and delete MUST require a server connection and be disabled with a message otherwise.</statement>
      <verification>Creating, renaming and deleting definitions need a server response; offline or with the server unreachable, those controls are disabled with a message.</verification>
      <evidence kind="code" ref="app/src/components/TagDefinitionManager.jsx:26,41-58"/>
      <evidence kind="code" ref="app/server/server.js:41-59"/>
      <evidence kind="doc" ref="README.md:288-291"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:78"/>
    </requirement>
    <requirement id="R-076" priority="MUST" origin="code" source="codebase_audit:FR-076">
      <title>Delete an in-use definition</title>
      <statement>Deleting a definition MUST require remove or reassign within the category and the current affected count; affected songs' versions MUST advance. A rename or delete whose definition or assignments changed since the action was prepared MUST answer 409 and change nothing.</statement>
      <verification>Deleting a definition requires mode remove or reassign (to another definition in the same category) and the current affected-song count (409 if it changed); affected songs' versions advance. Given a definition renamed or deleted by another session after this one loaded it, the second action answers 409 and the server copy is unchanged.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:471-584 mutateTagDefinition"/>
      <evidence kind="doc" ref="README.md:291-295"/>
      <evidence kind="test" ref="app/test/e2e/tag-management.spec.js:78"/>
    </requirement>
    <requirement id="R-077" priority="SHOULD" origin="both" source="codebase_audit:FR-077">
      <title>Primary after definition removal</title>
      <statement>When a definition removal leaves a song without a primary Genre, the first remaining Genre by the editor's rule (primary first, then name order) SHOULD become primary.</statement>
      <verification>Given remove-mode deletion of a song's primary Genre, the remaining Genre that comes first by primary-then-name order becomes primary.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:537-568"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:1009"/>
    </requirement>
    <requirement id="R-078" priority="MUST" origin="code" source="codebase_audit:FR-078">
      <title>Definition names</title>
      <statement>Definition names MUST be trimmed, whitespace-collapsed, 1 to 120 characters and unique per category ignoring case.</statement>
      <verification>Definition names are trimmed with whitespace runs collapsed, 1 to 120 characters, unique per category ignoring case (duplicate create gets 409); a Genre and a Vibe may share a name.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:433-441,466"/>
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:21,27"/>
      <evidence kind="doc" ref="README.md:286-288"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:234"/>
    </requirement>
    <requirement id="R-079" priority="MUST" origin="code" source="codebase_audit:FR-079">
      <title>Installable offline shell</title>
      <statement>The app MUST be an installable PWA whose shell opens offline.</statement>
      <verification>The app is an installable PWA whose precached shell opens offline; navigation falls back to index.html except /api paths.</verification>
      <evidence kind="code" ref="app/vite.config.js:50-86"/>
      <evidence kind="doc" ref="README.md:325-326"/>
      <evidence kind="test" ref="app/test/e2e/app-shell.spec.js:3"/>
    </requirement>
    <requirement id="R-080" priority="MUST" origin="code" source="codebase_audit:FR-080">
      <title>Health check</title>
      <statement>GET /healthz MUST return 200 ok when the database answers and 503 otherwise.</statement>
      <verification>GET /healthz returns 200 {"status":"ok"} when the database answers, otherwise 503 {"status":"db_unavailable"}.</verification>
      <evidence kind="code" ref="app/server/server.js:29-36"/>
      <evidence kind="doc" ref="README.md:739-740"/>
      <evidence kind="test" ref="app/test/t11-runner.cjs"/>
    </requirement>
    <requirement id="R-081" priority="MUST" origin="code" source="codebase_audit:FR-081">
      <title>Library stats</title>
      <statement>GET /api/stats MUST return song, tag-definition and setlist totals.</statement>
      <verification>GET /api/stats returns totalSongs, totalTags (Genres plus Vibes) and totalSetlists.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:624-632"/>
      <evidence kind="doc" ref="README.md:740"/>
      <evidence kind="test" ref="app/test/unit/t11MainCounts.test.js"/>
    </requirement>
    <requirement id="R-082" priority="MUST" origin="code" source="codebase_audit:FR-082">
      <title>Migrations at startup</title>
      <statement>The server MUST apply pending numbered migrations before listening and refuse unsafe database states.</statement>
      <verification>On start the server applies pending NNNN_name.sql migrations in order, each in its own transaction under an advisory lock, before listening; it refuses a database with application tables and no recorded migrations, unknown or out-of-order recorded versions, and incompatible bookkeeping.</verification>
      <evidence kind="code" ref="app/server/migrationRunner.js:6-31,89-160"/>
      <evidence kind="code" ref="app/server/server.js:146-156"/>
      <evidence kind="doc" ref="README.md:59-61"/>
      <evidence kind="test" ref="app/test/unit/migrationRunner.test.js:61"/>
    </requirement>
    <requirement id="R-083" priority="MUST" origin="code" source="codebase_audit:FR-083">
      <title>API error shape</title>
      <statement>API errors MUST be JSON {error, code?, category?}, with 500 messages hidden.</statement>
      <verification>API errors are JSON {error, code?, category?}; a 500 returns "Internal error" and hides the message.</verification>
      <evidence kind="code" ref="app/server/server.js:135-143"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs"/>
    </requirement>
    <requirement id="R-084" priority="SHOULD" origin="code" source="codebase_audit:FR-084">
      <title>SPA fallback</title>
      <statement>Non-API GETs SHOULD return the app shell.</statement>
      <verification>Any non-/api GET that is not a static file returns the app shell index.html.</verification>
      <evidence kind="code" ref="app/server/server.js:130-132"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md §2.2"/>
    </requirement>
    <requirement id="R-085" priority="MUST" origin="code" source="codebase_audit:FR-085">
      <title>Batch parse outputs</title>
      <statement>batch_parse MUST write songs.json, report.json and optional per-document JSON, with --strict failing on any document failure.</statement>
      <verification>Given a folder of .docx files (Word lock files skipped), batch_parse writes songs.json, report.json and, with --per-doc, one JSON per document; --strict exits 1 on any document failure; no documents exits 2.</verification>
      <evidence kind="code" ref="pipeline/batch_parse.py:91-205"/>
      <evidence kind="doc" ref="README.md:389-398"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_parser_extracts_metadata_and_song_boundaries"/>
    </requirement>
    <requirement id="R-086" priority="MUST" origin="code" source="codebase_audit:FR-086">
      <title>Song boundaries</title>
      <statement>Only nonempty Word outline headings MUST start songs, supplying title, artist and key without inference.</statement>
      <verification>Only a nonempty Word outline heading starts a song; the heading supplies title, artist and key; missing values stay blank, not inferred.</verification>
      <evidence kind="code" ref="pipeline/chart_parser.py:481 parse_title, :1143 parse_songs"/>
      <evidence kind="doc" ref="README.md §How the parser reads Word documents (570-673)"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_only_effective_outline_headings_start_songs"/>
    </requirement>
    <requirement id="R-087" priority="MUST" origin="code" source="codebase_audit:FR-087">
      <title>Alternate-key headings</title>
      <statement>A heading key D (E) MUST mean written D, alternate E, capo 2; an underivable pair MUST hold the song back (R-131). A capo note in a heading field, such as (Capo 4), (G) Capo 5 or Capo 2, MUST NOT become part of the artist, which is the song's identity (R-094).</statement>
      <verification>A heading key written D (E) means written in D, alternate key E, capo 2; an underivable pair is a blocking diagnostic that holds the song back (R-131). Headings G (Capo 4)<tab>Band, D<tab>(G) Capo 5<tab>Band and G<tab>Capo 2 Band all give the artist Band; the note itself is not stored (the capo number comes only from the key pair or the opening metadata).</verification>
      <evidence kind="code" ref="pipeline/chart_parser.py:443-458 _capo_for_keys"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-081"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_parenthesized_heading_key_sets_capo_without_becoming_artist, test_a_capo_note_in_the_heading_is_not_part_of_the_artist"/>
    </requirement>
    <requirement id="R-088" priority="MUST" origin="code" source="codebase_audit:FR-088">
      <title>Opening metadata</title>
      <statement>Opening Capo, key-BPM and orig key fields MUST fill capo, original key and BPM; conflicts MUST hold the song back (R-131).</statement>
      <verification>Opening Capo N, key-BPM and orig key fields before the chart body fill capo, original key and BPM; conflicting values are a blocking diagnostic that holds the song back (R-131).</verification>
      <evidence kind="code" ref="pipeline/chart_parser.py:636-664,795 extract_opening_metadata"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-082"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_conflicting_opening_metadata_stays_visible_and_blocks_loader"/>
    </requirement>
    <requirement id="R-089" priority="MUST" origin="code" source="codebase_audit:FR-089">
      <title>Primary Genre provenance</title>
      <statement>Each parsed song MUST carry a primary Genre from the cover page, else the filename, with its provenance.</statement>
      <verification>Each parsed song carries primary_genre from the document's cover page, else the filename stem, with primary_genre_source cover_page or filename_fallback.</verification>
      <evidence kind="code" ref="pipeline/batch_parse.py:38-45,118-128"/>
      <evidence kind="doc" ref="README.md:526-529"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_primary_genre_provenance_is_explicit"/>
    </requirement>
    <requirement id="R-090" priority="MUST" origin="code" source="codebase_audit:FR-090">
      <title>Loader preflight</title>
      <statement>The loader MUST reject a batch with invalid parser diagnostics, blocking warnings, missing chart_source or a reparse mismatch before connecting to the database; songs held back by R-131 never reach it, so it is the safety net for a hand-edited or stale songs.json.</statement>
      <verification>Before any database connection, the loader rejects the whole batch for a missing or other parser_diagnostics_version, malformed warnings, any of the four blocking warning codes, a missing or non-text chart_source, a chart_source whose reparse differs from chart_content (strict, confidence included), or a primary Genre without valid provenance.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:108-165,803-812"/>
      <evidence kind="doc" ref="README.md:545-563"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_cli_preflight_rejects_before_database_connection"/>
    </requirement>
    <requirement id="R-091" priority="MUST" origin="both" source="codebase_audit:FR-091">
      <title>Per-song validation blocks the batch</title>
      <statement>The loader MUST reject a batch with blank title or artist, duplicate identity, cross-source collision or out-of-range values before connecting to the database, writing nothing.</statement>
      <verification>Given a songs.json with a blank artist, load_songs.py exits non-zero and reports the failure without opening a database connection, with or without --dry-run.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:168-256,545-546,674-675,813-816"/>
      <evidence kind="doc" ref="README.md:545,564-565"/>
    </requirement>
    <requirement id="R-092" priority="MUST" origin="code" source="codebase_audit:FR-092">
      <title>Dry-run preview</title>
      <statement>--dry-run MUST be read-only and report counts and identities for every plan category without printing chart text.</statement>
      <verification>--dry-run plans in a REPEATABLE READ read-only transaction and prints counts and identities for inserts, existing songs left as they are (with --update-existing also updates and conflicts), held songs, songs missing from the document, baselines to record, collisions, unresolved categories and failures; it never prints chart text.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:664-678,735-746"/>
      <evidence kind="doc" ref="README.md:476-481"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_reimport_updates_only_what_the_document_changed_and_keeps_app_edits_and_enrichment"/>
    </requirement>
    <requirement id="R-093" priority="MUST" origin="code" source="codebase_audit:FR-093">
      <title>Chart diff file</title>
      <statement>Chart differences MUST go to a private update-diff file beside songs.json, and no file when there are none.</statement>
      <verification>With --update-existing, chart differences for updates and conflicts are written to update-diff-{UTC stamp}.txt beside songs.json, on dry runs and loads; no file is written when there are none, and none without --update-existing.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:714-732,822-824"/>
      <evidence kind="doc" ref="README.md:479-480"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_chart_differences_go_to_a_private_file_and_an_unchanged_run_writes_none"/>
    </requirement>
    <requirement id="R-094" priority="MUST" origin="code" source="codebase_audit:FR-094">
      <title>Song matching</title>
      <statement>Songs MUST match on folded title and artist plus exact source document; cross-source or multiple matches MUST block the batch.</statement>
      <verification>Songs match on title and artist ignoring case, curly versus straight quotes, dash style and repeated spaces, plus exact source_document (NULL matches NULL); the same title and artist from another source, or multiple matches, block the batch.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:58-62,89-91,489-525"/>
      <evidence kind="doc" ref="README.md:483-490"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_match_key_ignores_case_quote_and_dash_style_and_spacing"/>
    </requirement>
    <requirement id="R-095" priority="MUST" origin="code" source="codebase_audit:FR-095">
      <title>Three-way update</title>
      <statement>An import MUST leave every song already in the library unchanged, baseline included; with --update-existing it MUST update document-managed fields only where the document changed since the baseline and the library did not, never touching preferred key, release year, secondary Genres, Vibes, setlists or song ID.</statement>
      <verification>Without --update-existing a matched song is counted as left as it is, whatever its document says, and no song, baseline or version changes; new songs are still inserted. With --update-existing, given a matched song, each of title, written key, original key, alternate key, capo, BPM, BeatBuddy structure and chart text (with its structure) is updated only when the document changed since the stored baseline and the library still equals the baseline; with no baseline a blank document value leaves the library alone; preferred key, release year, secondary Genres, Vibes, setlists and the song ID are never changed.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:41-44,360-396,637-648"/>
      <evidence kind="doc" ref="README.md:491-511"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_three_way_merge_rules"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_an_import_adds_new_songs_and_leaves_existing_ones_as_the_library_has_them"/>
    </requirement>
    <requirement id="R-096" priority="MUST" origin="code" source="codebase_audit:FR-096">
      <title>Conflicts and take-document</title>
      <statement>With --update-existing, fields changed on both sides MUST keep the library value and be reported every run; --take-document, which needs --update-existing, MUST apply the document's values for the named songs.</statement>
      <verification>When document and library both moved from the baseline to different values, the library value is kept and reported on every run; --take-document IDs take the document's values for those songs; named IDs with no conflict are reported.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:390-395,426-429,526,744-746"/>
      <evidence kind="doc" ref="README.md:512-514"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_conflict_keeps_the_library_until_the_song_is_named"/>
    </requirement>
    <requirement id="R-097" priority="MUST" origin="code" source="codebase_audit:FR-097">
      <title>Held renames</title>
      <statement>A new song resembling one the document dropped MUST be held as a possible rename unless --add-held is given.</statement>
      <verification>A new document song sharing a title, an artist or the chart with a song of the same document that the document no longer contains is held and reported, not inserted; --add-held inserts it.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:399-411,534-540"/>
      <evidence kind="doc" ref="README.md:515-517"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_respelled_title_updates_in_place_and_a_new_title_is_held_as_a_possible_rename"/>
    </requirement>
    <requirement id="R-098" priority="MUST" origin="code" source="codebase_audit:FR-098">
      <title>Removed songs</title>
      <statement>Songs missing from a re-imported document MUST be reported and never deleted.</statement>
      <verification>Library songs of an imported document that the document no longer contains are reported and never deleted.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:529-533"/>
      <evidence kind="doc" ref="README.md:518"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_songs_removed_from_a_document_are_reported_and_never_deleted"/>
    </requirement>
    <requirement id="R-099" priority="MUST" origin="code" source="codebase_audit:FR-099">
      <title>Primary Genre on update</title>
      <statement>With --update-existing, a matched song without a primary Genre MUST get the document's managed Genre as primary; an existing primary MUST never be replaced.</statement>
      <verification>A matched song with no primary Genre gets the document's Genre as primary when it matches a managed Genre, by adding or promoting; an existing primary is never replaced.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:436-445,650-661"/>
      <evidence kind="doc" ref="README.md:509-511"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_missing_primary_genre_is_set_from_the_document_and_an_existing_one_is_never_replaced"/>
    </requirement>
    <requirement id="R-100" priority="MUST" origin="code" source="codebase_audit:FR-100">
      <title>Inserts and categories</title>
      <statement>Inserts MUST reuse or create artists and assign only existing definitions, never creating them; unresolved labels MUST be reported.</statement>
      <verification>New songs are inserted with artists reused case-insensitively or created; only existing Genre and Vibe definitions are assigned (never created or renamed); the parsed primary Genre becomes primary when it resolves; unresolved labels are reported and skipped.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:463-487,584-626"/>
      <evidence kind="doc" ref="README.md:524-533"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_insert_only_loader_preview_skip_collisions_atomicity_and_concurrency"/>
    </requirement>
    <requirement id="R-101" priority="MUST" origin="code" source="codebase_audit:FR-101">
      <title>Import baselines</title>
      <statement>Import baselines MUST be stored per song on insert and, with --update-existing, on update; --record-baseline MUST only record baselines.</statement>
      <verification>What the document said is stored per song in song_import_baselines on insert and, with --update-existing, on update; --record-baseline only records baselines, changes no song, and refuses --enrich, --take-document, --add-held and --update-existing; a missing baseline table stops the import with a message to restart the app.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:314-320,418-423,629-634,788-794"/>
      <evidence kind="code" ref="app/db/migrations/0005_song_import_baselines.sql:4-8"/>
      <evidence kind="doc" ref="README.md:519-524"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_baselines_can_be_recorded_for_existing_songs_without_changing_them"/>
    </requirement>
    <requirement id="R-102" priority="MUST" origin="code" source="codebase_audit:FR-102">
      <title>Atomic load</title>
      <statement>A load MUST commit all inserts, updates and baselines together or none; rerunning an unchanged document MUST change nothing.</statement>
      <verification>A load commits all inserts, updates and baseline writes in one transaction or none; rerunning an unchanged document changes no row.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:689-706"/>
      <evidence kind="doc" ref="README.md:540-543"/>
      <evidence kind="test" ref="pipeline/tests/test_update.py test_a_failure_rolls_back_updates_and_inserts_together"/>
    </requirement>
    <requirement id="R-103" priority="MUST" origin="code" source="codebase_audit:FR-103">
      <title>Suppressed error details</title>
      <statement>Load and enrichment failures MUST print only the SQLSTATE or error type, never row content.</statement>
      <verification>On a load or enrichment failure the loader prints only the SQLSTATE or exception type, never row content.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:757-761,839-847"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_cli_jsonb_failure_suppresses_chart_content_context"/>
    </requirement>
    <requirement id="R-104" priority="MUST" origin="code" source="codebase_audit:FR-104">
      <title>Import advances versions</title>
      <statement>Loader updates (--update-existing) MUST advance the song version so devices resync.</statement>
      <verification>A loader update, including a primary-Genre-only change, advances the song's updated_at so devices re-sync it.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:647-661"/>
      <evidence kind="doc" ref="README.md:522-523"/>
    </requirement>
    <requirement id="R-105" priority="MUST" origin="code" source="codebase_audit:FR-105">
      <title>Enrichment scope</title>
      <statement>--enrich MUST run after a committed load over the songs that load inserted, and with --update-existing over every song of the imported documents; never with --dry-run, and its failure MUST leave the load committed.</statement>
      <verification>Given --enrich and a committed load, enrichment reads and changes only the songs that load inserted, and makes no request and writes no report when it inserted none; with --update-existing it runs over every song whose source_document is in songs.json; --enrich with --dry-run is refused; an enrichment failure leaves the load committed.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:749-761,788-790,825-826"/>
      <evidence kind="doc" ref="README.md:431-434"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_loader_enriches_only_when_asked_and_only_after_a_committed_load"/>
    </requirement>
    <requirement id="R-106" priority="MUST" origin="code" source="codebase_audit:FR-106">
      <title>Fill only gaps</title>
      <statement>Enrichment MUST fill only missing release_year, original_key and bpm and never overwrite.</statement>
      <verification>Enrichment fills only NULL release_year, original_key and bpm, re-checked under a row lock, and never overwrites a value.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:420-446"/>
      <evidence kind="doc" ref="README.md:436-441"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_scratch_database_write_never_overwrites_a_value_or_category_filled_meanwhile"/>
    </requirement>
    <requirement id="R-107" priority="MUST" origin="both" source="codebase_audit:FR-107">
      <title>Enrichment label rules</title>
      <statement>Enrichment MUST add Vibes only to songs with none and Genres only to songs without a non-primary Genre, within the limits, using managed names; when the song had no Genre, its first added Genre MUST become primary.</statement>
      <verification>Given a song with no Genre, enrichment adds up to ENRICH_MAX_GENRES Genres and marks the first primary; given a song with a primary only, added Genres stay non-primary.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:298-326,449-478"/>
      <evidence kind="doc" ref="README.md:436-441"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_a_song_whose_only_genre_is_its_primary_gets_secondary_genres_up_to_three_in_total"/>
    </requirement>
    <requirement id="R-108" priority="MUST" origin="code" source="codebase_audit:FR-108">
      <title>Gemini request content</title>
      <statement>Enrichment MUST make one Gemini call per song with only title, artist, missing field names and allowed names, never chart text, with the key only in its header.</statement>
      <verification>Each song needing data gets one Gemini call (model gemini-3.1-flash-lite) carrying only title, artist, the missing field names and allowed Genre and Vibe names; chart text is never read or sent; the key goes only in the x-goog-api-key header.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:44-45,69-76,227-245,367"/>
      <evidence kind="doc" ref="README.md:442-450"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_requests_carry_identity_and_managed_names_only"/>
    </requirement>
    <requirement id="R-109" priority="MUST" origin="code" source="codebase_audit:FR-109">
      <title>Gemini value validation</title>
      <statement>Gemini values MUST be kept only when valid: year 1 to 32767, BPM rounded into 1 to 300, key from the allowed list.</statement>
      <verification>Gemini values are kept only if valid: year an integer 1 to 32767, BPM rounded into 1 to 300, key one of 21 names with major or minor.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:192-208"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_invalid_gemini_values_are_not_kept"/>
    </requirement>
    <requirement id="R-110" priority="MUST" origin="both" source="codebase_audit:FR-110">
      <title>Enrichment limits</title>
      <statement>Enrichment MUST stop at ENRICH_GEMINI_CAP calls (default 1000) or 3 consecutive failures, make no request without a key, and report unfilled songs; ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES and ENRICH_MAX_VIBES MUST be settable through the Compose pipeline service.</statement>
      <verification>Given ENRICH_GEMINI_CAP set in app/.env, a Compose pipeline run uses it; given the cap reached or 3 consecutive failures, later songs are reported unfilled.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:79-109,353-380"/>
      <evidence kind="code" ref="app/docker-compose.yml:59-61; app/.env.example:22-24"/>
      <evidence kind="doc" ref="README.md:451-453"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_gemini_cap_stops_calls_and_reports_the_remaining_songs"/>
    </requirement>
    <requirement id="R-111" priority="MUST" origin="code" source="codebase_audit:FR-111">
      <title>Provider bounds</title>
      <statement>Gemini requests MUST respect the 16,384-byte, 1,024-token, 1 MiB and 20 s bounds.</statement>
      <verification>A request body over 16,384 bytes is not sent; output is capped at 1,024 tokens; responses over 1 MiB are rejected; the timeout is 20 s.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:46-49,85,178-182,362"/>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md NFR-011"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_gemini_requests_use_the_twenty_second_timeout_and_bounds"/>
    </requirement>
    <requirement id="R-112" priority="MUST" origin="code" source="codebase_audit:FR-112">
      <title>Enrichment report</title>
      <statement>Each enrichment run MUST write a new human-readable report beside songs.json.</statement>
      <verification>Each run writes a new enrichment-report-{UTC stamp}.txt beside songs.json listing filled and unfilled fields with reasons; nothing reads it back.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:501-532"/>
      <evidence kind="doc" ref="README.md:454-456"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_the_report_distinguishes_no_usable_labels_from_an_unusable_answer"/>
    </requirement>
    <requirement id="R-113" priority="MUST" origin="code" source="codebase_audit:FR-113">
      <title>Rerun is a no-op when complete</title>
      <statement>Enrichment of a document with no gaps MUST make no requests or changes.</statement>
      <verification>Given a document whose songs have no gaps, enrichment makes no requests and no changes.</verification>
      <evidence kind="code" ref="pipeline/enrich_songs.py:308-309"/>
      <evidence kind="doc" ref="README.md:432-434"/>
      <evidence kind="test" ref="pipeline/tests/test_enrichment.py test_a_complete_song_makes_no_requests"/>
    </requirement>
    <requirement id="R-114" priority="MUST" origin="code" source="codebase_audit:FR-114">
      <title>One-command import</title>
      <statement>scripts/import-documents MUST parse and preview by default and, with apply, back up first (stopping on failure) and then load and enrich.</statement>
      <verification>scripts/import-documents builds the pipeline image, parses pipeline/docs and prints the dry run; with -Apply or --apply it takes a backup (stopping if it fails), then loads with --enrich, or with --record-baseline and no enrichment; -UpdateExisting or --update-existing is passed through to the loader. The preview also cleans each document into a working copy (R-134), holds back failing songs and writes pipeline/docs/NeedsFixes.docx and the needs-fixes report (R-131 to R-133), and finishes with exit status 0 when held-back songs are the only problem.</verification>
      <evidence kind="code" ref="scripts/import-documents.ps1:33-51"/>
      <evidence kind="code" ref="scripts/import-documents.sh"/>
      <evidence kind="doc" ref="README.md:423-428"/>
    </requirement>
    <requirement id="R-115" priority="MUST" origin="code" source="codebase_audit:FR-115">
      <title>Backup</title>
      <statement>Backups MUST be verified pg_dump archives named by database and time, keeping the newest 14 by default.</statement>
      <verification>scripts/backup writes a pg_dump custom archive to backups/{DB}-YYYYMMDD-HHMMSS.dump, succeeds only if it is nonempty and pg_restore --list passes, and keeps the newest 14 per database by default.</verification>
      <evidence kind="code" ref="scripts/backup.sh:9,22-31"/>
      <evidence kind="code" ref="scripts/backup.ps1:3,39"/>
      <evidence kind="doc" ref="README.md:676"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:266"/>
    </requirement>
    <requirement id="R-116" priority="MUST" origin="code" source="codebase_audit:FR-116">
      <title>Restore</title>
      <statement>Restore MUST require confirmation, validate the archive and take a safety backup first.</statement>
      <verification>scripts/restore refuses without --yes or -Force, validates the archive, takes a safety backup (stopping if it fails), then runs pg_restore --clean --if-exists --exit-on-error.</verification>
      <evidence kind="code" ref="scripts/restore.sh:16-29"/>
      <evidence kind="doc" ref="README.md:688"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:266"/>
    </requirement>
    <requirement id="R-117" priority="SHOULD" origin="code" source="codebase_audit:FR-117">
      <title>Safety backups follow normal retention</title>
      <statement>Safety backups SHOULD follow normal retention.</statement>
      <verification>A restore's safety backup uses the ordinary name pattern and is pruned by later default backups.</verification>
      <evidence kind="code" ref="scripts/restore.sh:27"/>
      <evidence kind="code" ref="scripts/backup.sh:30"/>
      <evidence kind="doc" ref="README.md:688-690"/>
    </requirement>
    <requirement id="R-118" priority="MUST" origin="both" source="codebase_audit:FR-118">
      <title>Full corpus imported</title>
      <statement>The import pipeline MUST pass four end-to-end import cases with scripts/import-documents: one document, an updated version of that document, two documents in the folder, and four documents in the folder.</statement>
      <verification>For each case the import completes without error; the dry run shows the expected inserts, updates and unchanged songs; an immediate rerun changes nothing (no duplicates); songs loaded by earlier cases are unchanged unless their document changed; every chart from each loaded document is hand-checked and renders correctly; any incorrect chart is recorded and fixed before the case passes. From version 1.5 a song that fails parsing is held back in NeedsFixes.docx (R-131 to R-133) and is not loaded, so the hand-check covers the loaded songs and the case passes when NeedsFixes.docx holds no unfixed song from its documents.</verification>
      <evidence kind="doc" ref="docs/v1/REQUIREMENTS.md FR-099 (TASKS T14)"/>
      <evidence kind="doc" ref="README.md:1094"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md 2026-12-12 entry (122 songs, Lite.docx only)"/>
    </requirement>
    <requirement id="R-119" priority="MUST" origin="both" source="codebase_audit:FR-119">
      <title>Physical tablet acceptance</title>
      <statement>The trimmed tablet checklist MUST pass on the physical tablet: airplane-mode relaunch, open a chart, transpose, make a queued edit, then reconnect and sync.</statement>
      <verification>On the installed tablet in airplane mode the app relaunches, opens a cached chart and transposes it; an edit made offline is queued and, after reconnecting, syncs with Settings showing 0 pending.</verification>
      <evidence kind="doc" ref="docs/ANDROID_SETUP.md §Real-device acceptance checklist"/>
      <evidence kind="doc" ref="README.md:1094-1095"/>
    </requirement>
    <requirement id="R-120" priority="MUST" origin="chat" source="user_decision:Q31">
      <title>Song capo and BPM ranges</title>
      <statement>The editor MUST accept capo 0 to 11 and BPM 1 to 300, and the server MUST answer 400 for capo outside 0 to 11 or BPM outside 1 to 32767, so invalid values never reach the queue as a 500.</statement>
      <verification>Given capo 12 or BPM 0 in the editor, save shows an error; given PUT /api/songs/:id with capo 12 or BPM 40000, the server answers 400 and a queued update with it is discarded as server-wins.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:90-91,190-191,223-224,279-281"/>
      <evidence kind="code" ref="app/src/views/EditView.jsx:166-171"/>
      <evidence kind="test" ref="app/test/integration/t11-api.test.cjs:975"/>
      <evidence kind="test" ref="app/test/e2e/offline-setlists.spec.js:416"/>
    </requirement>
    <requirement id="R-121" priority="SHOULD" origin="chat" source="user_decision:Q45">
      <title>Request timeouts and pool resilience</title>
      <statement>Client API requests SHOULD time out after about 15 s; the server SHOULD handle pool errors without crashing and use a 5 s connect timeout and a 30 s statement timeout.</statement>
      <verification>Given a server that never answers, a sync attempt ends with an error after about 15 s; given an idle database client error, the server keeps running.</verification>
      <evidence kind="code" ref="app/src/lib/api.js:16,25"/>
      <evidence kind="code" ref="app/server/db.js:10-17"/>
    </requirement>
    <requirement id="R-122" priority="MUST" origin="chat" source="owner_constraint:2026-12-14">
      <title>Parser output stability</title>
      <statement>Changes to pipeline/chart_parser.py or the chart_source format MUST keep the output for existing documents byte-identical; otherwise --record-baseline from the same documents MUST run before the next real import.</statement>
      <verification>Given the current documents parsed before and after a parser change, songs.json chart_source and chart_content are identical, or a recorded re-baseline precedes the next import.</verification>
      <evidence kind="code" ref="pipeline/load_songs.py:360-396 merge_fields"/>
      <evidence kind="code" ref="pipeline/chart_parser.py:1654 parse_ordinary_chart_source"/>
    </requirement>
    <requirement id="R-123" priority="MUST" origin="chat" source="owner_constraint:2026-12-14">
      <title>Applied migrations are immutable</title>
      <statement>Applied migration files (0001 to 0005) MUST NOT be changed, renamed or removed; schema changes MUST be new numbered files.</statement>
      <verification>Given the chords database, the app starts and the runner reports no unknown or mismatched recorded migration.</verification>
      <evidence kind="code" ref="app/server/migrationRunner.js:111-127"/>
      <evidence kind="code" ref="app/db/migrations/0005_song_import_baselines.sql:4-8"/>
    </requirement>
    <requirement id="R-124" priority="MUST" origin="chat" source="user_decision:Q48">
      <title>Full test run before changes</title>
      <statement>The pytest suite and the T11 API and E2E suites MUST pass against a scratch database before SPEC-driven changes begin and before any parser change.</statement>
      <verification>Given a scratch database, pytest and npm run test:t11 report no failures, and the main database counts are unchanged.</verification>
      <evidence kind="test" ref="pipeline/tests"/>
      <evidence kind="test" ref="app/test/t11-runner.cjs"/>
    </requirement>
    <requirement id="R-125" priority="SHOULD" origin="chat" source="user_decision:Q43">
      <title>Authoritative documents</title>
      <statement>SPEC.md and the root README SHOULD be the authoritative documents; docs/v1/HANDOFF.md SHOULD stay archived and app/README.md and pipeline/README.md reduced to pointers or removed.</statement>
      <verification>Given the docs folder and READMEs, no document other than SPEC.md and README.md states requirements or usage that differ from them.</verification>
      <evidence kind="code" ref="README.md:1099-1109"/>
      <evidence kind="code" ref="app/README.md"/>
      <evidence kind="code" ref="pipeline/README.md"/>
    </requirement>
    <requirement id="R-126" priority="SHOULD" origin="chat" source="user_decision:Q49">
      <title>Production compose label</title>
      <statement>docker-compose.prod.yml SHOULD be labeled as a generic Linux host override with its settings unchanged.</statement>
      <verification>Given docker-compose.prod.yml, its header names no cloud provider and its service settings match the previous version.</verification>
      <evidence kind="code" ref="app/docker-compose.prod.yml:1"/>
    </requirement>
    <requirement id="R-127" priority="MUST" origin="chat" source="user_decision:trim-review-TT-007">
      <title>Text and focus contrast</title>
      <statement>Text in the Light and Dark themes MUST meet a 4.5:1 contrast ratio against its effective background, and focus outlines MUST meet 3:1.</statement>
      <verification>In both themes, chart text, chord symbols, the top-bar title, form inputs, the offline banner, danger text and malformed-anchor warnings measure at least 4.5:1 against their effective surfaces, and the focus outline measures at least 3:1.</verification>
      <evidence kind="code" ref="app/src/index.css theme tokens"/>
      <evidence kind="test" ref="app/test/e2e/theme.spec.js (danger text meets contrast on effective surfaces in Light and Dark; malformed-anchor warnings remain visible and themed in Light and Dark)"/>
      <evidence kind="test" ref="app/test/colorContrast.js"/>
    </requirement>
    <requirement id="R-128" priority="MUST" origin="chat" source="user_decision:trim-review-U-4">
      <title>Existing artist spelling is kept</title>
      <statement>Saving a song MUST keep an existing artist's spelling: an artist name that matches an existing artist ignoring case MUST resolve to that artist row without renaming it.</statement>
      <verification>Given an existing artist "Foo Fighters" and a song saved with the artist "foo fighters", the song links to the existing artist row and the artist's name stays "Foo Fighters" for every song of that artist.</verification>
      <evidence kind="code" ref="app/server/db_ext.js:121-130 getOrCreate"/>
    </requirement>
    <requirement id="R-129" priority="MUST" origin="chat" source="user_decision:followup-FU-015">
      <title>Stale editor results are ignored</title>
      <statement>A save or load result that arrives after the user pressed Back or opened another editor session MUST NOT change the visible screen.</statement>
      <verification>Given an editor save in flight, when the user presses Back or opens another song before it returns, then the late result does not navigate or replace the open editor.</verification>
      <evidence kind="code" ref="app/src/App.jsx:53-86 navigationSession, advanceNavigationSession"/>
      <evidence kind="test" ref="app/test/e2e/tag-editing.spec.js:782"/>
    </requirement>
    <requirement id="R-130" priority="MUST" origin="chat" source="user_decision:followup-FU-016">
      <title>Word tab layout</title>
      <statement>The parser MUST map each chord in a tabbed Word paragraph to the lyric column it sits over, ignore paragraph tab stops that do not move a chord, and hold the song back (R-131), with a diagnostic, for tab layouts it cannot map.</statement>
      <verification>Given a document with supported tab layouts, each chord lands on its lyric column; given a paragraph tab stop that moves nothing, the parse is unchanged; given an unsupported layout, the song is held back with the word_tab_placement_unresolved diagnostic and the reason unsupported_tabbed_paragraph_font_or_size (a font other than Courier New) or mixed_font_sizes_in_tabbed_paragraph (mixed run sizes in one paragraph).</verification>
      <evidence kind="code" ref="pipeline/chart_parser.py:44-49,128-298 tab-stop geometry"/>
      <evidence kind="test" ref="pipeline/tests/test_pipeline.py test_paragraph_tab_stops_do_not_change_text_anchors_or_diagnostics, test_supported_tab_layouts_map_chords_to_lyric_columns, test_unsupported_tab_layouts_block_load"/>
    </requirement>
    <requirement id="R-131" priority="MUST" origin="chat" source="user_decision:2026-12-17-needsfixes">
      <title>Failing songs are held back, not blocking</title>
      <statement>When documents are parsed, a song with a blocking warning, a missing chart_source, a chart_source that does not reparse to its chart_content, a heading with no title, no key after the title or no artist, a heading whose artist does not begin with a letter, a digit, a quote or an opening bracket, or a copy of a song that the library already holds from another document or that an earlier document in the same run holds MUST be held back from songs.json and the load, and every other song in the batch MUST load normally. A duplicate is copied to NeedsFixes.docx with DELETE DUPLICATE in front of its title, so the owner sees at once that it is to be deleted, not fixed.</statement>
      <verification>Given one document with a good song and a failing song, the preview exits with status 0, lists the good song as an insert and the failing song as held back with its document, section, line and reason, and never prints chart text; an apply loads only the good song; the loader preflight (R-090) still rejects a hand-edited songs.json that contains the failing song. A song whose heading gives no key, and one whose artist begins with a character such as a slash (a key and slash chord spilled into the artist), are held back the same way, with the causes heading_key_missing and heading_artist_does_not_start_like_a_name in the report, and stay held back until the owner fixes the heading in NeedsFixes.docx. A song with no artist or no title is held back the same way, with the causes heading_artist_missing and heading_title_missing, and is copied to NeedsFixes.docx. Given the same title and artist (folded as in R-094) in two documents, or twice in one, the later copy is held back with the cause duplicate_song and the report names where the other copy is; it is copied to NeedsFixes.docx with DELETE DUPLICATE: in front of its title, stays held back there with the cause delete_this_duplicate and never loads, and deleting it from NeedsFixes.docx settles it (the record of where it came from keeps the copy in its own document skipped). Given a library song with the same title and artist from another document, the copy in the batch is the one held back whatever the order of the documents; the library is read, never changed, when the pipeline runs with a database, and the note "the library was not consulted" is printed when it cannot be read (duplicates are then judged within the run). The loader preflight still rejects a hand-edited songs.json that contains a blank title or artist, a duplicate identity or a cross-source collision (R-091, R-094), and the loader itself still blocks the batch on a collision it finds in the database. A malformed diagnostics version still blocks the whole batch.</verification>
      <evidence kind="code" ref="pipeline/batch_parse.py:111-120,121-300 _song_problems, run"/>
      <evidence kind="doc" ref="README.md:441-486"/>
      <evidence kind="test" ref="pipeline/tests/test_needs_fixes.py test_a_failing_song_is_held_back_and_the_others_load, test_the_loader_preflight_still_rejects_a_failing_song, test_a_song_with_no_key_or_a_faulty_artist_is_held_back_until_it_is_fixed, test_an_artist_that_starts_with_a_capo_note_in_brackets_is_not_held_back, test_a_song_with_no_artist_is_held_back_until_it_has_one, test_a_duplicate_song_is_copied_to_needs_fixes_marked_for_deletion, test_a_song_twice_in_one_document_loads_once, test_a_song_already_in_the_library_from_another_document_is_the_one_held_back"/>
    </requirement>
    <requirement id="R-132" priority="MUST" origin="chat" source="user_decision:2026-12-17-needsfixes">
      <title>NeedsFixes document</title>
      <statement>Each preview and apply MUST copy every held-back song verbatim from its cleaned working copy (R-134) into pipeline/docs/NeedsFixes.docx, adding only songs not already there and never rewriting or removing anything in that file or in any source document, and MUST write a plain-text needs-fixes report beside songs.json that names each held-back song, its document, section, line and cause, and each loaded song that lacks a field such as its key or artist. A new NeedsFixes.docx MUST start with a two-line title page, which the cleanup drops (R-134) and which names no Genre, so that the first song is never taken for the title page.</statement>
      <verification>Given a failing song in a document, after the run NeedsFixes.docx holds that song's paragraphs with identical text, fonts, sizes, tabs and heading, and the source document is byte-identical; a second run with nothing new leaves NeedsFixes.docx byte-identical; after the owner fixes the song in NeedsFixes.docx the next run loads it as an insert with source_document NeedsFixes.docx; failures from a second document are appended and the earlier songs are untouched, including any edits the owner made to them. A new NeedsFixes.docx starts with the two-line title page, the cleaned working copy of it holds none of that page and every song, the first included, still parses, and a song with no origin record falls back to the file name for its Genre and not to the title page. The report lists no chart text, lists a loaded song with a missing field once, and does not list a held-back song a second time under the loaded ones.</verification>
      <evidence kind="code" ref="pipeline/needs_fixes.py:61-171 scan_body, song_bytes, stage_append, TITLE_PAGE"/>
      <evidence kind="code" ref="pipeline/batch_parse.py:301-401 _copy_held_back, _verify_copies, _write_needs_fixes_report"/>
      <evidence kind="doc" ref="README.md:441-486"/>
      <evidence kind="test" ref="pipeline/tests/test_needs_fixes.py test_a_held_back_song_is_copied_verbatim_and_a_rerun_changes_nothing, test_failures_from_a_second_document_are_added_and_owner_edits_survive, test_nothing_is_written_while_needs_fixes_is_open_in_word, test_a_song_with_linked_content_is_reported_not_copied, test_needs_fixes_starts_with_a_two_line_title_page_and_no_song_is_taken_for_it, test_the_report_lists_loaded_songs_with_something_missing"/>
    </requirement>
    <requirement id="R-133" priority="MUST" origin="chat" source="user_decision:2026-12-17-needsfixes">
      <title>A song lives in one document</title>
      <statement>A song that is in NeedsFixes.docx, matched by folded title and artist or by the record of where it was moved from, MUST be skipped in every other document, so no song is loaded from two documents.</statement>
      <verification>Given the same song in Lite.docx and in NeedsFixes.docx, the preview skips Lite's copy and reports it as skipped, with no cross-source collision; after the owner changes the song's title or artist inside NeedsFixes.docx, Lite's copy is still skipped, because pipeline/docs/NeedsFixes.origins.json records the source document, the folded title and artist, and the primary Genre of each song that was moved, and a song loaded from NeedsFixes.docx keeps that Genre; each record made when a song is copied also holds, under reasons, the causes it was held back for, the same text as the needs-fixes report (records made before version 1.15 have none); the record file is not a document, so the import ignores it as input. If the song is already in the library from another document, R-094 still blocks the batch and the report names it.</verification>
      <evidence kind="code" ref="pipeline/batch_parse.py:121-300 skip rule and origin Genre in run"/>
      <evidence kind="doc" ref="README.md:441-486"/>
      <evidence kind="test" ref="pipeline/tests/test_needs_fixes.py test_a_fixed_song_loads_from_needs_fixes_and_not_from_its_document, test_retitling_a_song_in_needs_fixes_does_not_bring_the_original_back, test_a_song_moved_to_needs_fixes_keeps_the_genre_of_its_document, test_the_origins_record_says_why_a_song_was_held_back"/>
    </requirement>
    <requirement id="R-134" priority="MUST" origin="chat" source="user_decision:2026-12-18-cleanup">
      <title>Pre-ingestion cleanup</title>
      <statement>Before parsing, every document, NeedsFixes.docx included, MUST be cleaned into a working copy by a list of single-character rules, and the original MUST NOT be changed. The rules are: curly braces become square brackets, except the braces of an inline chord such as {G} in a line that has words of its own, which is the parser's inline chord notation; curly apostrophes, and the acute accent used as one, become a straight apostrophe; a line made only of bracketed chords loses the brackets; an en dash becomes a hyphen everywhere except a song heading; an ellipsis character becomes three spaced periods; a no-break space or any other space character becomes a plain space; in a song heading, a hyphen or em dash with a space on each side that is followed by a field holding only a key (such as G or G (B)) becomes an en dash. The title page, everything before the first song heading, MUST be dropped from the working copy, and its first plain line MUST still be read as the document's Genre (R-089). A title page of more than two lines of text MUST be reported in the preview and in the needs-fixes report, because a song heading the parser does not recognize would be dropped with it.</statement>
      <verification>Given a document with each of those characters, the working copy under parsed_out/cleaned has them replaced even when a run of text is split across Word runs, and nothing else in document.xml differs; the original document is byte-identical afterwards; a second cleaning of a working copy makes no edits; a bracketed chord inside a lyric line, a lone [G] paragraph and a line such as [Verse] G D are left alone; the song heading keeps its en dash; a song that a curly apostrophe in a tab-aligned line used to hold back now loads; given a title page with a chord-like row and a plain first line, the document loads, the song's primary Genre is that line with source cover_page, and the working copy holds none of the title page, while a document with no title page is unchanged by this step; a no-break space (U+00A0), a four-per-em space (U+2005) and a medium mathematical space (U+205F) each become a plain space, a zero-width space is left alone, and a song whose tab-aligned line held a no-break space now loads; a line written {G}Invented words {C}here keeps its braces and loads as a lyric line with two chords, while {x2}, a row of braced chords and a word in braces still become brackets; a heading written Title - G (B) gets an en dash and so its key, while Title - Artist, a hyphen inside a word, a name that merely starts with a key letter, a hyphen after a tab and a hyphen in a body line are left alone; report.json and the preview list the number of edits per rule and document, the number of title page paragraphs dropped (blank ones count) and how many of them held text; given a title page of three lines of text, the preview prints a warning and the needs-fixes report names the document. A song already in the library whose text a rule changes shows as an update at the next preview (on 2026-12-18 that was 36 songs of Lite.docx and 7 of ClassicRock.docx, none newly failing). New rules are added to the list in pipeline/cleanup.py as edge cases turn up, with a test and a line here.</verification>
      <evidence kind="code" ref="pipeline/cleanup.py:100-113,203-268 RULES, _apply_rule, skip_title_page"/>
      <evidence kind="code" ref="pipeline/batch_parse.py:121-300 cleanup in run"/>
      <evidence kind="doc" ref="README.md:441-486"/>
      <evidence kind="test" ref="pipeline/tests/test_cleanup.py test_curly_apostrophes_and_the_acute_accent_become_straight_even_across_runs, test_an_en_dash_becomes_a_hyphen_everywhere_but_a_song_heading, test_brackets_that_mark_a_chord_inside_a_lyric_or_a_label_are_kept, test_cleaning_changes_only_those_characters_and_a_second_pass_changes_nothing, test_cleaning_lets_a_song_that_a_curly_apostrophe_used_to_block_load, test_the_title_page_is_skipped_for_parsing_but_still_names_the_genre, test_a_document_with_no_title_page_loses_nothing_and_a_second_pass_changes_nothing, test_a_no_break_space_and_other_unusual_spaces_become_a_plain_space, test_cleaning_lets_a_song_that_a_no_break_space_used_to_block_load, test_a_title_page_of_more_than_two_text_lines_is_reported, test_a_hyphen_between_a_heading_title_and_its_key_becomes_an_en_dash, test_cleaning_gives_a_hyphen_heading_its_key, test_the_braces_of_an_inline_chord_in_a_lyric_line_are_kept, test_a_song_written_with_inline_chord_braces_loads_with_its_chords"/>
    </requirement>
    <requirement id="R-135" priority="MUST" origin="chat" source="user_decision:2026-12-20-export">
      <title>Export selection</title>
      <statement>The owner MUST be able to export the entire library, or a selection made from one kind (Genres, artists, Vibes or setlists) with several values allowed, optionally filtered by one other kind, also with several values allowed. Values on the same side combine with OR, and the selection and the filter combine with AND.</statement>
      <verification>Given Genres Blues and Jazz selected and the Vibes Beach and Dance as the filter, the export holds every song that has Genre Blues or Jazz (primary or secondary) and has Vibe Beach or Dance (either or both). With no filter it holds every song of either Genre. Entire library holds every song and takes no filter. A selection that matches no song creates no file and says so.</verification>
    </requirement>
    <requirement id="R-136" priority="MUST" origin="chat" source="user_decision:2026-12-20-export">
      <title>Export file</title>
      <statement>An export MUST be a single Word (.docx) file with each song's heading, a visible details block under the heading, and the chart, with chord columns aligned, each song MUST start on its own page, the chords MUST be bold, and a song that would run only a few lines onto a second page MUST be set one point smaller so that it fits on one page. A setlist selection MUST show each chart as the app shows it when opened from that setlist entry; any other selection MUST show it in the written key as the editor's text shows it.</statement>
      <verification>Given any selection, one .docx is downloaded, in Courier New chart text so that chords stay over their words. Each song has a heading in the heading grammar of the source documents (title, key and alternate key, artist, original key), then a visible block, then the chart. Outside a setlist selection the heading gives the written key, the block gives capo, saved key, BPM, release year, BeatBuddy structure, Genres (primary first) and Vibes, the chart is the editor's text, not transposed, and each song is listed once, sorted by title. A setlist selection has one section per setlist with its songs in play order, and a song in two setlists appears in both. Each of its charts is in the entry's key, else the saved key, else the written key, with the entry's capo, else the saved capo, as the chart screen opens it (R-054); the chords are the ones the screen shows and the capo does not move them. The heading gives that key and no alternate key, the block gives that capo, BPM, release year, BeatBuddy structure, Genres, Vibes and the entry's note, and no saved key. Given an entry that overrides the key to A for a song written in G, its chords and heading are in A. The page is portrait and chart text is 10 point; a song whose widest chart line is over 90 characters has all its chart lines in one smaller size, the largest half point at which that line does not wrap, and other songs stay at 10 point. No chart line wraps, and an empty chart line is as small as the lines around it. The chords of the chart are bold: each chord of a row of chords, including a row that is only chord symbols such as C G7 Am, and each inline {C} marker; lyrics, section labels and notes are not, and the bold does not move any chord off its column. Every song starts a new page, except the first song of the file, so a long song may run over several pages but never shares one; in a setlist selection each setlist after the first also starts a page, and the first song of a setlist stays under its name. No blank page is added at the end. Given a song that, at its size, would leave 1 to 7 chart lines on a second page, its chart is one point smaller (a song already smaller for a wide line goes one point below that size) and the whole song fits on its first page; a song that fits, that runs 8 or more lines over, or that would still not fit when one point smaller, keeps its size. Only the chart changes size: the heading and the details block stay as they are. Where the page breaks is worked out from the fonts, the heading, the details block and, in a setlist selection, the setlist title, and agrees with the line count Word gives for every size and details block measured (60 chart lines at 10 point for a song with no details block, 59 for the first song of the file). A row the importer's rules cannot tell from words, for example one in parentheses, may stay plain.</verification>
    </requirement>
    <requirement id="R-137" priority="MUST" origin="chat" source="user_decision:2026-12-20-export">
      <title>Export screen, online only</title>
      <statement>Export MUST be offered on its own screen reached from Settings, built by the server through a new route, and only while online; GET /api/export MUST keep its response shape.</statement>
      <verification>Settings opens an Export screen. Online, it downloads the file. Offline, or with the server unreachable, the export control is disabled with a message. Edits still waiting to sync are not in the file, and the screen says so while any are pending. GET /api/export answers with the same shape as before.</verification>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="false">
      PostgreSQL schema, migrations 0001-0005 (immutable, applied by the app). Tables: artists, genres, vibes (unique lower(name)); songs (title NOT NULL, artist_id, original_key, performance_key, preferred_key, alt_key, capo_fret smallint 0-11 default 0, bpm smallint gt 0, release_year smallint, bb_structure, chart_content jsonb NOT NULL, chart_source text NULL, source_document, created_at, updated_at); song_genres (PK song_id, genre_id; is_primary; one primary per song; cascade); song_vibes; setlists (name, gig_date date, notes); setlist_songs (PK setlist_id, position; id bigint identity unique; transposed_key; capo_fret 0-11 or NULL; notes; cascade); mutation_receipts (operation_id uuid PK, request_hash, entity_type song or setlist, resource_id, response jsonb; kept after resource delete, never pruned); song_enrichment_runs (no current reader or writer); song_import_baselines (song_id PK cascade, fields jsonb); schema_migrations (version varchar(4) PK, name, applied_at). Triggers: songs and setlists updated_at advance by at least 1 microsecond on each update; any setlist_songs change bumps the parent setlist. Migrations 0001-0005 are immutable (R-123); song_enrichment_runs is kept as provenance (DEC-13).
      <evidence kind="code" ref="app/db/migrations/0001_baseline.sql:11-151"/>
      <evidence kind="code" ref="app/db/migrations/0003_setlist_mutation_contract.sql:1-47"/>
      <evidence kind="code" ref="app/db/migrations/0005_song_import_baselines.sql:4-8"/>
      <evidence kind="code" ref="app/server/migrationRunner.js:101-115"/>
    </contract>
    <contract id="DC-02" external="true">
      HTTP JSON API, same origin, consumed by the PWA including older builds cached on devices. GET /healthz; GET /api/tags [{id g/v/e+n, name, category Genre, Feel (Vibes) or Era, song_count}]; GET/POST /api/tag-definitions; PUT and DELETE /api/tag-definitions/:category/:id (category Genre or Vibe; DELETE body {mode remove or reassign, replacement_id?, expected_song_count}); GET /api/stats {totalSongs,totalTags,totalSetlists}; GET /api/export {exported_at, facets {genres,vibes,artists,eras}, songs [full song]}; GET /api/songs {songs:[list row, no chart]}; GET/POST/PUT/DELETE /api/songs[/:id]; POST /api/setlists/mutations {operation_id, type create, metadata, delete, entry_add, entry_edit, entry_remove or reorder, setlist_id, base_updated_at, payload}; GET /api/setlists, /api/setlists/:id. Song responses carry alias fields chart_written_key, default_capo, beatbuddy_structure, feel, genre beside the column names, and updated_at as YYYY-MM-DDTHH:MM:SS.ffffffZ. Setlist entries carry entry_id as a string. Error codes clients branch on: 400 INVALID_TAG_INPUT, 422 UNKNOWN_TAG_DEFINITION, 422 AMBIGUOUS_TAG_DEFINITION, 409 SONG_VERSION_CONFLICT; header X-Operation-Replayed. POST /api/export/docx {kind "all"} or {kind "genre", "artist", "vibe" or "setlist", values, filter? {kind, values}} (genres, artists and vibes by name, setlists by id) answers the .docx file (R-135, R-137), or 400 INVALID_EXPORT, 422 EXPORT_EMPTY, or 404 for a setlist that does not exist. No query parameters; no other routes.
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
      Device storage, persisted across app updates. IndexedDB chart-manager version 1: stores songs (key id; indexes title, artist, genre), setlists (key id), meta (key key). Meta keys: pending_mutations, last_synced, last_sync_conflicts, facets, song_id_redirects, setlist_id_redirects, entry_id_redirects, managed_tag_definitions. Queue entries: song {entity, id, op_id, local_revision, sent?, sent_payload?, sent_revision?, rejected_code?, rejected_category?}; setlist {entity, setlist_id, type, payload, base_updated_at, op_id, local_revision, sent?}. Local records carry _sync, _pending, _local, _deleted. localStorage: ccm-theme-preference, ccm-chart-size, ccm-song-sort. BroadcastChannel ccm-cache-change; Web Lock ccm-offline-sync. Conflict notices stay in last_sync_conflicts until dismissed (R-071).
      <evidence kind="code" ref="app/src/lib/cache.js:12-57,111-121,229,452"/>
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
      Configuration surface: DATABASE_URL, PORT (server); POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, DB_PORT (default 15432), APP_PORT (default 3000) (Compose); GEMINI_API_KEY, ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES (pipeline; Compose passes GEMINI_API_KEY and the three ENRICH_* variables, R-110); VITE_API_URL (client build); CCM_T11_*, E2E_BASE_URL, E2E_SYSTEM_CHROME, PIPELINE_TEST_DATABASE (tests). Compose services db, app, pipeline (profile pipeline); volume pgdata. VITE_API_URL stays (DEC-13).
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
  <non_goals>
    <non_goal>Authentication, per-user data, or public internet exposure of the app (DEC-1).</non_goal>
    <non_goal>Cloud, Kubernetes, Terraform or a split web/API image (docs/AGENTS.md; infra/ kept untouched, DEC-13).</non_goal>
    <non_goal>A tempo or BPM filter (OPEN_QUESTIONS Q12).</non_goal>
    <non_goal>Merging concurrent edits of one song, or many-writer concurrency beyond 4 devices (OPEN_QUESTIONS Q21).</non_goal>
    <non_goal>Validation of song key fields (OPEN_QUESTIONS Q39).</non_goal>
  </non_goals>
  <later>
    <item>Full-corpus import of about 2,000 charts in about 30 documents with the T14 accuracy check (50 hand-checked charts, at least 95% correct). Replaced as the acceptance target by the four import cases in R-118 (DEC-11); kept here, not dropped.</item>
  </later>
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
    <constraint basis="observed" area="working">Source .docx, parsed output, dumps, backups/, .env, docs/v1/ and infra/ are gitignored.<evidence kind="code" ref=".gitignore:1-42"/></constraint>
    <constraint basis="decided" area="working">Tier T1: validate at boundaries with clear errors; no retries beyond the existing idempotent sync queue; configuration limited to environment variables with defaults.</constraint>
    <constraint basis="decided" area="environment">Access stays tailnet-only through Tailscale Serve; no authentication (DEC-1).</constraint>
    <constraint basis="decided" area="working">The repository is public: secrets, source documents, parsed output, dumps and backups stay gitignored.</constraint>
    <constraint basis="decided" area="technical">Parser output must stay byte-identical for existing documents or be re-baselined (R-122); applied migrations are immutable (R-123).</constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="state" status="addressed by R-120">Song capo_fret and bpm are not range-checked by the editor or server; an out-of-range value hits a CHECK or smallint limit and returns 500. A queued song update answered 500 is not server-wins, so sync throws on it every time and later queued work never pushes.<evidence kind="code" ref="app/server/db_ext.js:199-200,299-301"/><evidence kind="code" ref="app/src/views/EditView.jsx:155-158"/><evidence kind="code" ref="app/src/lib/cache.js:875-877"/></debt>
    <debt severity="high" area="state" status="addressed by R-049 and R-063">Add-song in a setlist queues key and capo overrides without client validation; the server answers 400; pushPendingSetlists rethrows anything but 404 and 409, so that entry blocks every later sync and no UI discards it.<evidence kind="code" ref="app/src/views/SetlistView.jsx:168-189"/><evidence kind="code" ref="app/src/lib/cache.js:472-489,1034"/><evidence kind="code" ref="app/server/setlistMutations.js:73-76"/></debt>
    <debt severity="medium" area="state" status="addressed by R-024">Online New song is POSTed directly, not queued; when the browser reports online but the server is unreachable, the song exists only in the open form.<evidence kind="code" ref="app/src/views/EditView.jsx:234-236"/></debt>
    <debt severity="medium" area="io" status="addressed by R-121">Client fetch has no timeout or abort; a hung server leaves sync and saves pending indefinitely (non-GET requests bypass the service worker timeout).<evidence kind="code" ref="app/src/lib/api.js:20-41"/></debt>
    <debt severity="medium" area="io" status="addressed by R-121">pg Pool has no error listener and no connection or statement timeouts; an idle-client error can crash the process.<evidence kind="code" ref="app/server/db.js:10-12"/></debt>
    <debt severity="medium" area="state" status="addressed by R-071">Conflict notices accumulate in last_sync_conflicts with no clear path; the Settings count only grows.<evidence kind="code" ref="app/src/lib/cache.js:976-993"/></debt>
    <debt severity="low" area="io" status="carried">Non-numeric :id path parameters become NaN in SQL and return 500 instead of 400 or 404.<evidence kind="code" ref="app/server/server.js:83,97,107,123"/></debt>
    <debt severity="low" area="io" status="carried">Without dist/, static and SPA fallback serve public/, which has no index.html.<evidence kind="code" ref="app/server/server.js:21-23,130-132"/></debt>
    <debt severity="low" area="schema" status="carried">Unique index on definitions is lower(name) only; names differing by whitespace runs can coexist and then make assignment resolution 422 AMBIGUOUS.<evidence kind="code" ref="app/db/migrations/0001_baseline.sql:21,27"/><evidence kind="code" ref="app/server/tagDefinitionNames.js:52-59"/></debt>
    <debt severity="low" area="schema" status="carried">Artists resolve by lower(name) only; quote or dash variants create a second artist row (recorded as a known limit in docs/EngineeringLog.md 2026-12-01).<evidence kind="code" ref="pipeline/load_songs.py:259-264,590"/><evidence kind="code" ref="app/server/db_ext.js:121-130"/></debt>
    <debt severity="low" area="auth" status="carried">Compose supplies a committed default database password when .env is absent (loopback-bound).<evidence kind="code" ref="app/docker-compose.yml:14,32,57"/></debt>
    <debt severity="low" area="io" status="carried">Swallowed errors: Settings stats fetch, useTags online failure and artist cache read fail silently.<evidence kind="code" ref="app/src/views/SettingsView.jsx:15"/><evidence kind="code" ref="app/src/hooks.js:228-230"/><evidence kind="code" ref="app/src/components/ArtistAutocomplete.jsx:17"/></debt>
    <debt severity="low" area="io" status="carried">filterSongList parses a string tag_filters with an unguarded JSON.parse.<evidence kind="code" ref="app/src/tagMutations.js:86-88"/></debt>
    <debt severity="low" area="concurrency" status="carried">A load holds SHARE ROW EXCLUSIVE locks on artists, songs, song_genres, song_vibes and song_import_baselines for its whole transaction, blocking app writes meanwhile.<evidence kind="code" ref="pipeline/load_songs.py:33,553-554"/></debt>
    <debt severity="low" area="schema" status="carried">Schema comments describe an outdated chart_content line shape and is_primary as the binder genre "at migration time".<evidence kind="code" ref="app/db/migrations/0001_baseline.sql:35-38,57-67,95-97"/></debt>
  </assumptions_and_debt>
  <open_questions/>
  <components>
    <component class="required" requirement="R-080" ref="app/server/server.js">Express routes, static host, error handler, startup<evidence>Only server entry; Dockerfile CMD node server/server.js; every route has a caller in src/lib/api.js or the healthcheck</evidence></component>
    <component class="required" requirement="R-057" ref="app/server/db.js:listSongs,exportAll,getFacets">Read queries for list, export and facets<evidence>listSongs used by server.js:78; exportAll by server.js:69; getFacets only via exportAll</evidence></component>
    <component class="required" requirement="R-065" ref="app/server/db_ext.js:createSong,updateSongFull,deleteSong,getSongFull">Song CRUD with version checks and receipts<evidence>Called from server.js:83-108</evidence></component>
    <component class="incidental" requirement="R-011" ref="app/server/db_ext.js:mapSongOut">Alias fields (chart_written_key, default_capo, beatbuddy_structure, feel, genre) duplicating column names<evidence>Client reads aliases (HomeView.jsx:142, SetlistView, ChartView); server accepts both spellings in EDITABLE (db_ext.js:134-148)</evidence></component>
    <component class="required" requirement="R-076" ref="app/server/db_ext.js:listManagedTagDefinitions,createTagDefinition,mutateTagDefinition">Definition management<evidence>server.js:43-59; TagDefinitionManager.jsx via api.tagDefinitions</evidence></component>
    <component class="required" requirement="R-010" ref="app/server/db_ext.js:getTags">Filter options with counts<evidence>server.js:37-39; hooks.js useTags</evidence></component>
    <component class="required" requirement="R-017" ref="app/server/tagDefinitionNames.js">Name normalization and definition resolution with FOR SHARE row locks<evidence>Imported by db_ext.js:19-21; 422 codes asserted in e2e/tag-editing.spec.js:655</evidence></component>
    <component class="required" requirement="R-059" ref="app/server/setlistMutations.js:applySetlistMutation">All setlist writes<evidence>server.js:115-117 is the only setlist write route</evidence></component>
    <component class="required" requirement="R-082" ref="app/server/migrationRunner.js">Migration runner<evidence>server.js:147-149; unit/migrationRunner.test.js</evidence></component>
    <component class="incidental" requirement="R-082" ref="app/server/migrate.js:main">npm run migrate CLI with --database<evidence>server/package.json migrate script; README.md:748-750; runMigrations also used by test/t11-runner.cjs</evidence></component>
    <component class="required" requirement="R-027" ref="app/server/chartParser.js">Shared JS chart parser (UMD)<evidence>Required by db_ext.js:18; loaded in browser via /chartParser.js (index.html:31)</evidence></component>
    <component class="incidental" requirement="R-033" ref="app/vite.config.js:bridgeSharedParserSource">Vite virtual-module bridge for the shared parser<evidence>Only mechanism serving the parser to the browser; unit/parserBridge.test.js</evidence></component>
    <component class="required" requirement="R-066" ref="app/db/migrations/0003_setlist_mutation_contract.sql:mutation_receipts">Idempotency receipts<evidence>Read and written in db_ext.js:173,212,247,328 and setlistMutations.js:96,200</evidence></component>
    <component class="dead" requirement="none" ref="app/db/migrations/0004_song_enrichment_runs.sql">song_enrichment_runs table<evidence>grep for song_enrichment_runs outside migrations: no hits in app, pipeline, scripts or tests; its writer was deleted in 3e8df95</evidence></component>
    <component class="required" requirement="R-101" ref="app/db/migrations/0005_song_import_baselines.sql">Import baselines table<evidence>load_songs.py:315,323-331,629-634</evidence></component>
    <component class="required" requirement="R-011" ref="app/src/views">Home, Chart, Edit, SetlistList, Setlist, Settings views<evidence>All rendered from App.jsx:109-226</evidence></component>
    <component class="required" requirement="R-074" ref="app/src/components/TagDefinitionManager.jsx">Definition manager screen<evidence>App.jsx:111-122</evidence></component>
    <component class="required" requirement="R-008" ref="app/src/components/TagPanel.jsx">Filter panel<evidence>HomeView.jsx:98-105</evidence></component>
    <component class="dead" requirement="none" ref="app/src/components/TagPanel.jsx:24 ORDER entries Tempo and Vibe">Sort keys for categories no data source emits<evidence>getTags and buildCachedTagOptions emit only Genre, Feel, Era (db_ext.js:419-421; tagMutations.js:109-111)</evidence></component>
    <component class="required" requirement="R-020" ref="app/src/components/ArtistAutocomplete.jsx">Artist combobox<evidence>EditView.jsx:349</evidence></component>
    <component class="required" requirement="R-062" ref="app/src/lib/cache.js">IndexedDB cache, queue, push-then-pull sync, redirects, conflict log<evidence>Imported by hooks.js and every view; unit/offlineSync.test.js</evidence></component>
    <component class="incidental" requirement="R-069" ref="app/src/lib/cache.js:1047 withSyncLock">Web Locks wrapper<evidence>Single caller syncWithServer; no test</evidence></component>
    <component class="incidental" requirement="R-062" ref="app/src/lib/cache.js:19-33 BroadcastChannel ccm-cache-change">Cross-tab change notification<evidence>notifyCacheChange callers throughout cache.js; consumers via onCacheChange</evidence></component>
    <component class="required" requirement="R-059" ref="app/src/setlistQueue.js">Setlist queue folding and ID resolution<evidence>Imported by cache.js:9-10; unit/setlistQueue.test.js</evidence></component>
    <component class="required" requirement="R-053" ref="app/src/setlistMutations.js">Client setlist payload validation and error text<evidence>SetlistListView.jsx:5, SetlistView.jsx:7, ChartView.jsx:11</evidence></component>
    <component class="required" requirement="R-054" ref="app/src/setlistOverrides.js">Starting key/capo and save target<evidence>ChartView.jsx:10</evidence></component>
    <component class="required" requirement="R-002" ref="app/src/tagMutations.js">Local filtering, tag normalization, pending projections<evidence>hooks.js:9, cache.js:8, EditView.jsx:6</evidence></component>
    <component class="dead" requirement="none" ref="app/src/tagMutations.js:84-85 legacy tags filter; app/src/lib/cache.js:1110 query and tags params">Legacy name-list filter path<evidence>Only caller HomeView.jsx:14-17 passes q and tag_filters; no caller passes tags or query</evidence></component>
    <component class="required" requirement="R-072" ref="app/src/lib/offlineSongFields.js">Offline created_at and primary-Genre projection<evidence>EditView.jsx:7, songSort.js:1</evidence></component>
    <component class="incidental" requirement="R-068" ref="app/src/lib/songLoading.js">Cache-first chart loading with conditional cache writes (the localStorage invalidation markers are removed, DEC-20)<evidence>hooks.js:138 useSong; unit/songLoading.test.js</evidence></component>
    <component class="incidental" requirement="R-068" ref="app/src/lib/latestRequestGate.js">Stale async result guard<evidence>Single caller hooks.js useSongs</evidence></component>
    <component class="dead" requirement="none" ref="app/src/hooks.js:176-189 useSong refresh">Refresh callback returned by useSong<evidence>Only consumer ChartView.jsx:35 destructures song, loading, loadError, setSong; docs/FOUND_BUGS.md #12 notes it unused</evidence></component>
    <component class="required" requirement="R-043" ref="app/src/lib/autoScroll.js">Auto-scroll controller<evidence>ChartView.jsx:12-13; unit/autoScroll.test.js</evidence></component>
    <component class="required" requirement="R-044" ref="app/src/lib/theme.js">Theme preference<evidence>App.jsx:11-12; index.html inline duplicate of the read logic</evidence></component>
    <component class="required" requirement="R-045" ref="app/src/lib/chartDisplay.js">Chart size preference<evidence>App.jsx:13</evidence></component>
    <component class="required" requirement="R-006" ref="app/src/lib/songSort.js">Song sorting<evidence>HomeView.jsx:5</evidence></component>
    <component class="required" requirement="R-029" ref="app/src/lib/chartSwipe.js">Swipe guard for scrollable rows<evidence>ChartView.jsx:5</evidence></component>
    <component class="required" requirement="R-026" ref="app/src/lib/chartRenderer.jsx">Chart renderer with measured anchors and pipe groups<evidence>ChartView.jsx:3</evidence></component>
    <component class="required" requirement="R-016" ref="app/src/lib/managedTagDefinitions.js, app/src/lib/tagDefinitionOptions.js">Definition loading and matching for the editor<evidence>EditView.jsx:9-10</evidence></component>
    <component class="required" requirement="R-031" ref="app/src/lib/songMetadata.js:assignedGenreNames">Genre display ordering<evidence>ChartView.jsx:14, HomeView.jsx:6</evidence></component>
    <component class="required" requirement="R-034" ref="app/transpose.js">Transposition and key math<evidence>ChartView.jsx:6; unit/transpose.test.js</evidence></component>
    <component class="incidental" requirement="R-011" ref="app/src/App.jsx:navigationSession">Navigation token against save/navigation races<evidence>Checked in App.jsx onSaved and onBack handlers</evidence></component>
    <component class="incidental" requirement="R-068" ref="app/src/lib/cache.js:1078-1085; app/src/hooks.js:166-171; app/src/components/TagDefinitionManager.jsx:99-105">Test-only window events and globals in product code<evidence>Consumers are E2E specs only (grep __CCM_TEST_ and ccm:song-load-settled)</evidence></component>
    <component class="speculative" requirement="none" ref="app/src/lib/api.js:18 VITE_API_URL">Cross-origin API base override<evidence>Not set in Dockerfile, compose or .env.example; docs require same origin</evidence></component>
    <component class="speculative" requirement="none" ref="app/src/views/SettingsView.jsx:172-185">Settings Server panel telling users to set VITE_API_URL to a LAN IP<evidence>Serves only the unused override above; contradicts README.md:752-768</evidence></component>
    <component class="dead" requirement="none" ref="app/public/manifest.json">Static manifest file<evidence>No reference in index.html, vite.config.js, src or test; VitePWA generates the served manifest (vite.config.js:56-71)</evidence></component>
    <component class="required" requirement="R-079" ref="app/vite.config.js:VitePWA">Service worker, precache, API NetworkFirst cache<evidence>Build plugin; e2e/app-shell.spec.js</evidence></component>
    <component class="required" requirement="R-086" ref="pipeline/chart_parser.py">Word parser and ordinary-text parser<evidence>Imported by batch_parse.py:35 and load_songs.py:27</evidence></component>
    <component class="incidental" requirement="R-130" ref="pipeline/chart_parser.py:44-49,128-298 tab-stop geometry">Courier New cell metrics, twip mapping, style-chain checks for tabbed paragraphs<evidence>Called from load_paragraphs; about 20 test_pipeline tab tests</evidence></component>
    <component class="required" requirement="R-085" ref="pipeline/batch_parse.py">Batch parse CLI<evidence>import-documents.ps1:35</evidence></component>
    <component class="required" requirement="R-095" ref="pipeline/load_songs.py">Loader: preflight, plan, merge, apply, baselines<evidence>import-documents.ps1:36,48-50</evidence></component>
    <component class="incidental" requirement="R-102" ref="pipeline/load_songs.py:283-311,549-555 lock ordering">Definition FOR SHARE locks plus SHARE ROW EXCLUSIVE table locks for the load<evidence>Single caller load(); concurrency test in test_pipeline</evidence></component>
    <component class="required" requirement="R-105" ref="pipeline/enrich_songs.py">Gemini enrichment step and report<evidence>Imported by load_songs.py:28; called at :754</evidence></component>
    <component class="incidental" requirement="R-110" ref="pipeline/enrich_songs.py:85-86 outage_failures, timeout_seconds">Fixed settings not exposed to configuration<evidence>from_env does not read them (enrich_songs.py:104-109)</evidence></component>
    <component class="required" requirement="R-110" ref="pipeline/enrich_songs.py:94-109 ENRICH_GEMINI_CAP, ENRICH_MAX_GENRES, ENRICH_MAX_VIBES">Enrichment settings<evidence>Compose pipeline service passes the three variables (docker-compose.yml:59-61); .env.example lists them (lines 22-24)</evidence></component>
    <component class="incidental" requirement="R-085" ref="pipeline/Dockerfile:9-12">Runtime image installs requirements-test.txt (pytest) and copies tests<evidence>Same image runs import and tests (README.md:1035)</evidence></component>
    <component class="required" requirement="R-115" ref="scripts/backup.ps1, scripts/backup.sh">Backup<evidence>Called by import-documents and restore</evidence></component>
    <component class="required" requirement="R-116" ref="scripts/restore.ps1, scripts/restore.sh">Restore<evidence>Operator entry point; t11-api refusal tests</evidence></component>
    <component class="required" requirement="R-114" ref="scripts/import-documents.ps1, scripts/import-documents.sh">One-command import<evidence>Operator entry point; README.md:423</evidence></component>
    <component class="required" requirement="R-080" ref="app/docker-compose.yml, app/Dockerfile">Local stack and app image<evidence>README Quick start; HEALTHCHECK uses /healthz</evidence></component>
    <component class="required" requirement="R-085" ref="pipeline/Dockerfile">Pipeline image<evidence>Compose pipeline service build</evidence></component>
    <component class="speculative" requirement="none" ref="app/docker-compose.prod.yml">GCP e2-micro production overrides<evidence>No script or doc invokes it; app/DEPLOY.md says GCP instructions are retired; kept by owner choice (OPEN_QUESTIONS Q17-C)</evidence></component>
    <component class="speculative" requirement="none" ref="infra/ (untracked)">Kubernetes/Terraform planning<evidence>.gitignore:42; AGENTS.md: cloud out of scope</evidence></component>
    <component class="incidental" requirement="R-082" ref="app/test/t11-runner.cjs, t11-guards.cjs, t11-global-setup.cjs, playwright.config.js:5-9">Guarded scratch-database harness for API and E2E<evidence>npm run test:t11; playwright.config.js refuses non-isolated targets</evidence></component>
    <component class="incidental" requirement="none" ref="app/README.md, pipeline/README.md">Sub-READMEs duplicating root README content<evidence>Both tracked and edited in eab6c93; root README.md covers the same sections</evidence></component>
    <component class="incidental" requirement="none" ref="docs/ (tracked except docs/v1/)">Requirements, decisions, logs, handoffs<evidence>.gitignore:37</evidence></component>
  </components>
  <decisions>
    <decision id="DEC-1" bucket="DIRECT_CONFLICT" choice="A (CUSTOM)" refs="R-079, FR-079">Public means the repository; the app stays tailnet-only with no authentication.</decision>
    <decision id="DEC-2" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 057-066,068,070,072,079-083; KEEP-SHOULD 067,069,071,073,084" refs="R-057, R-084, FR-057, FR-084">Offline sync and HTTP API kept.</decision>
    <decision id="DEC-3" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 085-104" refs="R-085, R-104, FR-085, FR-104">Pipeline parse and load kept; R-091 changed per Q35.</decision>
    <decision id="DEC-4" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 105-113" refs="R-105, R-113, FR-105, FR-113">Enrichment kept; R-107 and R-110 changed per Q36 and Q38.</decision>
    <decision id="DEC-5" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 011,012,014-018,021-025; KEEP-SHOULD 013,019,020" refs="R-011, R-025, FR-011, FR-025">Song editing kept; R-024 changed per Q33; R-120 added per Q31.</decision>
    <decision id="DEC-6" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 001-005,007,009; KEEP-SHOULD 006,008,010" refs="R-001, R-010, FR-001, FR-010">Find and sort kept.</decision>
    <decision id="DEC-7" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 026,027,029-031,033-040,042,043; KEEP-SHOULD 028,032,041,044,045" refs="R-026, R-045, FR-026, FR-045">Chart display, transposition and performing kept.</decision>
    <decision id="DEC-8" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 046-055; KEEP-SHOULD 056" refs="R-046, R-056, FR-046, FR-056">Setlists kept; R-049 and R-063 changed per Q32.</decision>
    <decision id="DEC-9" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 074-076,078; KEEP-SHOULD 077" refs="R-074, R-078, FR-074, FR-078">Definitions kept; R-077 changed per Q37.</decision>
    <decision id="DEC-10" bucket="UNDOCUMENTED_IN_CODE" choice="A: KEEP-MUST 114-116; KEEP-SHOULD 117" refs="R-114, R-117, FR-114, FR-117">Backup, restore and import scripts kept.</decision>
    <decision id="DEC-11" bucket="MISSING_IN_CODE" choice="CUSTOM (BUILD NOW)" refs="R-118, FR-118">Full-corpus target replaced by four import cases: one document, its updated version, two documents, four documents; full corpus moved to later.</decision>
    <decision id="DEC-12" bucket="MISSING_IN_CODE" choice="BUILD NOW" refs="R-119, FR-119">Physical-tablet checklist, trimmed per Q47.</decision>
    <decision id="DEC-13" bucket="UNDOCUMENTED_IN_CODE" choice="CONFIRM" refs="R-006">Delete manifest.json, the Settings Server panel and api.js comment, useSong refresh, legacy filter params, TagPanel Tempo/Vibe keys; keep VITE_API_URL override, song_enrichment_runs, ENRICH settings, docker-compose.prod.yml, infra/. Owner answer written as a second DEC-11; read as DEC-13.</decision>
    <decision id="DEC-14" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-091, FR-091">Resolved by Q35: loader rejects per-song failures before connecting (code changes to match README).</decision>
    <decision id="DEC-15" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP (prior owner decisions)" refs="R-120, R-121, R-122, R-123, R-124, R-125, R-126">OPEN_QUESTIONS Q31-Q49 and the three standing constraints (2026-12-14) applied as new or changed requirements.</decision>
    <decision id="DEC-16" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-033, FR-033">Audit X-01 to X-06, X-14, X-15: docs/v1/REQUIREMENTS.md describes removed routes, CCM text, the chord shape {chord,pos} (code uses {sym,pos}), deleted modules and stale env vars; this SPEC supersedes it.</decision>
    <decision id="DEC-17" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-095, R-089, FR-095, FR-089">Audit X-07, X-09, X-18: README says no update mode, batch_parse.py docstring says cover-page Genre only, README says the image installs requirements.txt; code behavior kept, docs to be corrected under R-125.</decision>
    <decision id="DEC-18" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-125, R-126">Audit X-10 to X-13, X-16, X-17: LAN-IP advice removed (DEC-13), stale handoff and duplicate READMEs (R-125), REFACTOR_REPORT open-bug list, prod compose label (R-126).</decision>
    <decision id="DEC-19" bucket="MISSING_IN_CODE" choice="Every chart from a document" refs="R-118">Accuracy check for the four import cases: every chart from each loaded document is hand-checked.</decision>
    <decision id="DEC-20" bucket="UNDOCUMENTED_IN_CODE" choice="Owner answers to the 2026-12-15 trim review" refs="DC-05, R-127, R-128">Drop the localStorage invalidation marker ccm-invalidated-song:{id} from DC-05 (U-1); promote the contrast tests to MUST R-127 (TT-007); keep an existing artist's spelling on save, R-128 (U-4).</decision>
    <decision id="DEC-21" bucket="NEW_FEATURE" choice="Owner answers of 2026-12-20 on the export" refs="R-135, R-136, R-137, DC-02">Word only, one file; to edit and send. Select one kind with several values, filter by one other kind with several values, any value on a side matches, or take the entire library. Written key, except that a setlist export shows each song as played. Details block under each heading. Online only. Loading the file back into the app was at first included and was removed by the owner the same day.</decision>
  </decisions>
  <execution_directives>
    <to_build><ref id="R-091"/><ref id="R-107"/><ref id="R-118"/><ref id="R-119"/><ref id="R-124"/><ref id="R-125"/></to_build>
    <to_delete>
      <item ref="app/public/manifest.json" evidence="No reference in index.html, vite.config.js, src or test; VitePWA generates the served manifest">Unused static manifest</item>
      <item ref="app/src/views/SettingsView.jsx:172-185" evidence="Serves only the unused VITE_API_URL override; contradicts README.md:752-768">Settings Server panel advising a LAN-IP VITE_API_URL</item>
      <item ref="app/src/lib/api.js:8-12" evidence="Comment advises a LAN-IP VITE_API_URL; docs require one HTTPS origin">LAN-IP setup comment</item>
      <item ref="app/src/hooks.js:176-189 useSong refresh" evidence="Only consumer ChartView.jsx:35 does not use it">useSong refresh callback</item>
      <item ref="app/src/tagMutations.js:84-85; app/src/lib/cache.js:1110" evidence="No caller passes tags or query">Legacy tags and query filter parameters</item>
      <item ref="app/src/components/TagPanel.jsx:24" evidence="No data source emits Tempo or Vibe categories">TagPanel Tempo and Vibe sort keys</item>
    </to_delete>
    <invariants_to_preserve><ref id="R-001"/><ref id="R-002"/><ref id="R-003"/><ref id="R-004"/><ref id="R-005"/><ref id="R-006"/><ref id="R-007"/><ref id="R-008"/><ref id="R-009"/><ref id="R-010"/><ref id="R-011"/><ref id="R-012"/><ref id="R-013"/><ref id="R-014"/><ref id="R-015"/><ref id="R-016"/><ref id="R-017"/><ref id="R-018"/><ref id="R-019"/><ref id="R-020"/><ref id="R-021"/><ref id="R-022"/><ref id="R-023"/><ref id="R-025"/><ref id="R-026"/><ref id="R-027"/><ref id="R-028"/><ref id="R-029"/><ref id="R-030"/><ref id="R-031"/><ref id="R-032"/><ref id="R-033"/><ref id="R-034"/><ref id="R-035"/><ref id="R-036"/><ref id="R-037"/><ref id="R-038"/><ref id="R-039"/><ref id="R-040"/><ref id="R-041"/><ref id="R-042"/><ref id="R-043"/><ref id="R-044"/><ref id="R-045"/><ref id="R-046"/><ref id="R-047"/><ref id="R-048"/><ref id="R-050"/><ref id="R-051"/><ref id="R-052"/><ref id="R-053"/><ref id="R-054"/><ref id="R-055"/><ref id="R-056"/><ref id="R-057"/><ref id="R-058"/><ref id="R-059"/><ref id="R-060"/><ref id="R-061"/><ref id="R-062"/><ref id="R-064"/><ref id="R-065"/><ref id="R-066"/><ref id="R-067"/><ref id="R-068"/><ref id="R-069"/><ref id="R-070"/><ref id="R-072"/><ref id="R-073"/><ref id="R-074"/><ref id="R-075"/><ref id="R-076"/><ref id="R-078"/><ref id="R-079"/><ref id="R-080"/><ref id="R-081"/><ref id="R-082"/><ref id="R-083"/><ref id="R-084"/><ref id="R-085"/><ref id="R-086"/><ref id="R-087"/><ref id="R-088"/><ref id="R-089"/><ref id="R-090"/><ref id="R-092"/><ref id="R-093"/><ref id="R-094"/><ref id="R-095"/><ref id="R-096"/><ref id="R-097"/><ref id="R-098"/><ref id="R-099"/><ref id="R-100"/><ref id="R-101"/><ref id="R-102"/><ref id="R-103"/><ref id="R-104"/><ref id="R-105"/><ref id="R-106"/><ref id="R-108"/><ref id="R-109"/><ref id="R-111"/><ref id="R-112"/><ref id="R-113"/><ref id="R-114"/><ref id="R-115"/><ref id="R-116"/><ref id="R-117"/><ref id="R-122"/><ref id="R-123"/><ref id="R-127"/><ref id="DC-01"/><ref id="DC-02"/><ref id="DC-03"/><ref id="DC-04"/><ref id="DC-05"/><ref id="DC-06"/><ref id="DC-07"/><ref id="DC-08"/><ref id="DC-09"/><ref id="DC-10"/><ref id="DC-11"/><ref id="DC-12"/><ref id="DC-13"/></invariants_to_preserve>
  </execution_directives>
  <change_log>
    <entry date="2026-12-14" version="1.0">Reconciled from docs/KICKOFF/SPEC.audit.md (no chat spec), owner decisions DEC-1 to DEC-13, and OPEN_QUESTIONS Q31-Q49. Supersedes docs/v1/REQUIREMENTS.md.</entry>
    <entry date="2026-12-15" version="1.1">Trim review owner decisions (DEC-20): DC-05 no longer lists the localStorage key ccm-invalidated-song:{id}; added R-127 (MUST, text and focus contrast) and R-128 (MUST, existing artist spelling kept on save, to build). Requirements: 128 (106 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-16" version="1.2">Follow-up owner decisions (docs/followup/FOLLOWUP-PLAN.md): added R-129 (MUST, stale editor results are ignored) and R-130 (MUST, Word tab layout); amended R-074 (late category load), R-076 (409 on a changed definition) and R-125 (docs/v1/HANDOFF.md); refreshed kind="test" evidence after the trim (removed lines for R-006, R-020, R-044, R-045; moved lines for R-004, R-026, R-030, R-032, R-058; R-011 now cites the API contract test); fixed the gitignore statements (docs/v1/ only); R-128 is built and leaves to_build; R-011 and R-129 test retag follows in the tests commit. Requirements: 130 (108 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-17" version="1.3">Follow-up fixes built (FU-030 to FU-037): R-024, R-049, R-063, R-071, R-077, R-110, R-120 and R-121 leave to_build. DC-12 now says Compose passes GEMINI_API_KEY and the three ENRICH_* variables (R-110), and the R-110 component is required. Evidence refs added or refreshed for the eight requirements. Requirements: 130 (108 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-17" version="1.4">Owner request during import testing (case 1): a chord line of 82 columns scrolled sideways in a desktop browser at the default size, and the size control was only in Settings. Amended R-045 (SHOULD): every chart also offers smaller and larger buttons, placed in the bar with the auto-scroll controls at the owner's request, that step through the same five sizes (0.85x to 1.15x, unchanged); built, with a unit test and an E2E test. Requirements: 130 (108 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-17" version="1.5">Owner request during import testing (cases 1 to 3): about 40 parser failures in one document took six previews and many hand edits to clear, and 28 more documents are waiting. A song that fails parsing is now held back instead of blocking the batch (new R-131, MUST). Held-back songs are copied verbatim into pipeline/docs/NeedsFixes.docx, which the owner corrects and re-ingests, with a plain-text report of causes (new R-132, MUST). A song in NeedsFixes.docx is skipped in the document it came from, using a small record file so that retitling it inside NeedsFixes.docx does not bring the original back (new R-133, MUST; the record file is an addition to the owner decision). Amended R-087, R-088, R-090, R-114, R-118 and R-130 to match; R-091 and R-094 still block the whole batch. Built the same day, with pipeline/tests/test_needs_fixes.py. chart_parser.py only records where each song starts; its output for Lite.docx and ClassicRock.docx is byte-identical (R-122). Requirements: 133 (111 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-18" version="1.6">Owner request during import testing: a pre-ingestion cleanup step (new R-134, MUST). Each document is cleaned into a working copy before it is parsed, by a list of single-character rules that grows as edge cases turn up: curly braces to brackets, curly apostrophes (and the acute accent used as one) to a straight apostrophe, brackets removed from a line made only of bracketed chords, an en dash to a hyphen except in a song heading (read from the owner as "no en dash in the header", because the parser needs the heading en dash), and an ellipsis character to three spaced periods. Originals are never changed. R-132 and R-114 amended to match. Built the same day, with pipeline/tests/test_cleanup.py. Requirements: 134 (112 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-18" version="1.7">Owner request: the first page of each document is a title page and can be skipped. R-134 now drops everything before the first song heading from the working copy, so a title page can no longer stop the parse; its first plain line is still read as the Genre, so R-089 and the output for existing documents are unchanged (Lite.docx and ClassicRock.docx have no title page). Built with two tests in pipeline/tests/test_cleanup.py. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.8">Owner requests while testing a third document (Pop.docx): a rule for unusual space characters in R-134 (a no-break space, a four-per-em space and a medium mathematical space held back Come On Eileen and Dynamite; the new rule turns any Unicode space character other than a plain space into a plain space, which is wider than the three seen); NeedsFixes.docx now starts with a two-line title page so the title page rule never meets the first song (R-132; the page names no Genre, so a song with no origin record falls back to the file name as before); the needs-fixes report is the single list of what needs hand work, and now also names loaded songs that lack a key or artist (R-132). I added a warning when a title page has more than two lines of text, from the owner's statement that a title page is one or two lines; it only reports, and nothing is kept or dropped differently. The title page count is now reported as paragraphs (blank ones included) and as lines of text. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.9">Owner request while testing a fourth document (Soul.docx): an en dash rule for the heading, next to the existing one for the body (an en dash outside a heading becomes a hyphen, since 1.6). A heading typed with a hyphen between the title and the key loses the key, because the parser needs the en dash there, so cleanup now turns that hyphen into an en dash when what follows it is only a key. It leaves a hyphen followed by anything else (Title - Artist), a hyphen inside a word, and a hyphen after a tab, which would leave the tab in the title and which the owner fixes by hand. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.10">Owner decision on the first Soul.docx preview: Ooh Child "gets a skip" (its heading key E / G pushed "/ G" into the artist), and songs with no key "get a skip too". Both are now held back like any song that fails parsing (R-131), copied into NeedsFixes.docx until the owner fixes the heading there, with the causes heading_key_missing and heading_artist_does_not_start_like_a_name. The artist test is mine, written to catch Ooh Child without a list of titles: an artist that does not begin with a letter, a digit, a quote or an opening bracket (a capo note such as (Capo 4) is not held back, because Cherry Bomb and Midnight Rider are in the library with one). A song with no artist at all still blocks the batch (R-091), unchanged. Lite.docx and ClassicRock.docx have no song without a key, so their output is unchanged. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.11">Owner fixed Everyday People in Soul.docx by writing its chords in the parser's inline form, {G}word, and the cleanup step turned the braces back into brackets, so the song still loaded as raw lines. The brace rule of 1.6 now keeps the braces of an inline chord in a line that has words, and still converts any other brace. The artist test of 1.10 also now lets an artist begin with an opening bracket, because Cherry Bomb and Midnight Rider are in the library with a capo note ahead of the artist and would otherwise have been held back. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.12">The collision check of AltPunk, British and HardRock found two songs with no artist that would have stopped the whole batch (R-091), and the owner asked that a blank artist be held back and that a duplicate song be held back too, with a mark in its heading so that it is clear it is to be deleted. R-131 now holds back a song with no title or no artist, and a copy of a song that another document in the run or the library already holds (the library is read from the database when the pipeline runs, so the copy in the new document is the one held back whatever the order of the documents). A duplicate is copied to NeedsFixes.docx with DELETE DUPLICATE: in front of its title. R-091 and R-094 are unchanged for the loader, which still rejects such songs from a hand-edited songs.json. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.13">The preview of AltPunk, British and HardRock held back Cherry Bomb and Midnight Rider as possible renames: the parser put the capo note of their headings into the artist ("(Capo 4) John Mellencamp"), while the owner had corrected the two library songs to the clean artists in the app. R-087 now says a capo note in a heading field is not part of the artist. The note is dropped, not stored: the capo number still comes only from the key pair or the opening metadata. Three artists change in the current documents (Cherry Bomb, Midnight Rider, Baby I Love Your Way). Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-18" version="1.14">The owner asked for an alphabet on the scroller of the song list, so that the list can be jumped to the title, artist or other value it is sorted on. R-006 (Song sorting, SHOULD) now describes a jump strip beside the list: letters for the Title, Artist, Genre and Vibe sorts, decades for Era and months for Date added; it shows from 20 songs. No new requirement; the 20-song threshold is new and the owner may change it. Requirements: 134 (112 MUST, 22 SHOULD), unchanged.</entry>
    <entry date="2026-12-19" version="1.15">Owner request during import testing: when a song is rejected, the record of where it came from says why. R-133 amended: each record written when a song is copied to NeedsFixes.docx also holds the causes it was held back for, under reasons. Earlier records have none.</entry>
    <entry date="2026-12-19" version="1.16">Owner requests while hand-checking charts: R-040 amended. In a desktop browser, selecting a neighbor title or pressing the right or left arrow key moves to the next or previous song, and after an edit is saved the chart stays in the same list or setlist. No requirement added.</entry>
    <entry date="2026-12-20" version="1.17">Owner decision after hand-checking half of the loaded charts: the library is now the record of every song it holds, so an import changes only by adding new songs. R-095, R-096, R-099, R-101, R-104 and R-114 now apply their update behavior only with --update-existing (-UpdateExisting), which keeps the earlier behavior; R-092 and R-093 report updates, conflicts and the update-diff file only then. R-105 amended: enrichment runs over the songs a load inserted, and over every song of the documents only with --update-existing. R-097 (held renames) and R-098 (removed songs reported) are unchanged. Requirements: unchanged.</entry>
    <entry date="2026-12-20" version="1.18">Owner request while hand-checking charts: the import removed the blank line before a section label such as [CHORUS]. R-030 amended: a blank line before a section label now stays as the last line of the section above it, in the importer and in the editor's parser, and the renderer lets that blank line stand in for the usual section gap. Nothing adds a blank line where the text has none. Existing songs get the missing blank lines through a one-time database update, recorded in the engineering log. Requirement counts unchanged.</entry>
    <entry date="2026-12-20" version="1.19">Owner request: an export function, designed with the owner one question at a time and not yet built. Added R-135 (export selection), R-136 (the Word file), R-137 (Export screen, online only, new route) and R-138 (reloading an export), all MUST, and DEC-21. DC-02 gains POST /api/export/docx; GET /api/export is unchanged. R-089, R-094, R-100, R-131 and R-134 note the exceptions an export file needs. Requirements: 138 (116 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-20" version="1.20">Owner decision before any code: loading an export back into the app is dropped, because an import only adds new songs and supporting it would complicate the importer. R-138 is removed and its number is not reused. The exceptions 1.19 added to R-089, R-094, R-100, R-131 and R-134 are taken out, so those read as they did in 1.18. DEC-21 amended. Requirements: 137 (115 MUST, 22 SHOULD).</entry>
    <entry date="2026-12-20" version="1.21">Owner decision on approving the build plan: a setlist export shows each chart as played, in the key and capo the chart screen opens with from that entry. R-136 and DEC-21 amended; other exports stay in the written key. Requirement counts unchanged.</entry>
    <entry date="2026-12-20" version="1.22">Owner decision: a chart line wider than 90 characters makes the font smaller. The owner chose that the whole song shrinks until it fits, with no smallest size. R-136 amended; the 10 point size and portrait page are stated there. Requirement counts unchanged.</entry>
    <entry date="2026-12-21" version="1.23">Export route built: DC-02 now gives the request and error answers of POST /api/export/docx. Requirement counts unchanged.</entry>
    <entry date="2026-12-21" version="1.24">Owner request after looking at an export in Word: there should be a page break after each song. R-136 amended: every song starts its own page; no blank page at the end. Requirement counts unchanged.</entry>
    <entry date="2026-12-21" version="1.25">Owner request: make the chords bold in the Word file. R-136 amended: the chords of a chord row and inline {C} markers are bold, lyrics and labels are not. Requirement counts unchanged.</entry>
    <entry date="2026-12-21" version="1.26">Owner request: an anti-orphan rule for the Word file. A song that would run 1 to 3 lines onto a second page is set one point smaller so it fits on one page. The owner chose that only a song one page plus 1 to 3 lines long is changed, and that the change is one point. R-136 amended; an empty chart line now takes the size of its song. Requirement counts unchanged.</entry>
    <entry date="2026-12-22" version="1.27">Owner decision: the anti-orphan rule of 1.26 reaches 7 lines instead of 3. Only the body of the song is reduced, by one font size (one point); the heading and the details stay. Added while building: a song is left alone when one point smaller would still not fit it on the page. R-136 amended. Requirement counts unchanged.</entry>
    <entry date="2026-12-22" version="1.28">The export is accepted: the owner exported the whole library and looked through the file in Word, and found it fine. R-135, R-136 and R-137 leave to_build. Before that look the owner corrected two charts in the editor (Foggy Dew and Schnitzelbank Song, each with a chord row joined to its lyric line), which had been set at 5 and 5.5 point by the wide-line rule; no requirement changed. Requirement counts unchanged.</entry>
  </change_log>
  <gate_report stage="reconciler" date="2026-12-14">
    <check n="1" result="pass">DEC-1 to DEC-13 and DEC-19 answered; DEC-14 to DEC-18 record prior decisions and resolved discrepancies; no open questions remain.</check>
    <check n="2" result="pass">Tier T1.</check>
    <check n="3" result="pass">Every requirement has a priority, a MUST or SHOULD statement and a verification.</check>
    <check n="4" result="pass">All 119 audit requirements map to R-001 to R-119; components, contracts, constraints and debt are carried; discrepancies X-01 to X-18 are in DEC-14 to DEC-18.</check>
    <check n="5" result="pass">Every ID in execution_directives resolves to a requirement or data contract in this spec.</check>
    <check n="6" result="na">No chat spec, so no chat R-IDs; audit FR-nnn became R-nnn with the source attribute.</check>
    <summary>All 119 observed behaviors are kept: 100 MUST, 19 SHOULD. Fifteen requirements are new or changed by owner decisions: queued creates, setlist 400 as server-wins with Add song validation, conflict dismissal, editor-rule primary promotion, loader checks before connecting, enrichment primary marking, Compose-settable enrichment limits, capo and BPM validation, timeouts, four end-to-end import cases, the tablet checklist, a full test run, document consolidation and the compose relabel. Six dead or speculative items are deleted. Invariants: parser output stability, immutable migrations and every data contract. Every chart of each imported document is hand-checked (DEC-19). Deferred: the full 2,000-chart import (later).</summary>
  </gate_report>
</requirements_spec>
