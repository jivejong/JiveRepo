<handoff_packet source="kickoff" version="1">

  <frame>
    <idea>A turn-based East Coast vs. West Coast AI rap battle web app with live voice synthesis, agent-controlled stage/beat changes, mid-verse moderation interrupts, and session telemetry.</idea>
    <problem>The author's portfolio lacks a demonstrable project combining multi-agent orchestration, tool calling, multimodal audio streaming, and observability.</problem>
    <success>A publicly deployed URL where rap battles run to completion, with working heat checks and mid-verse security stops.</success>
    <appetite>8-12 hours target (24 hours max)</appetite>
    <tier>T1</tier>
    <visibility>public</visibility>
  </frame>

  <scope>
    <item id="F-01" priority="must">User selects a battle subject to start a cypher.</item>
    <item id="F-02" priority="must">East Coast and West Coast MCs trade round-based rap verses.</item>
    <item id="F-03" priority="must">Parallel Heat Index moderation evaluates every verse (1-10).</item>
    <item id="F-04" priority="must">Security cuts the MC's mic mid-verse with record-scratch SFX if the line is crossed.</item>
    <item id="F-05" priority="must">Live voice synthesis for all agents.</item>
    <item id="F-06" priority="must">MCs dynamically switch the background beat (10 pre-generated tracks) via tool call.</item>
    <item id="F-07" priority="must">MCs and Security dynamically change stage lighting themes/strobe via tool call.</item>
    <item id="F-08" priority="must">Session telemetry tracking LLM tokens, tool calls, and TTS credits.</item>
    <item id="F-09" priority="must">Mock TTS toggle for zero-credit local testing.</item>
    <item id="F-10" priority="must">Judges evaluate the final transcript if max rounds complete safely.</item>
    <item id="F-11" priority="should">Moderator introduces the battle and runs the coin toss.</item>
    <item id="F-12" priority="should">Beat-to-vocal audio mixing with auto-ducking.</item>
    <item id="F-13" priority="could">Text animations synced to vocal delivery timestamps.</item>
    <item id="F-14" priority="out">User accounts, authentication, and persistent database storage.</item>
  </scope>

<walking_skeleton>F-01, F-02, F-03, F-04, F-05, F-06, F-07, F-08, F-09, F-10: User enters a subject, East and West MCs trade verses while calling beat/lighting tools and streaming audio (Mock or Live TTS) with parallel Heat Checks, Security cuts the mic mid-verse if a line is crossed or Judges evaluate the final transcript if max rounds complete safely, and telemetry logs session totals.</walking_skeleton>

<constraints_stated>
<constraint basis="chosen">Exclusively use gemini-3.1-flash-lite via the google-genai SDK.</constraint>
<constraint basis="chosen">ElevenLabs Free Tier (10,000 credits/month, non-commercial, attribution required).</constraint>
<constraint basis="chosen">No database setup and no authentication.</constraint>
<constraint basis="chosen">Strict rhyme schemes; reject standard AI filler words.</constraint>
</constraints_stated>

  <assumptions>
  </assumptions>

<open_questions>
<question blocking="yes">What is max_rounds and how many bars per verse?</question>
<question blocking="no">Is session telemetry rendered in an in-app UI panel or logged to backend console only?</question>
<question blocking="no">How should the UI behave if ElevenLabs' upstream safety filter rejects a verse before Security cuts the mic?</question>
</open_questions>

<excluded_input>BRAINSTORM.md is archived. Downstream stages MUST NOT read it. If visibility is public, exclude it from publication.</excluded_input>

<gate_report stage="kickoff" date="2026-11-29">
<check n="1" result="pass">F-01 through F-10 confirmed as Must; F-10 promoted to match walking skeleton.</check>
<check n="2" result="pass">F-14 explicitly scoped Out.</check>
<check n="3" result="pass">Walking skeleton named using Must items only (F-01 through F-10).</check>
<check n="4" result="pass">All three unresolved questions recorded in open_questions.</check>
<check n="5" result="pass">All packet items confirmed in Phase 1; quarantined approach items excluded.</check>
<summary>Scoped a T1 public portfolio rap-battle web app (8-12h target, 24h max) to 10 Musts covering subject input, MC rounds, beat/lighting tool calls, live/mock TTS, parallel heat checks, mid-verse security interrupts, judge evaluation, and session telemetry. Deferred moderator intro, auto-ducking, and timestamped text sync to Should/Could, and excluded auth/database. Four tech/cost constraints recorded as chosen; three open questions passed to Requirements.</summary>
</gate_report>

</handoff_packet>
