# PLAN: publishing_orchestrator (SPEC version: 0.4)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| --- | --- | --- | --- | --- | --- | --- |
| SP-001 | Prove Bluesky refuses a repeated record ID | R-023 | Two create calls per media type, one live post each | Run the spike script twice with one ID for a text post and for a 60s clip: the second call returns an error and the account shows one post of each | S | none |
| SP-002 | Tune the audio settings on real recordings | R-019 | Three cleaned files the creator has listened to | Run the spike on one guitar take, one bass take and one spoken recording: only the ends are trimmed, loudness measures -14 LUFS within 1 LU, true peak is at or below -1.0 dBTP, and the creator accepts the low end | S | none |
| S-001 | Walking skeleton: one article from scan to ledger | R-001, R-008, R-009, R-010, R-018 | A Markdown article reaches the outbox after approval, and its logged URL shows in the ledger | With one article in fixtures and a hand-written DRAFT plan for dev_to: package is refused; after ratify with the typed plan ID, package gives PENDING_REVIEW; publish writes nothing; after approve with the typed bundle ID, publish writes the article to outbox/{plan_id}/; log-url makes status show PUBLISHED | M | none |
| S-002 | Enforce platform rules, repeats and clip overlap | R-005, R-025, R-026 | A bad plan fails before packaging, naming the item and field | `pytest tests/planning`: tests pass for unknown platform, disabled platform, unsupported format, malformed platforms.yaml, a repeat after revision, a Short from a published long video, a supporting-source repo, the same article to a second subreddit allowed and to the same one refused, a Reddit item with no subreddit, a clip at 105-150s refused and one at 110-155s allowed | M | S-001 |
| S-003 | Package tech items with verified quotes and provenance | R-003, R-006, R-016, R-017 | A project item produces platform copy with an exact snippet and a provenance record | Package the fixture project plan for dev_to and bluesky: both bundles are PENDING_REVIEW, the dev_to snippet equals the cited lines at the pinned commit, and the Bluesky text is at most 300 characters. `pytest tests/tech`: a stub reply with an absent number or path gives FAILED naming it | M | S-002 |
| S-004 | Produce the music master and drafted text | R-019, R-027 | A raw recording becomes a cleaned master with a title, description and caption | Package the fixture take for youtube video: the master measures -14 LUFS within 1 LU and at or below -1.0 dBTP, and a 2s pause mid-take is kept. `pytest tests/music`: no audio track gives FAILED; a gear, opinion, commentary or war story item without angle notes fails validation | M | SP-002, S-003 |
| S-005 | Complete catalog behavior | R-001, R-011, R-012, R-013 | Repeat scans do no work, moves are recognized, and missing files are archived | `pytest tests/catalog`: a second scan reports 0 hashed; a rename keeps the asset ID; the same file in two folders is one asset with two paths; a removed file shows ARCHIVED; an unmounted folder archives nothing; an edited file keeps its earlier hash; a source code file is not indexed | M | S-004 |
| S-006 | Curate shareable assets | R-002, R-014, R-015 | New assets gain a category, audiences, platforms, priority and summary | `pytest tests/curation` with a stub provider: a second run makes 0 requests; one invalid reply in three gives one CURATION_FAILED and two curated; a non-shareable asset makes 0 requests and is listed as skipped; a video request holds no media. One live run curates one fixture asset | M | S-005 |
| S-007 | Export the snapshot and draft plans with the skill | R-004, R-030 | The skill turns one snapshot file into a valid DRAFT plan in the IDE and in chat | Export, then run the skill once in the IDE and once in a chat session with the file attached: `pub validate` passes both plans, both are DRAFT, and neither repeats a ledger entry or an open plan item. The snapshot holds 0 assets from the non-shareable fixture folder | M | S-006 |
| S-008 | Produce the vertical clip and thumbnail | R-020, R-021 | A take yields a 9:16 clip and a titled thumbnail | Package a clip at 75s for 45s: the file is 1080x1920 and 45s within 0.1s. `pytest tests/clip`: 40s and 90s lengths, a range past the end, and audio-only sources fail validation; a file name without -by- gives FAILED naming the file | M | S-004 |
| S-009 | Finish the manual outbox | R-009, R-010 | All 11 manual platforms produce ready-to-paste files and one checklist | Publish a fixture plan with one item for each manual platform: outbox/{plan_id}/ holds 11 item folders, and MANUAL_CHECKLIST.md lists each with platform, scheduled time, paths and its log-url command. Running a listed command records it; an unknown ID or malformed URL records nothing | S | S-003, S-004, S-008 |
| S-010 | Isolate failures and regenerate bundles | R-007, R-022 | One bad item does not stop the rest, and a rejected bundle can be redone | `pytest tests/packaging_flow`: in a 6-item plan with item 3 failing, five are PENDING_REVIEW and one is FAILED with a reason; a rerun packages only item 3; regenerate with a note keeps the old bundle as SUPERSEDED; regenerate on a PUBLISHED bundle is refused | S | S-003, S-004 |
| S-011 | Scan daily | R-028 | A scan runs every day without the creator starting it | Set the task two minutes ahead: status shows a scan dated today. Miss a run by signing out, then sign in: the missed scan runs once Docker is up | S | S-005 |
| S-012 | Publish to Bluesky from the publisher container | R-023, R-024 | An approved, due bundle becomes one live post with its URL in the ledger | Run publish for one due text item and one due clip: both are live and in the ledger. Repeat: no new post. Delete the receipt and repeat: no new post, and the URL is recovered. A future item is listed as waiting. Reading the credential path from the worker is denied | M | SP-001, S-008 |
| S-013 | Release due items hourly | R-029 | A due Bluesky item posts with nobody at the keyboard | Approve an item due in 10 minutes and leave the PC signed in: the post is live within one hour of its due time. Sign out past a due time, then sign in: the post is live within one hour | S | S-011, S-012 |

