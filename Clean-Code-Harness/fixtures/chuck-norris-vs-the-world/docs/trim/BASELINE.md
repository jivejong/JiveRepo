# Trim baseline: chuck-norris-vs-the-world

Date: 2026-12-05
Measured at: a08e485 working tree, including the untracked src/ChuckNorrisVsTheWorld/Data/ folder (3 files). HEAD without that folder does not build (TRIM-REPORT D-1).
Tier: T1
SDK: dotnet 11.0.100, target net10.0

| Measure | Baseline | How measured |
|---|---|---|
| Tests passed | 57 | `dotnet test ChuckNorrisVsTheWorld.sln --nologo` |
| Tests failed | 0 | same run |
| Tests skipped | 0 | same run |
| Runtime, test execution | 400 ms | test runner "Duration" |
| Runtime, command wall time | 6.6 s | wall clock around the command, restore already done |
| Coverage | not measured | no coverage tool referenced; none installed |
| Source lines | 1854 | `wc -l` over .cs and .razor under src/, excluding bin/ and obj/ |
| CSS lines | 271 | `wc -l` app.css, counted separately |
| Test lines | 897 | `wc -l` over .cs under tests/, excluding bin/ and obj/ |
| Test-to-implementation ratio | 48.4% | 897 / 1854 |
| Source files (.cs, .razor) | 29 | same file set as source lines |
| Test files (.cs) | 11 | same file set as test lines |
| Project files | 59 | 56 from `git ls-files` plus 3 in Data/, excluding docs/trim/ |
| Dependencies | 5 | PackageReference entries: 2 production (CsvHelper, Microsoft.Data.Sqlite), 3 test |
| Deepest call chain | 8 | OpponentSubmission.HandleSubmitAsync > SubmitAsync > CreateAndStoreOnMissAsync > BuildCandidateRecordAsync > GenerateDefeatAsync > GenerateStructuredJsonAsync > PostJsonAsync > ResolveApiKey |
| Deepest inheritance chain | none of the project's own | only framework base types |

Build warning at baseline: NU1903, SQLitePCLRaw.lib.e_sqlite3 2.1.11 has a known high severity vulnerability (GHSA-2m69-gcr7-jv3q), pulled in through Microsoft.Data.Sqlite.

SHA-1 of the untracked files at baseline:

- d5181f521e8e2d070abd91d2e3147b5495ef6283 Data/ContentStore.cs
- 7c07b6dacd8a6b30925870326e0ca2467f6cccc5 Data/DefeatStore.cs
- c3db2794a69cd75b3a1685ce4da2d2145cf08a4f Data/IDefeatStore.cs
