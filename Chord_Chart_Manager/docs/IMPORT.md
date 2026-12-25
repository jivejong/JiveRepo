# Import internals

What the `.docx` pipeline does to your documents, and why a song may be held
back. The steps to run an import are in the
[project README](../README.md#import-a-docx-library).

## Cleanup before parsing

Each document is first cleaned into a working copy
under `parsed_out/cleaned`, and the copy is what gets parsed. Your document is
never changed. The rules live in one list in `pipeline/cleanup.py` and grow as
edge cases turn up:

- curly braces `{ }` become square brackets `[ ]`, except the braces of an
  inline chord in a line that has words, as in `{G}word {C}more`, which is how
  inline chords are written (a line starting `[G]word` is read as a section
  label, not a chord);
- curly apostrophes, and the acute accent `´` used as one, become a straight `'`;
- a line made only of bracketed chords, such as `[G] [D] [C] x2`, loses its
  brackets. A chord in brackets inside a lyric line, a lone `[G]`, and a line
  with any other word are left alone;
- an en dash becomes a hyphen everywhere except in a song heading, which needs
  it for the key;
- in a song heading, a hyphen with a space on each side that is followed by
  only a key (`Title - G (B)`) becomes an en dash, so the key is read. A hyphen
  followed by an artist, a hyphen inside a word, and a hyphen after a tab are
  left for you to fix;
- an ellipsis character `…` becomes three spaced periods `. . .`;
- a no-break space, or any other space character that is not a plain space,
  becomes a plain space (Word uses them to hold a gap open, and the parser does
  not read them in a tab-aligned line).
- the title page, everything before the first song heading, is dropped from the
  copy. Its first plain line is still read as the document's Genre. A title
  page is one or two lines of text; the blank lines around them count as
  paragraphs, so the preview shows both counts, and warns if more than two
  lines of text were dropped.

The preview prints how many edits each rule made per document. A song already
in the library whose text a rule changes is left as it is, unless the import runs
with `--update-existing`, where it shows up as an update.

## Held-back songs

Songs that fail parsing are held back, not blocking. A song whose chart the
parser cannot read (an unresolved Word tab layout, an unresolved plain-text
body or ordered chord token, an opening-metadata conflict, a chart that does
not reparse exactly, a heading with no key, no artist or no title, or a heading whose artist starts
with something other than a letter, a digit, a quote or an opening bracket) is left out of `songs.json`, and every other song in the
folder loads as usual. So is a duplicate: a song whose title and artist another document in the run, or the library (read from the database, never changed), already holds. The copy in the batch is the one left out, and the report names the other copy. A duplicate goes to NeedsFixes.docx too, with DELETE DUPLICATE: in front of its title; delete that song from NeedsFixes.docx and it stays settled. On every preview, `batch_parse.py`:

- copies each newly held-back song, byte for byte, from its document into
  `pipeline/docs/NeedsFixes.docx`. The copy keeps fonts, sizes, tabs and the
  heading, so you fix it there in Word. Songs are only ever appended: your
  edits in NeedsFixes.docx are never rewritten, and the source document is
  never touched. If a copy would not parse exactly like its source, or the file
  is open in Word (`~$NeedsFixes.docx` exists), nothing is written and the run
  stops with a message.
- skips a song in its own document once NeedsFixes.docx has it. It matches on
  folded title and artist, and also on a small record,
  `pipeline/docs/NeedsFixes.origins.json`, of where each song came from, so
  correcting a title or artist inside NeedsFixes.docx does not bring the
  original back. The record also keeps the document's Genre for the song, and
  under `reasons` why the song was held back when it was copied (the same causes
  as the needs-fixes report, but kept from run to run). Songs recorded before
  this was added have no `reasons`. Leave that file in place; the import ignores
  it as a document.
- writes `parsed_out/needs-fixes-report.txt`, the one list of what needs hand
  work: each held-back song with its document, section, line and cause, then
  each loaded song that lacks a key or artist, then any title page of more
  than two lines. It holds no chart text and is rewritten on every run, so it
  always shows the current state.
- starts a new NeedsFixes.docx with a two-line title page, which the cleanup
  drops like any title page, so the first song is never taken for it.

Fix the songs in NeedsFixes.docx, run the preview again, and they load like any
other song from `NeedsFixes.docx`. A song that still fails stays held back. The
loader's preflight below still rejects a hand-edited or stale `songs.json`. A
song already in the library from another document that later fails in that
document would still collide across sources (R-094) once fixed in NeedsFixes.docx.

## How the loader works

**Preview** is read-only. It reports proposed inserts, existing songs left as they
are, songs held back as possible renames, songs missing from the document,
blocking identity collisions, unresolved categories, and parser/validation
failures; with `--update-existing` it also reports updates and conflicts. It
prints identities, field names and category labels only, never chart bodies;
chart differences (only with `--update-existing`) go to
`parsed_out/update-diff-<stamp>.txt`. Planning runs in
a repeatable-read, read-only transaction and does not advance sequences.

**Identity.** Title and artist comparisons ignore case, curly versus straight
quotes, dash style and repeated spaces; `source_document` must match exactly, with
NULL matching NULL. A match is compared field by field (see
[Re-importing an edited document](../README.md#re-importing-an-edited-document)) before artist or
Genre/Vibe resolution. A same-title/artist record from another source
or multiple matches blocks the whole batch for a decision, and so do repeated
normalized title/artist inputs with different source documents, even when no
matching database song exists. There is no fuzzy matching or aliasing.

**Genres and Vibes.** The loader never creates or renames definitions.
Explicit categories resolve by the app's category-specific normalization (trim
and collapse whitespace, then compare case-insensitively). Missing or ambiguous
labels are reported and left unassigned. The parsed `primary_genre` (from the
cover page, or from the source filename without one) becomes the song's primary
Genre when it resolves; other Genre assignments are non-primary. An unresolved
primary is reported and no primary is set. Parsed JSON with a nonempty primary
Genre but a missing or invalid `primary_genre_source` is rejected before
database access, with an instruction to reparse using the current parser.

**Apply** reruns the same identity and category planner under locks. For each
normalized category/name key it locks all matching definition rows in ascending
ID order with `FOR SHARE`, then takes locks on the artist, song, and assignment
tables in that order. It does not table-lock the definition catalogs, so an
existing definition cannot be renamed or deleted between lookup and insert. The
complete batch commits together or every inserted row rolls back; there are no
per-song savepoints or partial commits, and no `--truncate`; songs already in the
library change only with `--update-existing`. A rerun of a committed batch inserts
zero rows for existing matches.

**Preflight.** Before opening the database, the loader rejects a batch that
contains any of the following. This also applies to `--dry-run`. (A normal
`batch_parse.py` run has already held such songs back, so these checks are the
safety net for a stale or hand-edited `songs.json`.)

- A song without `parser_diagnostics_version: 1` or without a `warnings` list
  (an empty list is valid). Batch parsing adds both; artifacts made before this
  guard lack them and must be reparsed with `batch_parse.py` from the source
  documents.
- A blocking parser warning: an unresolved Word tab
  (`word_tab_placement_unresolved`), plain-text body
  (`plain_text_body_unresolved`), or ordered chord token
  (`ordered_chord_token_unresolved`), or a conflict between opening metadata
  fields (`opening_metadata_conflict`).
- A song without a `chart_source` (`chart_source_missing`), or whose
  `chart_source`, reparsed with the ordinary chart parser, does not equal its
  `chart_content` exactly. Equality is strict: section and line types, text,
  chord symbols and order, UTF-16 positions, repeat/progression fields,
  spacers, raw content, and confidence fields. Nothing is dropped or normalized
  to make a mismatch pass.
- A song with no artist ("artist must be nonempty text"), unlike the app, which
  stores such a song under "Unknown".

Ordinary low-confidence lines remain review warnings and do not by themselves
block loading.

## How the parser reads Word documents

**Song boundaries.** Only a nonempty effective Word outline heading starts a
song. Outline levels 0–8 are headings; level 9 is body. Direct paragraph
properties override inherited style properties, and the document's default
paragraph style applies when `w:pStyle` is absent. Heading text supplies the
title, artist, and key fields; a missing artist or key stays blank rather than
being inferred. A nonempty heading with unsupported fields is still a song
boundary and carries a located blocking diagnostic, so it cannot silently
become part of the preceding chart. Bold, tabs, title-like wording, dash or
slash notation, `pageBreakBefore`, and explicit or rendered page breaks do not
start songs. An explicit break inside a run keeps the text on both sides as
ordered chart spans; `lastRenderedPageBreak` is layout metadata only.
Meaningful chart-like content before the first heading stops parsing with a
paragraph/span location for review, because ownership is uncertain. A plain
cover line keeps the existing cover-Genre behavior where that input format is
used. Treat parsed rows reconciled against headings as evidence, not proof that
the source contains every intended song.

**Heading keys.** In an en-dash heading, a parenthesized key such as `D (E)` or
the separate tab field `D<TAB>(E)` means the chart is written in D and sounds in
E with a capo: D is the written (performance) key, E is the alternate key, and
the parser derives capo fret 2 from that interval. The artist stays in its own
field. A capo note in a heading field, such as `(Capo 4)`, `(G) Capo 5` or
`Capo 2`, is dropped from the artist (the artist is the song's identity); the
note itself is not stored. A key pair whose capo relation cannot be derived
produces a located blocking diagnostic.

**Opening metadata.** Before chart content begins, complete bounded `Capo N`,
`key-BPM`, and `orig key` fields fill capo, original key, and BPM independently
of the heading's written and sounding keys. The original-key/BPM token accepts
an ASCII hyphen or an en dash with optional surrounding whitespace (`A-120`,
`A - 120`, `A – 120`). Conflicts stay visible with a located blocking
diagnostic. Arbitrary body text is not treated as metadata, and uncaptured text
is preserved.

**Lines, blanks, and breaks.** Chord columns are zero-based UTF-16 code units,
matching JavaScript string indices, and anchors past the end of a lyric are
kept. Parsing ignores paragraph-spacing attributes. Explicit empty paragraphs
inside a song become spacer lines, and blank padding outside song boundaries is
ignored. Manual line breaks and text-wrapping `w:br`/`w:cr` controls split chart
lines; a terminal break becomes a spacer before the following content, and
consecutive breaks or adjacent empty paragraphs collapse to one spacer. Page
and column breaks are layout controls and create no rows. A spacer before a
section heading stays as the last line of the section above it and stands in
for the normal section gap, so spacing is never doubled; a spacer after a
heading stays explicit too. An import keeps a blank line that the document has
and never adds one it lacks. Ordinary chart text edited in the app follows the
same blank-line rules, and a chord-only line is flushed as a progression
instead of being paired across a blank line.

**Chord rows.** A chord row stays a literal raw line when the structured
progression form would move punctuation, repeat markers, annotations, or
meaningful spacing away from its source position; ordinary progressions that
preserve token order stay structured. The literal line keeps its separators
(hyphens versus en dashes), and parenthesized or bracketed annotations stay
opaque. Python ingestion and the shared JavaScript editor parser use the same
chord spans and eligibility rule. Recognized spans in a mixed literal row
transpose in place; an unsupported chord-like token stays byte-for-byte
unchanged, the row is marked partial, and a located
`ordered_chord_token_unresolved` diagnostic holds the song back. Rows that contain
prose lookalikes are left unchanged and are not treated as unsupported chord
tokens. Literal chord spans followed by a lyric keep their association in the
chart content, while the whole source row stays visible with its punctuation
and spacing.

**Tabs.** The parser reads inserted tabs from inline run content and ignores
paragraph tab-stop definitions. For a supported tabbed chart paragraph it
advances from the current position to the next effective explicit left or
default stop, then maps that physical distance to a character column using the
Courier New cell width, 1229/2048 em scaled to the effective run size in
half-points (`size * 10 * 1229/2048` twips per cell; 8 pt is 96.015625 twips),
with nearest-column rounding and exact halves rounded up. For paired rows it
maps the chord row's physical position into the lyric row's UTF-16 columns using
that row's effective width, accounting for left paragraph indentation, explicit
left stops, and the 720-twip default grid. The chord token's physical start is
kept through row pairing and rounded once into lyric columns. Font and size can
inherit through paragraph and character-style chains. The following are reported
as unresolved: other fonts, mixed sizes within one tabbed paragraph, non-ASCII
runs in a tabbed paragraph, non-left or cleared stops, unsupported indentation,
character spacing or scaling, missing effective stops, and a missing,
wrong-type, or cyclic style reference on a tabbed row or on a lyric row paired
with one. Unrelated tab-free rows are not blocked by unresolved placement
metadata, and tab-free paragraphs keep the existing extraction and pairing.
This is a bounded rule, not a general Word layout engine; review any new layout
family before relying on it.

The report separates low-confidence space-aligned lines from
`word_tab_placement_unresolved`, which records document, song, one-based
section/line, and a reason code without chart text. It means an inserted tab
uses layout outside the bounded rule; the provisional columns are kept for
diagnosis, but the song is held back and goes to NeedsFixes.docx. Resolve the
flagged source lines there, then parse and load again.

**Stored chart text.** New DOCX `chart_source` values are readable ordinary
chart text. Python derives the source from the parsed structure and checks that
ordinary chart syntax can express every line; unsupported structures produce
`plain_text_body_unresolved` and the song is held back. A section label's
same-paragraph raw or progression tail stays on that ordinary line when it came
from a bracketed or bare-colon source and the whole chart round-trips exactly;
otherwise the section keeps separate label and body lines. When inline
serialization fails the exact comparison, the parser tries the separate
label/body spelling and keeps it only if the complete chart, confidence fields
included, reparses exactly; otherwise the blocking diagnostic remains. Pipe
notation is kept as raw text where progression normalization would alter it.
The shared JavaScript parser derives `chart_content` from ordinary source on app
load and save.