Size total: 12 sessions against an appetite of 1-2 weekends. The creator confirmed about three sessions a day on 2026-12-30. SP-001 to S-005 fill weekend 1 (6 sessions); S-006 to S-013 fill weekend 2 (6 sessions). S-012 and S-013 slip first.

Notes:
- Assumption: `pub` is a small Windows wrapper that runs the command in the worker container.
- Assumption: fixtures/ holds small sample articles, a sample repo and short generated recordings, so tests need no private files.
- Assumption: config/folders.yaml is a second configuration file. It holds only folder names, module and the shareable flag.
- Assumption: X is a free account, so video is capped at 140 seconds.
- Recordings can carry an optional content category in the plan, so the angle-notes rule works before curation (S-006) exists.

## SP-001 Prove Bluesky refuses a repeated record ID

Builds: A throwaway script that logs in, uploads a clip, creates a post under a fixed record ID, then repeats the create call.
Touches: None; throwaway code outside the program
Interfaces: D-005: the ID is a valid Bluesky timestamp-style record ID derived from the plan item ID. Record the exact ID derivation and the error returned; S-012 uses both.
Not in this slice: Reusable client code (S-012); storing the credential (S-012). The creator types the app password at the prompt.

## SP-002 Tune the audio settings on real recordings

Builds: A throwaway ffmpeg script that applies, in order: end trim at -50 dBFS over 0.5s, a 40 Hz high-pass filter, then two-pass loudness normalization.
Touches: None; throwaway code outside the program
Interfaces: R-019: the script prints the three settings used. If the creator changes one, log it and carry the SPEC assumption through a change request.
Not in this slice: Clips and thumbnails (S-008); noise reduction (not in scope).

## S-001 Walking skeleton: one article from scan to ledger

Builds: The worker container, the database, and the thinnest version of scan, ratify, package, approve, publish and log-url. Packaging copies the article body with no AI. The ratify action stores a hash of the plan's items, and any mismatch refuses packaging.
Touches: Catalog, planning, tech packaging, release, worker container
Interfaces: DC-05 commands, run as `pub <action>` through the worker container: scan, validate, ratify, package, view, approve, reject, publish, log-url, status. DC-03 plan file. DC-04 bundle. D-003 database on a Docker volume. D-006 typed confirmation, refused when there is no interactive terminal. R-001 sources mounted read-only at /sources/{folder_name}. config/folders.yaml lists folder name, module and shareable (default false).
Not in this slice: AI drafting (S-003), platform rules (S-002), other file types and change detection (S-005), the checklist (S-009).

## S-002 Enforce platform rules, repeats and clip overlap

