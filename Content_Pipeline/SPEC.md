<requirements_spec source="user_chat" version="0.4" project="publishing_orchestrator">
<goal>
<idea>A local-first, modular publishing orchestrator that indexes human-authored tech and music sources, plans releases with the creator, packages them per platform, and releases only what the creator approves.</idea>
<problem>Cross-posting by hand to 12 platforms leads to drift, repeated content and inconsistent formatting. Sending raw recordings, private repos or platform credentials to third-party tools breaks local privacy.</problem>
<success>One ratified plan containing a tech item and a music item runs from scan to release: both bundles pass approval, a Bluesky item posts by API, the other items land in the outbox, and every published item is in the ledger. Planning the same items again is refused.</success>
<actors>
<actor>Creator: ratifies plans, approves bundles, posts manual items and logs their URLs, from the command line</actor>
<actor>Planning skill: runs in the IDE or a chat session, reads a planning snapshot, and writes draft plans</actor>
<actor>System: scans, curates, packages and publishes</actor>
<actor>External AI service: returns curation records and draft text</actor>
</actors>
</goal>
<tier visibility="private">T1; tier rules apply by reference. <deviation>A platform configuration file is required (R-005).</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">
<title>Index source files</title>
<statement>The system MUST index every new or changed file in the watched tech and music folders.</statement>
<verification>
<criterion>Given a new Markdown article, when a scan runs, then the catalog shows its path, content hash, headings and word count.</criterion>
<criterion>Given a new PDF, when a scan runs, then the catalog shows its path, content hash, page count and word count.</criterion>
<criterion>Given a source code file in a watched folder, when a scan runs, then it is not indexed as an asset.</criterion>
<criterion>Given a new recording, when a scan runs, then the catalog shows its path, content hash, duration, resolution and audio format.</criterion>
<criterion>Given a recording named Walk-Like-An-Egyptian-by-The-Bangles, when a scan runs, then the catalog shows title Walk Like An Egyptian and artist The Bangles.</criterion>
<criterion>Given a recording named Stand-by-Me-by-Ben-E-King, when a scan runs, then the catalog shows title Stand by Me and artist Ben E King.</criterion>
<criterion>Given a changed file at a known path, when a scan runs, then the same asset shows the new content hash and keeps its earlier hashes.</criterion>
<criterion>Given a file that cannot be read, when a scan runs, then the scan reports its path and reason and indexes the remaining files.</criterion>
<criterion>Given any scan, when it finishes, then no file in a watched folder has been changed, moved or deleted.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Curate assets</title>
<statement>The system MUST attach a curation record to every new or changed asset in a shareable folder.</statement>
<verification>
<criterion>Given a new shareable asset, when curation runs, then its record shows category, audiences, recommended platforms, evergreen flag, priority, summary, model name and prompt version.</criterion>
<criterion>Given an asset already curated at its current hash and prompt version, when curation runs, then no external request is made for it.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Attach provenance</title>
<statement>The system MUST attach a provenance record to every bundle.</statement>
<verification>
<criterion>Given any bundle, when its provenance is viewed, then it lists each source path and content hash, the Git commit where one exists, every transform applied, and which text AI drafted.</criterion>
<criterion>Given a music bundle with metadata the AI derived, when its provenance is viewed, then each derived value is marked AI-derived.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Draft a plan</title>
<statement>The planning skill MUST produce a draft plan from a planning snapshot.</statement>
<verification>
<criterion>Given the same snapshot, when the skill runs in the IDE and again in a chat session, then each run produces a plan file that passes plan validation.</criterion>
<criterion>Given curated tech and music assets, when the skill runs for a weekly, biweekly, monthly or quarterly horizon, then it saves a plan with status DRAFT that passes plan validation.</criterion>
<criterion>Given an asset already published in full on a platform and format, when the skill drafts a plan, then the plan does not repeat that combination.</criterion>
<criterion>Given an asset already in another ratified plan for a platform and format, when the skill drafts a plan, then the plan does not repeat that combination.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Enforce platform rules</title>
<statement>The system MUST reject a plan item that the platform configuration does not allow.</statement>
<verification>
<criterion>Given an item with an unknown platform, a disabled platform or an unsupported format, when the plan is validated, then validation fails and names the item and field before any packaging starts.</criterion>
<criterion>Given a platform configuration with a missing or malformed field, when any command loads it, then the command fails and names the field.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Package tech items</title>
<statement>The system MUST package a ratified tech item into the deliverables its platform and format require.</statement>
<verification>
<criterion>Given a ratified item that names an article and a pinned Git commit, when packaging runs, then the bundle holds every deliverable listed in the plan and all text is within the platform's length limits.</criterion>
<criterion>Given an item about a project and a format that allows code, when packaging runs, then the bundle holds at least one snippet copied verbatim from the code files the plan cites.</criterion>
<criterion>Given an item about a project that cites no code file, when the plan is validated, then validation fails and names the item.</criterion>
<criterion>Given an item whose source is missing or unreadable, when packaging runs, then the item fails with the source path and reason.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Isolate failures</title>
<statement>The system MUST keep completed items when another item in the same plan fails.</statement>
<verification>
<criterion>Given a ratified 6-item plan where item 3 fails, when packaging finishes, then items 1, 2, 4, 5 and 6 are in PENDING_REVIEW and item 3 is in FAILED with its reason.</criterion>
<criterion>Given that plan, when packaging is run again, then only item 3 is packaged again.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Hold for approval</title>
<statement>The system MUST NOT release a bundle that the creator has not approved.</statement>
<verification>
<criterion>Given a bundle in PENDING_REVIEW or REJECTED, when publishing runs, then nothing is posted or written to the outbox for it.</criterion>
<criterion>Given a bundle in PENDING_REVIEW, when the creator approves or rejects it, then its status, the decision time and the approver are recorded.</criterion>
<criterion>Given an unknown bundle ID, when the creator approves or rejects it, then the command fails with the reason.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Write the manual outbox</title>
<statement>The system MUST write an approved manual_handoff bundle to the plan's outbox as copy-paste-ready files.</statement>
<verification>
<criterion>Given an approved plan with Substack, Medium and Hacker News items, when publishing runs, then outbox/{plan_id}/ holds the final text and media for each item.</criterion>
<criterion>Given that plan, when MANUAL_CHECKLIST.md is opened, then it lists each item with its platform, scheduled time, file paths and the exact command that logs its live URL.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Record publications</title>
<statement>The system MUST record every published item in a ledger.</statement>
<verification>
<criterion>Given an approved Bluesky item, when it publishes, then the ledger shows its primary asset, other source assets, platform, format, content hash, live URL and publish time.</criterion>
<criterion>Given a manually posted item, when the creator logs its live URL, then the ledger shows the same fields.</criterion>
<criterion>Given an unknown item ID or a malformed URL, when the creator logs it, then the command fails with the reason and records nothing.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="user" status="active">
<title>Skip unchanged files</title>
<statement>The system MUST NOT reprocess a file whose size and modified time are unchanged since the last scan.</statement>
<verification>
<criterion>Given two scans with no file changes between them, when the second finishes, then it reports zero files hashed and zero assets queued for curation.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Recognize moved and duplicate files</title>
<statement>The system MUST treat files with identical content as one asset.</statement>
<verification>
<criterion>Given a file moved or renamed without edits, when a scan runs, then the existing asset shows the new path and is not curated again.</criterion>
<criterion>Given the same file in two watched folders, when a scan runs, then one asset lists both paths.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="must" source="user" status="active">
<title>Archive missing files</title>
<statement>The system MUST archive an asset when no file for it remains on disk.</statement>
<verification>
<criterion>Given an asset whose only file was removed, when a scan runs, then the asset shows ARCHIVED and its ledger and provenance history is still viewable.</criterion>
<criterion>Given a watched folder that is missing or not mounted, when a scan runs, then the scan reports the folder and archives nothing from it.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="must" source="user" status="active">
<title>Mark curation failures</title>
<statement>The system MUST mark an asset CURATION_FAILED when its curation response is missing or invalid.</statement>
<verification>
<criterion>Given one asset with an invalid response in a batch of three, when curation runs, then that asset shows CURATION_FAILED with the reason and the other two are curated.</criterion>
<criterion>Given a CURATION_FAILED asset, when curation is run again, then the asset is attempted again.</criterion>
</verification>
</requirement>
<requirement id="R-015" priority="must" source="user" status="active">
<title>Limit what leaves the machine</title>
<statement>The system MUST send external AI services only text from folders marked shareable.</statement>
<verification>
<criterion>Given a raw video in a shareable folder, when curation runs, then the outbound request holds only text and metadata, with no media content and no publishing credential.</criterion>
<criterion>Given a file in a folder not marked shareable, when curation or packaging runs, then no request is made for it and the run lists it as skipped.</criterion>
<criterion>Given a source longer than the configured limit, when a request is built, then the text sent does not exceed that limit.</criterion>
</verification>
</requirement>
<requirement id="R-016" priority="must" source="user" status="active">
<title>Reject unverified quotes</title>
<statement>The system MUST fail a tech item whose draft contains a code snippet, file path or number that is absent from its pinned sources.</statement>
<verification>
<criterion>Given a draft whose snippet differs by one character from the pinned commit, when packaging runs, then the item is in FAILED and the report shows the snippet.</criterion>
<criterion>Given a draft whose snippets, paths and numbers all appear in its sources, when packaging runs, then the item reaches PENDING_REVIEW.</criterion>
</verification>
</requirement>
<requirement id="R-017" priority="must" source="user" status="active">
<title>No generated media or code</title>
<statement>The system MUST NOT add generated music, performance, video, imagery or code to a bundle.</statement>
<verification>
<criterion>Given any music bundle, when its provenance is viewed, then every audio, video and image file names a source recording, and its transforms are limited to trim, filter, loudness, crop, scale, frame capture, text overlay and encode.</criterion>
<criterion>Given any tech bundle, when its provenance is viewed, then every code block names a source file and commit.</criterion>
</verification>
</requirement>
<requirement id="R-018" priority="must" source="user" status="active">
<title>Creator-only ratification</title>
<statement>The system MUST NOT package a plan that the creator has not ratified.</statement>
<verification>
<criterion>Given a DRAFT plan, when packaging is requested, then the command refuses and says the plan is not ratified.</criterion>
<criterion>Given a plan file whose status was edited to RATIFIED without the creator's ratify action, when packaging is requested, then the command refuses.</criterion>
<criterion>Given a ratified plan whose items were edited afterwards, when packaging is requested, then the command refuses until the creator ratifies it again.</criterion>
</verification>
</requirement>
<requirement id="R-019" priority="must" source="user" status="active">
<title>Produce the long-form master</title>
<statement>The system MUST produce a cleaned long-form master from a raw recording.</statement>
<verification>
<criterion>Given a raw take with silence at both ends, when packaging runs, then the master's start and end silence is trimmed and pauses inside the performance are kept.</criterion>
<criterion>Given a raw take, when the master is measured, then integrated loudness is -14 LUFS within 1 LU and true peak is at or below -1.0 dBTP.</criterion>
<criterion>Given a recording with no audio track, when packaging runs, then the item fails with the reason.</criterion>
</verification>
</requirement>
<requirement id="R-020" priority="must" source="user" status="active">
<title>Produce the vertical clip</title>
<statement>The system MUST produce a 9:16 clip from a video recording, using the start time and length set in the plan.</statement>
<verification>
<criterion>Given a start of 75s and a length of 45s, when packaging runs, then the clip is 9:16, 45s long within 0.1s, and starts at 75s of the raw take.</criterion>
<criterion>Given a length outside 45-85s, or a range past the end of the take, when the plan is validated, then validation fails and names the item.</criterion>
<criterion>Given an audio-only recording, when a plan asks for a vertical clip from it, then validation fails and names the item.</criterion>
</verification>
</requirement>
<requirement id="R-021" priority="must" source="user" status="active">
<title>Produce the thumbnail</title>
<statement>The system MUST produce a thumbnail from a real frame of a video recording with the title overlaid.</statement>
<verification>
<criterion>Given a take with a title, when packaging runs, then the thumbnail is a frame from that take with that title on it, and provenance shows the frame time.</criterion>
<criterion>Given a take whose file name does not follow the title-by-artist convention, when packaging runs, then the item fails and names the file.</criterion>
<criterion>Given an audio-only recording, when a plan asks for a thumbnail from it, then validation fails and names the item.</criterion>
</verification>
</requirement>
<requirement id="R-022" priority="must" source="user" status="active">
<title>Regenerate a bundle</title>
<statement>The system MUST replace a rejected or pending bundle when the creator requests regeneration.</statement>
<verification>
<criterion>Given a rejected bundle, when the creator regenerates it with a note, then a new bundle is in PENDING_REVIEW and the old one and the note are still viewable.</criterion>
<criterion>Given a published bundle, when the creator regenerates it, then the command refuses.</criterion>
</verification>
</requirement>
<requirement id="R-023" priority="must" source="user" status="active">
<title>Publish to Bluesky</title>
<statement>The system MUST post an approved Bluesky bundle once its scheduled time has passed.</statement>
<verification>
<criterion>Given an approved bundle whose scheduled time has passed, when publishing runs, then the post is live and its URL is in the ledger.</criterion>
<criterion>Given an approved bundle scheduled for later, when publishing runs, then it is not posted and is listed as waiting.</criterion>
<criterion>Given a bundle already posted, when publishing runs again, then no second post appears.</criterion>
<criterion>Given Bluesky refuses the post, when publishing runs, then the item shows the reason, stays unpublished and can be run again.</criterion>
</verification>
</requirement>
<requirement id="R-024" priority="must" source="user" status="active">
<title>Isolate publishing credentials</title>
<statement>The system MUST make publishing credentials available only to the publishing step.</statement>
<verification>
<criterion>Given scanning, curation or packaging, when that step tries to read a publishing credential, then access is denied.</criterion>
<criterion>Given a platform configuration that holds a credential value instead of a reference, when any command loads it, then the command fails without printing the value.</criterion>
</verification>
</requirement>
<requirement id="R-025" priority="must" source="user" status="active">
<title>Refuse repeats</title>
<statement>The system MUST refuse a plan item whose primary asset is already published in full on the same platform in the same format, or for Reddit, in the same subreddit and format.</statement>
<verification>
<criterion>Given an article published on Dev.to and then revised, when a plan targets Dev.to articles with it again, then validation fails and names the earlier publication.</criterion>
<criterion>Given a take published as a long YouTube video, when a plan targets a YouTube Short from it, then validation passes.</criterion>
<criterion>Given an article already posted to one subreddit, when a plan targets a different subreddit with it, then validation passes; when it targets the same subreddit, then validation fails.</criterion>
<criterion>Given a Reddit item with no subreddit, when the plan is validated, then validation fails and names the item.</criterion>
<criterion>Given a repo used only as a supporting source, when a new article cites it, then validation passes.</criterion>
</verification>
</requirement>
<requirement id="R-026" priority="must" source="user" status="active">
<title>Refuse overlapping clips</title>
<statement>The system MUST refuse a clip that overlaps an already published clip of the same take, on the same platform and format, by more than 25% of the shorter clip.</statement>
<verification>
<criterion>Given a published clip at 75-120s, when a plan proposes 105-150s, then validation fails.</criterion>
<criterion>Given the same published clip, when a plan proposes 110-155s, then validation passes.</criterion>
</verification>
</requirement>
<requirement id="R-027" priority="must" source="user" status="active">
<title>Draft music copy</title>
<statement>The system MUST draft the text deliverables a music item's platform and format require.</statement>
<verification>
<criterion>Given a ratified music item, when packaging runs, then the bundle holds each required title, description and caption within the platform's length limits.</criterion>
<criterion>Given drafted music text, when its provenance is viewed, then its inputs are the title, artist, catalog metadata and the plan's angle notes only.</criterion>
<criterion>Given a gear, opinion, commentary or war story recording with no angle notes, when the plan is validated, then validation fails and names the item.</criterion>
</verification>
</requirement>
<requirement id="R-028" priority="must" source="user" status="active">
<title>Scan daily</title>
<statement>The system MUST scan the watched folders once a day without the creator starting it.</statement>
<verification>
<criterion>Given the host is on and the creator is signed in at the scheduled time, when that time passes, then status shows a scan dated that day.</criterion>
<criterion>Given the host was off or signed out at the scheduled time, when the creator next signs in, then the missed scan runs.</criterion>
</verification>
</requirement>
<requirement id="R-029" priority="must" source="user" status="active">
<title>Release due items unattended</title>
<statement>The system MUST release approved api items within one hour of their scheduled time while the host is on and the creator is signed in.</statement>
<verification>
<criterion>Given an approved Bluesky item due at 09:00 and a host that is on and signed in, when it is 10:00, then the post is live.</criterion>
<criterion>Given the host was off or signed out at 09:00, when the creator has been signed in for one hour, then the post is live.</criterion>
</verification>
</requirement>
<requirement id="R-030" priority="must" source="user" status="active">
<title>Export a planning snapshot</title>
<statement>The system MUST export one read-only planning snapshot of the catalog, open plans and ledger.</statement>
<verification>
<criterion>Given a curated catalog, when the creator exports, then one file lists each shareable asset with its curation, open plan items and past publications.</criterion>
<criterion>Given an asset from a folder not marked shareable, when the creator exports, then the snapshot does not contain it.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Persistent records. Asset: ID, module, status, all current paths, current and earlier content hashes, metadata. Curation: asset, hash, model, prompt version, category, subtopics, audiences, recommended platforms, priority, evergreen, summary. Bundle: the DC-04 fields. Publication: plan item, primary asset, other source assets, platform, format, subreddit for Reddit, clip range or none, content hash, live URL, publish time. Records are never hard-deleted.</contract>
<contract id="DC-02">Platform configuration (config/platforms.yaml): one block per platform with enabled flag, publish_mode (api or manual_handoff), formats, whether a format allows code, length and media limits, required deliverables, and a credential reference for api platforms. In v0.2 only bluesky is api; linkedin, youtube, instagram, x, tiktok, facebook, dev_to, reddit, substack, medium and hacker_news are manual_handoff.</contract>
<contract id="DC-03">Plan (plans/{plan_id}.json): plan_id, horizon (weekly, biweekly, monthly, quarterly), status (DRAFT, RATIFIED, COMPLETED), items[]. Item: plan_item_id, module (tech, music), primary_asset_id, supporting_asset_ids[], code sources (repo path, commit), series_tag, target_platform, target_format, angle_notes, scheduled_for, deliverables[], clip start and length for vertical clips, subreddit for Reddit items, and optionally content category for recordings and thumbnail time.</contract>
<contract id="DC-04">Bundle: bundle_id, plan_item_id, module, status (PENDING_REVIEW, APPROVED, REJECTED, PUBLISHED, FAILED, SUPERSEDED), files, source lineage (path, hash, commit), AI-drafted text list, transforms[], regeneration note, approval (by, at).</contract>
<contract id="DC-05">Command line actions: scan, curate, export snapshot, validate plan, ratify plan, package plan, view bundle, approve, reject, regenerate, publish, log manual URL, status. Each failure exits non-zero with a reason.</contract>
<contract id="DC-06">Recording file name: {Song-Title}-by-{Artist} in hyphen-separated words, split at the last -by-. Hyphens become spaces and capitalization is kept as written.</contract>
<contract id="DC-07">Curation vocabulary. Tech categories: tutorial, architecture, case study, opinion, project release. Tech audiences: engineers, architects, hiring managers. Music categories: original, cover, technique, gear, opinion, commentary, war story. Music audiences: general listeners, fellow musicians, music buyers. Subtopics are free text.</contract>
</data_contracts>
<non_goals>
<item>Generating original music, performances, video, imagery, code or ungrounded technical claims: the sources are human-authored.</item>
<item>Automating platforms that offer no approved write access, through scrapers or browser automation: it breaks their terms.</item>
<item>Exposing any control surface to the public internet: this is a private single-user tool.</item>
<item>Giving AI steps access to publishing credentials: only the publishing step needs them.</item>
<item>Hard-deleting catalog or ledger history: lineage must survive file changes.</item>
<item>Republishing a revised asset to the same platform and format: the creator ruled it out on 2026-12-29, with no override.</item>
</non_goals>
<later>
<item priority="later">Remote control API and private-network review UI, including rescheduling and bundle viewing</item>
<item priority="later">Automate Dev.to publishing</item>
<item priority="later">Automate LinkedIn publishing</item>
<item priority="later">Automate X publishing</item>
<item priority="later">Automate YouTube publishing; first test whether uploads from an unaudited project stay private</item>
<item priority="later">Automate Instagram publishing</item>
<item priority="later">Automate Facebook publishing</item>
<item priority="later">Automate TikTok publishing, if its audit accepts a single-creator tool</item>
<item priority="later">Automate Reddit publishing, if a route exists after public API access ends</item>
<item priority="later">Automate Substack, Medium and Hacker News publishing, only if they offer official write access</item>
<item priority="later">Durable workflow engine (Temporal) wrapping the independently rerunnable steps</item>
<item priority="later">Local model inference and GPU lane isolation (RTX 5060 Ti 16GB, one inference job at a time)</item>
<item priority="later">Fallback AI providers and automatic retries</item>
<item priority="later">Rendered diagrams for tech bundles</item>
<item priority="later">Automatic highlight scoring for clip start</item>
<item priority="later">Code structure and PDF layout metadata</item>
<item priority="later">Web trend research in the planning skill</item>
<item priority="later">Publication metrics, snapshots and their use in planning</item>
<item priority="later">Similarity search across assets (pgvector) and related-asset links</item>
<item priority="later">Written media in the music module</item>
<item priority="later">Transcription of spoken recordings</item>
<item priority="later">Dry-run publishing</item>
<item priority="later">Golden evaluation set for curation and quote checks</item>
<item priority="later">Chat notifications with approve and reject buttons</item>
<item priority="later">Self-hosted search</item>
</later>
<constraints>
<constraint basis="given" area="environment">Appetite: 1-2 weekends.</constraint>
<constraint basis="given" area="environment">AI enrichment costs stay under $1 per month.</constraint>
<constraint basis="given" area="working">Start with weekly planning sessions; longer horizons use the same plan format.</constraint>
<constraint basis="chosen" area="technical">Each step can be rerun on its own without repeating completed work, so a workflow engine can wrap it later.</constraint>
<constraint basis="chosen" area="technical">Python and ffmpeg.</constraint>
<constraint basis="chosen" area="technical">SQLite holds the records.</constraint>
<constraint basis="chosen" area="technical">Two Docker containers from one image on Docker Desktop: a worker without publishing credentials, and a publisher that holds them.</constraint>
<constraint basis="chosen" area="technical">Claude Haiku 5.5 is the AI provider for curation and drafting.</constraint>
<constraint basis="observed" area="technical">Docker Desktop starts when the creator signs in to Windows, not at boot (checked 2026-12-30).</constraint>
<constraint basis="observed" area="technical">Bluesky accepts videos up to 10 minutes and 300 MB from an account with a verified email (checked 2026-12-30).</constraint>
<constraint basis="given" area="environment">Runs on Windows on the creator's main rig.</constraint>
<constraint basis="given" area="technical">Music sources are video or audio recordings only.</constraint>
<constraint basis="given" area="working">Code lives in its own JiveRepo folder. Recordings, plans, outbox files, the catalog and the ledger stay out of Git because JiveRepo is a public portfolio.</constraint>
<constraint basis="given" area="working">One coding agent works on the project, planning on a higher model and coding on a lower one.</constraint>
<constraint basis="given" area="working">The agent proposes commit messages; the creator makes every commit.</constraint>
<constraint basis="given" area="working">Weekday commits and pushes happen after 18:00 ET.</constraint>
<constraint basis="observed" area="technical">Reddit stopped accepting public API access requests on 2026-10-31 and ends remaining public access in March 2027 (checked 2026-12-29).</constraint>
<constraint basis="observed" area="technical">TikTok restricts direct posts from unaudited apps to private viewing (checked 2026-12-29).</constraint>
<constraint basis="given" area="technical">Substack, Medium (new tokens) and Hacker News have no usable official write API.</constraint>
<constraint basis="given" area="technical">The Facebook Reels publishing API caps Reels at 90 seconds.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="confirmed">Code style is functional_purist.</assumption>
<assumption status="open">AI may derive music metadata from text only. It does not supply tuning or capo, which it cannot hear.</assumption>
<assumption status="open">Punctuation lost in a file name (Don't, AC/DC) is corrected by the creator at approval.</assumption>
<assumption status="confirmed">Dead air means audio below -50 dBFS lasting over 0.5s, at the start and end of a take only.</assumption>
<assumption status="confirmed">The catalog indexes Markdown, PDF, video and audio files. Code is cited in a plan by repo path and commit, not indexed.</assumption>
<assumption status="confirmed">Audio-only recordings produce a master and text only.</assumption>
<assumption status="confirmed">The rumble filter cuts below 40 Hz, to allow bass recordings.</assumption>
<assumption status="confirmed">The thumbnail frame is the midpoint of the clip unless the plan gives a time.</assumption>
<assumption status="confirmed">Text sent to an AI service is limited to 12,000 characters per request.</assumption>
<assumption status="confirmed">A file that is both renamed and edited between scans is indexed as a new asset, so repeat checks miss it. Accepted by the creator on 2026-12-29.</assumption>
</assumptions_and_debt>
<open_questions>
<question blocks="nothing">Which folders are watched, and which of them are shareable? Supplied in configuration at build time.</question>
</open_questions>
<change_log>
<entry version="0.1" date="2026-12-28" r_ids="R-001 to R-010">Initial specification.</entry>
<entry version="0.2" date="2026-12-29" r_ids="R-001 to R-030">Set tier T1 and a 1-2 weekend appetite. Narrowed R-001 to R-010 to one behavior each and split the rest into R-011 to R-030. Reddit, TikTok and all other platforms except Bluesky use the manual outbox. Moved Temporal, local inference, remote control, metrics, pgvector and other API publishers to later. Blocked republishing with no override. Set the curation vocabulary, and take song title and artist from the file name.</entry>
<entry version="0.3" date="2026-12-30" r_ids="R-028, R-029">R-028 and R-029 now require the creator to be signed in, because Docker Desktop starts at sign-in. Added the chosen datastore, containers and AI provider as constraints. Closed the design questions they answer.</entry>
<entry version="0.4" date="2026-12-30" r_ids="R-025">R-025 tracks Reddit repeats per subreddit. DC-03 gains subreddit, optional content category and optional thumbnail time; DC-01 publications record the subreddit. Confirmed by the creator.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-29">
<check n="1" result="na">No packet; change request against v0.1.</check>
<check n="2" result="pass">All 30 requirements have a source, a MUST statement and at least one criterion.</check>
<check n="3" result="pass">Every criterion names an observable result; numeric limits are stated.</check>
<check n="4" result="pass">No statement names a library, datastore or framework. Bluesky is a target platform.</check>
<check n="5" result="pass">6 non-goals.</check>
<check n="6" result="fixed">Rechecked against v0.1. Music text drafting, the daily scan and scheduled release had been dropped and were restored as R-027 to R-029.</check>
<check n="7" result="pass">Every constraint has a basis.</check>
<check n="8" result="pass">No open question blocks a requirement; the one remaining question is supplied at build time.</check>
<check n="9" result="pass">Two unconfirmed defaults are listed as open assumptions.</check>
<summary>First cut: one plan with a tech item and a music item runs from scan to release at tier T1. Bluesky posts by API and the other 11 platforms use the manual outbox. The planning skill works from an exported snapshot, so it runs in the IDE or in chat. Deferred: the workflow engine, local inference, remote control, metrics, similarity search, and automation for the other platforms. Whether 30 requirements fit 1-2 weekends is checked when the plan is sized. The v0.3 change to R-028 and R-029 was confirmed by the creator on 2026-12-30.</summary>
</gate_report>
</requirements_spec>
