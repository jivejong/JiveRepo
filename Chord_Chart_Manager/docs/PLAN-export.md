# Build plan: export to Word

Draft of 2026-12-20, not yet approved. The behaviour is SPEC 1.20, R-135 to R-137.
This plan covers the order of work and the choices SPEC leaves open.

## Choice to approve first

**A new server dependency**, the `docx` npm package (MIT), to write the file.
Installing it downloads from the npm registry. Writing the Word XML and the zip
by hand is the other way, and is more code to get wrong.

## The file

| Part | Word style | Content |
| --- | --- | --- |
| Setlist name | Heading 1 | setlist exports only |
| Song heading | Heading 2 | `Title – Key (Alt)<tab>Artist<tab>OriginalKey` |
| Details | CCM Details | the lines below, then one empty line |
| Chart | CCM Chart (Courier New) | one paragraph for each line of the editor's text |

```
Capo 2 | Saved key A | 128 BPM | 1977
Genres: Rock, Blues | Vibes: Chill
BeatBuddy: <structure>
In this setlist: key G | capo 1 | note: <note>
```

Empty values are left out. The last line appears in setlist exports only.

## Slices

Each slice ends with its tests green, a log entry and one commit.

| # | Builds | Done when | Needs your yes |
| --- | --- | --- | --- |
| 0 | Nothing. Counts the songs with no stored text, and those holding a character a Word file cannot hold | The counts are in the log | Reading `/api/export` from the running app |
| 1 | The writer: `app/server/exportDocx.js`, songs in, file out | Unit tests pass; **you open a sample of made-up songs in Word and approve the look** | The `docx` install |
| 2 | The route: `POST /api/export/docx` with the selection and filter | API tests on `ccm_test`; `GET /api/export` unchanged | Nothing |
| 3 | The Export screen under Settings | Browser tests, including offline and unsynced edits | Nothing |
| 4 | Acceptance: an export of the whole library. README loses "not built yet" | Every song is in the file with its chart text; you have looked through it in Word | The app rebuild; reading the live library |

Slice 0 comes first because a song with no stored text shows as empty in the
editor, and so would export with no chart. If there are any, we decide what the
file should show for them.

## Watch for

- **Time limit.** The app gives up on a request after 15 seconds. Slice 4 times
  an export of the whole library. If it comes close, I will ask before changing
  the number.

## Out of scope

Loading the file back into the app, PDF or text export, offline export, and
printing layout such as page breaks.
