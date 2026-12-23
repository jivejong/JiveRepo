# Build plan: export to Word

Approved by the owner 2026-12-20. The behaviour is SPEC 1.21, R-135 to R-137.
This plan covers the order of work and the choices SPEC leaves open.

## New dependency, approved

The `docx` npm package (MIT) in `app/server`, to write the file. It is installed
in slice 1.

## The file

| Part | Word style | Content |
| --- | --- | --- |
| Setlist name | Heading 1 | setlist exports only |
| Song heading | Heading 2 | `Title – Key (Alt)<tab>Artist<tab>OriginalKey` (setlists: the played key, no Alt) |
| Details | CCM Details | the lines below, then one empty line |
| Chart | CCM Chart (Courier New) | one paragraph for each chart line, the chords in bold (L-139) |

```
Capo 2 | Saved key A | 128 BPM | 1977
Genres: Rock, Blues | Vibes: Chill
BeatBuddy: <structure>
Note: <setlist entry note>
```

Empty values are left out. In a setlist export the capo is the one played, the
saved key is left out, and the note line appears if the entry has one.

Outside setlists the chart lines are the editor's text. In a setlist they are
built from the structure the chart screen draws and moved with the app's own
`app/transpose.js`, so the page matches the screen. The server does not load
that file today; slice 2 adds it to the app image.

## Slices

Each slice ends with its tests green, a log entry and one commit.

| # | Builds | Done when | Needs your yes |
| --- | --- | --- | --- |
| 0 | Done: counts of the library (log L-127) | The counts are in the log | Given |
| 1 | Done (log L-129, L-130). The writer: `app/server/exportDocx.js`, songs in, file out, written key | Unit tests pass; **you open a sample of made-up songs in Word and approve the look** | Given for the `docx` install |
| 2 | Done (log L-131). Setlist pages: chart lines from the structure, in the played key | Unit tests compare transposed lines with what the chart screen shows | Nothing |
| 3 | Done (log L-132). The route: `POST /api/export/docx` with the selection and filter | API tests on `ccm_test`; `GET /api/export` unchanged | Nothing |
| 4 | Done (log L-133). The Export screen under Settings | Browser tests, including offline, unsynced edits and a setlist page compared with the chart screen | Nothing |
| 5 | Done (log L-146). Acceptance: an export of the whole library. README loses "not built yet" | Every song is in the file with its chart; you have looked through it in Word | The app rebuild; reading the live library |

## Watch for

- **Chords that grow.** A transposed chord can be wider (C to Db). Slice 2 keeps
  chords apart the way the chart screen does (R-028).
- **Wide lines.** Decided (R-136): 10 point, and a song with a line over 90
  characters shrinks as a whole until it fits. The side margins are a hair under
  half an inch, because 90 characters of Courier New are very slightly wider than
  7.5 inches. The widest line, 171 characters, comes out at about 5 point.
- **Pages.** Decided by the owner on 2026-12-21 (R-136): each song starts a new
  page, so a page holds one song at most. The break goes before every song but
  the first (and before every setlist title but the first), so the file does
  not end with a blank page.
- **Orphans.** Decided by the owner on 2026-12-21 (R-136), widened on 2026-12-22
  from 3 lines to 7: a song that runs 1 to 7 lines onto a second page has its
  chart set one point smaller to fit on one page, if one point is enough. Songs
  longer than that are left alone. The page break is calculated, because the
  server cannot ask Word: a chart line is 1.1328 times its size (Courier New),
  a heading line and a details line 1.2207 times theirs (Calibri); Word leaves
  out a heading's space before at the top of a page, except on the file's first
  page, and uses the larger of a setlist title's space after and the heading's
  space before. Checked in Word (L-141): all 42 combinations of chart size 3 to
  9.5 point and 0, 2 or 4 detail lines, the first song of a file, and the first
  song under a setlist title.
- **Time limit.** The app gives up on a request after 15 seconds. Slice 5 times
  an export of the whole library. If it comes close, I will ask before changing
  the number.

## Out of scope

Loading the file back into the app, PDF or text export, offline export, and
printing layout other than the page break before each song.
