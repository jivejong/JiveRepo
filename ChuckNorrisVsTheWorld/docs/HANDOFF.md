# Kickoff Handoff: Chuck Norris vs. the World Analytics Dashboard

<handoff_packet source="kickoff" version="1">

  <frame>
    <idea>A C# app that keeps a Chuck Norris profile, built from fixed lore plus changing defeat data, alongside an analytics dashboard; users submit new opponents and get back a defeat outcome.</idea>
    <problem>Jong needs a portfolio domain other than Northwind to show C#, data pipelines, RAG and AI engineering. The users are Jong running the app locally and portfolio reviewers who clone the public repo.</problem>
    <success>Runs locally. A public repo with a README and demo video shows the demo lookup path resolving a submitted opponent and the dashboard updating in under 30 seconds.</success>
    <appetite>24 hours or less for the Phase 1 MVP</appetite>
    <tier>T1</tier>
    <visibility>public</visibility>
  </frame>

  <scope>
    <item id="F-01" priority="must">One-time ingest of the seed CSV into the datastore.</item>
    <item id="F-02" priority="must">Submit an opponent and get a defeat outcome.</item>
    <item id="F-03" priority="must">Lookup 1: semantic match returns the existing record; no duplicate row.</item>
    <item id="F-04" priority="must">Lookup 3: an LLM generates a winning outcome when Lookup 1 misses.</item>
    <item id="F-05" priority="must">Check every written-back record against the schema and the dominance invariant; reject it if it fails.</item>
    <item id="F-06" priority="must">Write new records back; profile and charts refresh.</item>
    <item id="F-07" priority="must">Profile stats calculated from the data (which stats: open question).</item>
    <item id="F-08" priority="must">Display the baseline lore document.</item>
    <item id="F-09" priority="must">Category breakdown chart.</item>
    <item id="F-10" priority="should">Lookup 2: api.chucknorris.io fallback between Lookup 1 and Lookup 3, explicit jokes excluded.</item>
    <item id="F-11" priority="should">Defeats-over-time chart and time-to-defeat chart.</item>
    <item id="F-12" priority="should">Tag each record's source (CanonicalSeed / ApiCanon / LlmGenerated).</item>
    <item id="F-13" priority="should">LLM-synthesized displayed lore (baseline plus qualifying data), using the relevance test.</item>
    <item id="F-14" priority="could">Challenge count per opponent.</item>
    <item id="F-15" priority="could">ReviewedForTraining flag and manual relevance override for human-reviewed data.</item>
    <item id="F-16" priority="later">Export verified QA pairs for training.</item>
    <item id="F-17" priority="later">Little Chuck: standalone small-model chatbot about how to defeat opponents; does not replace any lookup.</item>
    <item id="F-18" priority="out">User accounts or sign-in.</item>
    <item id="F-19" priority="out">Hosted or cloud deployment.</item>
    <item id="F-20" priority="out">Scraping the facts website at runtime.</item>
    <item id="F-21" priority="out">Editing the baseline lore from inside the app.</item>
  </scope>

  <walking_skeleton>F-01, F-02, F-03, F-04, F-05, F-06, F-09: ingest the seed, submit an unseen opponent, Lookup 1 misses, the LLM generates a record, it is validated and written back, and the category chart updates. This is also the demo path.</walking_skeleton>

  <constraints_stated>
    <constraint basis="given">C1: C# is the primary language.</constraint>
    <constraint basis="given">C3: Dominance invariant: Chuck never loses, struggles or draws.</constraint>
    <constraint basis="given">C7: The baseline lore (Jong's summary document) is ground truth and never changes; the lore shown in the app is a separate layer derived from it.</constraint>
    <constraint basis="given">C8: Lore comes from Jong's own summary document in the repo, based on a Chuck Norris facts website; the website is not read at runtime.</constraint>
    <constraint basis="given">C9: The repo is public; BRAINSTORM.md is left out of what gets published.</constraint>
    <constraint basis="chosen">C2: The seed is generated offline by Canonical Data Maker as a CSV of about 1,000 rows.</constraint>
    <constraint basis="chosen">C4: Seed schema: OpponentName, OpponentDescription, Category, DefeatDate, MethodOfDefeat, TimeToDefeatMs (may be negative), OutcomeSummary, CanonAuditNote (optional).</constraint>
    <constraint basis="chosen">C5: The API source is api.chucknorris.io; the old ICNDB endpoint is not used.</constraint>
    <constraint basis="chosen">C6: Explicit-category jokes are excluded.</constraint>
    <constraint basis="chosen">C10: The 30-second target applies only to the lookup path shown in the demo.</constraint>
    <constraint basis="chosen">C11: Data written to the dataset will later feed the Little Chuck training pipeline.</constraint>
    <constraint basis="chosen">C12: Relevance test (any one criterion qualifies): category not in the lore, unique opponent, opponent faced more than 3 times, or human-reviewed override.</constraint>
    <constraint basis="chosen">C13: An LLM produces the displayed lore from the baseline plus qualifying data, and partly decides what counts as significant.</constraint>
  </constraints_stated>

  <assumptions>
    <assumption>None recorded; no "you decide" outcomes in this kickoff.</assumption>
  </assumptions>

  <open_questions>
    <question blocking="yes">Which profile stats come from lore and which from data (total defeats, win rate, signature move, fastest KO, others)?</question>
    <question blocking="yes">What counts as a "matching opponent" for the Lookup 1 semantic match, and what is the threshold?</question>
    <question blocking="yes">What DefeatDate does a newly generated record get: the submission time or a generated value?</question>
    <question blocking="yes">Is the C4 seed schema final, and is CanonAuditNote in it or not?</question>
    <question blocking="no">Can Lookup 3 (LLM) reliably finish within the 30-second demo target on the chosen model?</question>
    <question blocking="no">What does "unique opponent" mean in C12? With any-one-qualifies, every write-back may trigger lore synthesis.</question>
    <question blocking="no">The LLM partly judges significance and when data is "strong enough" to override the baseline in the displayed lore. What deterministic bound or test applies?</question>
    <question blocking="no">Does lore synthesis run during submission (counting against the 30-second target) or separately?</question>
    <question blocking="no">Is the baseline lore visible in the app next to the displayed lore, or only kept in the repo?</question>
    <question blocking="no">How does an api.chucknorris.io joke map to the record schema (Category, DefeatDate, TimeToDefeatMs)?</question>
    <question blocking="no">How should negative TimeToDefeatMs values appear in the time-to-defeat chart?</question>
    <question blocking="no">Who reviews written-back API and LLM records before they become training data for Little Chuck?</question>
    <question blocking="no">How is the lore summary kept to Jong's own words, with the facts site credited, since it is published in a public repo?</question>
    <question blocking="no">Should free-text opponent names be limited (real people, offensive input) before they reach the LLM?</question>
    <question blocking="no">What are api.chucknorris.io's uptime, rate limits and terms of use?</question>
    <question blocking="no">Is there a cap on LLM cost or calls per Lookup 3 miss?</question>
  </open_questions>

  <excluded_input>BRAINSTORM.md is archived. Downstream stages MUST NOT read it. If visibility is public, exclude it from publication.</excluded_input>

  <gate_report stage="kickoff" date="2026-12-05">
    <check n="1" result="pass">All nine Musts (F-01 to F-09) were confirmed by Jong in Phase 1.</check>
    <check n="2" result="pass">Out has four items (F-18 to F-21).</check>
    <check n="3" result="pass">The walking skeleton is named and uses only Musts; it doubles as the demo path.</check>
    <check n="4" result="pass">All 16 unresolved decisions are in open_questions; 4 block Requirements.</check>
    <check n="5" result="pass">Every scope item and constraint was confirmed by Jong in Phase 0 or 1; the quarantined approach items are excluded.</check>
    <summary>Decided: a T1, locally run, public C# portfolio app with a 24-hour MVP. Nine Musts: seed ingest, submit, Lookup 1 semantic match, Lookup 3 LLM fallback, validation of written-back records, write-back and refresh, profile stats, baseline lore display, and a category chart. The demo path is a Lookup 1 miss resolved by Lookup 3, finishing in under 30 seconds. Lore has two layers: a fixed baseline document Jong writes, and a displayed lore an LLM produces from it plus qualifying data. Deferred: the api.chucknorris.io fallback, extra charts, source tagging and lore synthesis (Should); challenge count and review flag (Could); QA export and the Little Chuck chatbot (Later). The quarantined stack ideas (.NET 11, pgvector, Blazor, Aspire, Ollama and others) are left for Requirements and design. Requirements must first settle the profile stats, the match threshold, DefeatDate for new records, and the final seed schema.</summary>
  </gate_report>
</handoff_packet>