Builds: config/platforms.yaml filled from Appendix A, a loader that rejects missing or malformed fields and literal credential values, and plan validation against it and the ledger. Ratify runs validation first.
Touches: Planning
Interfaces: DC-02 platforms.yaml. DC-03: clip_start_sec, clip_length_sec and subreddit. R-026 ratio: overlap seconds divided by the shorter clip's length, refused above 0.25. Validation prints one line per error: plan_item_id, field, reason; exit code 1.
Not in this slice: Publishing APIs other than Bluesky (later); a repeat override (non_goals).

## S-003 Package tech items with verified quotes and provenance

Builds: Article formats: the program copies the source Markdown body unchanged and adds a drafted title and lead-in, plus a snippet block if the body has none from the cited files. Post formats: the model drafts the text. The model returns file and line ranges, and the program copies those lines from the pinned commit.
Touches: Tech packaging
Interfaces: D-004 one function: takes prompt text and a response shape, returns validated data or a failure reason. D-007 snippet reference: repo, commit, file, first line, last line. R-016 check: every number and file path in drafted text must appear in the cited sources. DC-04 provenance fields. R-015: refuse any source outside a shareable folder and cap request text at 12,000 characters.
Not in this slice: Diagrams (later); music text (S-004); retries (later). A PDF source supports post formats only, because it has no Markdown body to copy.

## S-004 Produce the music master and drafted text

Builds: Trim, filter and loudness with the SP-002 settings, then drafted text from the title, artist, catalog metadata and angle notes only. Add recordings to the scan with the file name rule, because this slice needs title and artist.
Touches: Music packaging, catalog
Interfaces: R-019 transform order: trim, high-pass, loudness. Output: MP4 with H.264 and AAC for video; M4A with AAC for audio-only. DC-06 file name rule. D-004 function from S-003. DC-03 content_category on music items, one of the DC-07 music categories.
Not in this slice: Clip and thumbnail (S-008); transcription (later).

## S-005 Complete catalog behavior

Builds: PDF indexing, change detection by size and modified time, content-hash identity, path history, archiving, and a report of unreadable files.
Touches: Catalog
Interfaces: DC-01 asset record: asset_id, module, status, paths, current hash, earlier hashes, metadata. Scan prints counts for new, changed, moved, archived, unreadable and hashed.
Not in this slice: Curation (S-006); scheduling (S-011); code structure metadata (later).

## S-006 Curate shareable assets

Builds: One request per uncurated asset, validated against the DC-07 vocabulary, stored with model name and prompt version.
Touches: Curation
Interfaces: DC-01 curation record: category, subtopics, audiences, recommended_platforms, evergreen (true or false), priority (1 highest to 5), summary, model, prompt_version. Work key: content hash plus prompt version. D-004 function from S-003.
Not in this slice: Fallback providers and automatic retries (later); starting curation from the daily scan (DESIGN assumption).

## S-007 Export the snapshot and draft plans with the skill

Builds: The export command and a SKILL.md that reads the snapshot, asks for horizon and focus, and writes a plan file.
Touches: Planning, planning skill
Interfaces: R-030 snapshot: one JSON file with exported_at, assets with curation, open plan items, publications, and the platforms and formats allowed. DC-03 plan file. The skill never runs ratify or approve.
Not in this slice: Trend research and metrics (later).

## S-008 Produce the vertical clip and thumbnail

Builds: A clip cut from the raw take with the S-004 audio treatment, and a thumbnail from the clip midpoint or the plan's frame time, with the title overlaid.
Touches: Music packaging, planning
Interfaces: DC-03 clip_start_sec, clip_length_sec, and optional thumbnail_time_sec, all in raw-take seconds. For a long-form item with no clip, the midpoint of the take is used. Landscape sources are center-cropped. Thumbnail: 1280x720 for youtube video, 1080x1920 for clips, JPEG.
Not in this slice: Automatic highlight choice (later).

## S-009 Finish the manual outbox

Builds: Per-platform outbox files and the checklist. Manual items are written by `pub publish` whatever their scheduled time, and the checklist shows that time.
Touches: Release
Interfaces: R-009 layout: outbox/{plan_id}/{plan_item_id}/ with one text file per deliverable in Appendix A plus media. DC-05 log-url takes plan_item_id and URL.
Not in this slice: Posting to these platforms (later).

## S-010 Isolate failures and regenerate bundles

Builds: Per-item error handling in packaging, rerun that skips finished items, and the regenerate action.
Touches: Tech packaging, music packaging, planning
Interfaces: DC-04 statuses FAILED and SUPERSEDED, and the regeneration note. DC-05 `pub regenerate {bundle_id} --note`. The note is added to the drafting request.
Not in this slice: Automatic retries (later).

## S-011 Scan daily

Builds: A Windows Task Scheduler entry that waits for Docker, then runs the scan, with missed runs started when possible.
Touches: Catalog
Interfaces: R-028: a setup script registers the task at 06:00 local time, to run only when the creator is signed in. DC-05 status shows the last scan time.
Not in this slice: Hourly release (S-013); starting curation (DESIGN assumption).

## S-012 Publish to Bluesky from the publisher container

Builds: The publisher container, the one-time credential entry, the ready and receipts folders, and receipt recording by the worker.
Touches: Release, publisher container
Interfaces: D-002 ready/{bundle_id}/post.json: record_id, text, created_at, optional media file and alt text. receipts/{bundle_id}.json: result (posted, already_exists, refused), url, posted_at, reason. D-005 record ID from SP-001; on already_exists, the publisher reads the record back to get its URL. The creator types the app password; it is stored only on the publisher's volume.
Not in this slice: Other API publishers (later); hourly runs (S-013).

## S-013 Release due items hourly

Builds: A second Task Scheduler entry that runs worker publish, the publisher container, then worker receipt recording, in that order.
Touches: Release
Interfaces: R-029: runs every 30 minutes while the creator is signed in, using the S-011 setup script. A run that finds another still running exits.
Not in this slice: Running while signed out (DESIGN D-002, Revisit when).

## Appendix A: platform values for config/platforms.yaml

Collected 2026-12-30, mostly from third-party references. Where sources disagreed, the lower value is used. Values marked (check) were not confirmed: compare them with the platform's own editor before enabling it.

| Platform | Mode | Formats | Text limits (characters) | Media limits | Code allowed | Deliverables |
| --- | --- | --- | --- | --- | --- | --- |
| bluesky | api | post, clip | text 300 | video 10 min, 300 MB | no | text, clip |
| x | manual_handoff | post, clip | text 280 | video 140s, 512 MB | no | text, clip |
| linkedin | manual_handoff | post, clip | text 3,000 | video 10 min, 500 MB | no | text, clip |
| youtube | manual_handoff | video, short | title 100, description 5,000 | video 15 min unless the account is verified; short 3 min | no | title, description, master or clip, thumbnail |
| instagram | manual_handoff | reel | caption 2,200; 5 hashtags | video 3 min, 300 MB | no | caption, clip, thumbnail |
| tiktok | manual_handoff | clip | caption 2,200 | video 3 min, 4 GB | no | caption, clip |
| facebook | manual_handoff | post, reel | text 63,206 | reel 90s | no | text, clip |
| dev_to | manual_handoff | article | title 128 (check); 4 tags | none | yes | title, tags, body |
| reddit | manual_handoff | post, video | title 300, body 30,000 | video 15 min, 1 GB | yes, in post | title, body, master |
| substack | manual_handoff | article | no limit found; warn above 102 KB, which can block email delivery | none | yes | title, subtitle, body |
| medium | manual_handoff | article | title plus subtitle 100 for previews; 5 topics (check) | none | yes | title, subtitle, topics, body |
| hacker_news | manual_handoff | link | title 80; first comment has no stated limit | none | no | title, url, first_comment |

## Gate report (2026-12-30)

1. pass: All 30 active requirements appear in at least one slice.
2. pass: Every slice traces to at least one requirement.
3. pass: All seven decisions are ACTUAL and traced.
4. pass: No open question blocks design. SP-001 covers the Bluesky repeat and SP-002 the audio settings.
5. pass: All 20 constraints are in AGENTS.md, verbatim.
6. pass: 6 are S and 9 are M.
7. na: Greenfield.
8. pass: Header plus seven DECISION entries and one PLAN_CHANGE. No spike has run yet.
9. pass: All 15 slices have a detail block with traced interfaces.

Summary: One program with a worker and a publisher container, SQLite and Claude Haiku 5.5. Two spikes and 13 slices take 12 sessions, which fits two weekends only at three sessions a day. Weekend 1 ends with tech and music items reaching the manual outbox. Bluesky (S-012, S-013) slips first. Deferred in SPEC later: Temporal, local inference, remote control, metrics, similarity search and other platform automation. Two platform limits in Appendix A still need checking against the live editors.
