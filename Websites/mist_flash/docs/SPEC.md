<requirements_spec source="user_chat" version="0.2" project="Who Killed Flash">

<goal>
<idea>A browser-based, MYST-style game in which the player investigates six suspects in the death of Flash and finds that all of them did it.</idea>
<problem>A portfolio piece, and a game for people who remember Flash and MYST.</problem>
<success>A player can start at the intro, earn all six keyframes, and reach the verdict with the victim file.</success>
<actors><actor>Player using a desktop browser</actor></actors>
</goal>

<tier visibility="public">T1; tier rules apply by reference. <deviation>No automated tests: accepted by the user on 2026-12-08 because of the nature of the game.</deviation></tier>

<requirements>

<requirement id="R-001" priority="must" source="user" status="active">
<title>Memo Study clue</title>
<statement>The game MUST award the Memo Study keyframe when all four indictments (proprietary lock-in, Mac crashes, touchscreens, battery drain) are uncovered before the battery empties.</statement>
<verification>
<criterion>Given three indictments are uncovered and charge remains, when the player uncovers the fourth, then the keyframe appears on the timeline.</criterion>
<criterion>Given fewer than four are uncovered, when the battery empties, then no keyframe appears.</criterion>
</verification>
</requirement>

<requirement id="R-002" priority="must" source="user" status="active">
<title>Audio Booth clue</title>
<statement>The game MUST award the Audio Booth keyframe when every soundboard sound has been triggered once.</statement>
<verification>
<criterion>Given one sound is untriggered, when the player triggers it, then the keyframe appears.</criterion>
<criterion>Given one sound is untriggered, when the player repeats another sound, then no keyframe appears.</criterion>
</verification>
</requirement>

<requirement id="R-003" priority="must" source="user" status="active">
<title>Audio Booth visual cue</title>
<statement>The game MUST show an on-screen cue identifying each sound triggered.</statement>
<verification>
<criterion>Given sound is muted, when the player triggers a sound, then its cue is visible.</criterion>
</verification>
</requirement>

<requirement id="R-004" priority="must" source="user" status="active">
<title>Vector Gallery clue</title>
<statement>The game MUST award the Vector Gallery keyframe when the player turns on the frame-time display while the microsite is running.</statement>
<verification>
<criterion>Given the microsite is running with the display off, when the player turns it on, then the keyframe appears.</criterion>
<criterion>Given the display is off, when the player uses any other microsite control, then no keyframe appears.</criterion>
</verification>
</requirement>

<requirement id="R-005" priority="must" source="user" status="active">
<title>Projection Room clue</title>
<statement>The game MUST award the Projection Room keyframe when the player confirms January 2015 on the scrubber.</statement>
<verification>
<criterion>Given the scrubber is on January 2015, when the player confirms, then "January 27, 2015" is shown with the new keyframe.</criterion>
<criterion>Given another month is selected, when the player confirms, then no keyframe appears.</criterion>
</verification>
</requirement>

<requirement id="R-006" priority="must" source="user" status="active">
<title>Server Ward clue</title>
<statement>The game MUST award the Server Ward keyframe when the player closes 15 popups before the browser crashes.</statement>
<verification>
<criterion>Given 14 are closed, when the player closes the 15th before the crash, then the keyframe appears.</criterion>
<criterion>Given fewer than 15 are closed, when the crash occurs, then no keyframe appears.</criterion>
</verification>
</requirement>

<requirement id="R-007" priority="must" source="user" status="active">
<title>Restart after a fail</title>
<statement>The game MUST restart a room's interaction from the beginning after a fail.</statement>
<verification>
<criterion>Given the Memo Study is in progress, when the battery empties, then all four indictments are covered again with a full battery.</criterion>
<criterion>Given the Server Ward is in progress, when the crash occurs, then the closed-popup count returns to zero, either at the crash or when the player selects "Restart browser".</criterion>
</verification>
</requirement>

<requirement id="R-008" priority="must" source="user" status="active">
<title>Hint after fails</title>
<statement>The game MUST show a hint after the third fail in the same room.</statement>
<verification>
<criterion>Given two fails in a room, when the third occurs, then that room's hint is visible.</criterion>
<criterion>Given fewer than three fails in a room, when the player is in it, then no hint is visible.</criterion>
</verification>
</requirement>

<requirement id="R-009" priority="must" source="user" status="active">
<title>Vault lock</title>
<statement>The game MUST keep the vault closed until all five room keyframes are earned.</statement>
<verification>
<criterion>Given four keyframes, when the player selects the vault, then it stays closed.</criterion>
<criterion>Given five keyframes, when the player selects the vault, then it opens.</criterion>
</verification>
</requirement>

<requirement id="R-010" priority="must" source="user" status="active">
<title>Kill switch effect</title>
<statement>The game MUST replace every interactive element except the vault switch, mute control, reduced-motion control with a dead-plugin icon while the switch is flipped.</statement>
<verification>
<criterion>Given the vault is open, when the player flips the switch, then every other interactive element shows the icon.</criterion>
<criterion>Given the switch is flipped, when the player selects an icon, then nothing happens.</criterion>
<criterion>Given the switch is flipped, when the player flips it back, then the elements return.</criterion>
</verification>
</requirement>

<requirement id="R-011" priority="must" source="user" status="active">
<title>Sixth keyframe</title>
<statement>The game MUST award the sixth keyframe when the player flips the switch back.</statement>
<verification>
<criterion>Given the switch is flipped, when the player flips it back, then six keyframes show.</criterion>
<criterion>Given the switch has not been flipped, when the player is in the vault, then only five show.</criterion>
</verification>
</requirement>

<requirement id="R-012" priority="must" source="user" status="active">
<title>Verdict</title>
<statement>The game MUST show a verdict holding all six suspects responsible once the sixth keyframe is earned.</statement>
<verification>
<criterion>Given five keyframes, when the sixth is earned, then the verdict names all six.</criterion>
<criterion>Given fewer than six, when the player explores any area, then no verdict is shown.</criterion>
</verification>
</requirement>

<requirement id="R-013" priority="must" source="user" status="active">
<title>Aliases</title>
<statement>The game MUST label each suspect by alias before the verdict.</statement>
<verification>
<criterion>Given the verdict is not shown, when a suspect is labelled, then the label is the alias listed in DC-02.</criterion>
<criterion>Given the verdict is not shown, when room content hints at an identity, then the suspect's label is still the alias.</criterion>
</verification>
</requirement>

<requirement id="R-014" priority="must" source="user" status="active">
<title>Unmasking</title>
<statement>The game MUST show each suspect's identity beside its alias in the verdict.</statement>
<verification>
<criterion>Given the verdict is shown, when the player reads it, then all six pairs match DC-02.</criterion>
<criterion>Given fewer than six keyframes, when the player views any suspect, then no identity label appears.</criterion>
</verification>
</requirement>

<requirement id="R-015" priority="must" source="user" status="active">
<title>Victim file</title>
<statement>The game MUST end the verdict with: "Born FutureSplash. Raised by Macromedia. Died in Adobe's care."</statement>
<verification>
<criterion>Given the verdict is shown, when the player reaches its end, then that line is the last story text.</criterion>
<criterion>Given the verdict is not shown, when the player explores, then the line does not appear.</criterion>
</verification>
</requirement>

<requirement id="R-016" priority="must" source="user" status="active">
<title>Case timeline</title>
<statement>The game MUST show a six-frame timeline in which each suspect's own frame is marked once its clue is earned.</statement>
<verification>
<criterion>Given no clues, when the player enters the foyer, then six empty frames show.</criterion>
<criterion>Given the third suspect's clue is earned first, when the timeline updates, then only frame 3 is marked.</criterion>
<criterion>Given a clue is already earned, when the player completes that room again, then the timeline is unchanged.</criterion>
</verification>
</requirement>

<requirement id="R-017" priority="must" source="user" status="active">
<title>Intro</title>
<statement>The game MUST play an animated intro at the start of each visit.</statement>
<verification>
<criterion>Given a new visit or reload, when the game opens, then the intro plays.</criterion>
<criterion>Given the intro finishes, when the player selects "Enter", then the foyer appears.</criterion>
</verification>
</requirement>

<requirement id="R-018" priority="must" source="user" status="active">
<title>Skip Intro</title>
<statement>The game MUST let the player skip the intro.</statement>
<verification>
<criterion>Given the intro is playing, when the player selects "Skip Intro", then the foyer appears.</criterion>
<criterion>Given the intro is playing, when the player clicks elsewhere, then it keeps playing.</criterion>
</verification>
</requirement>

<requirement id="R-019" priority="must" source="user" status="active">
<title>Silent start</title>
<statement>The game MUST stay silent until the player's first click.</statement>
<verification>
<criterion>Given the game has just opened, when the player has not clicked, then no sound plays.</criterion>
<criterion>Given the intro is playing, when the player selects "Skip Intro", then later sounds are audible.</criterion>
</verification>
</requirement>

<requirement id="R-020" priority="must" source="user" status="active">
<title>Mute</title>
<statement>The game MUST let the player mute all sound from any screen.</statement>
<verification>
<criterion>Given sound is on, when the player mutes, then nothing is audible until unmuted.</criterion>
<criterion>Given sound is muted, when the player changes rooms, then it stays muted.</criterion>
</verification>
</requirement>

<requirement id="R-021" priority="must" source="user" status="active">
<title>Reduced motion</title>
<statement>The game MUST let the player turn off decorative motion from any screen.</statement>
<verification>
<criterion>Given decorative motion is off, when the player moves in the Vector Gallery, then there is no particle trail or spring bounce.</criterion>
<criterion>Given decorative motion is off, when the intro or popups appear, then they appear without animated movement.</criterion>
<criterion>Given decorative motion is off, when the player plays a game that needs movement, then that movement continues.</criterion>
</verification>
</requirement>

<requirement id="R-022" priority="should" source="user" status="active">
<title>Flyer</title>
<statement>The game SHOULD offer a one-button flyer in the Vector Gallery, won by flying 30 seconds without touching a wall.</statement>
<verification>
<criterion>Given 29 seconds flown, when the player reaches 30, then a win message shows.</criterion>
<criterion>Given a flight is under way, when the player touches a wall, then it restarts with no win.</criterion>
</verification>
</requirement>

<requirement id="R-023" priority="should" source="user" status="active">
<title>Simon says</title>
<statement>The game SHOULD offer a sequence game in the Audio Booth, won by repeating sequences that grow from 1 to 5 sounds.</statement>
<verification>
<criterion>Given sound is muted, when the player repeats the five-sound sequence from its on-screen cues, then a win message shows.</criterion>
<criterion>Given a sequence has played, when the player chooses a wrong sound, then the game restarts at one sound.</criterion>
</verification>
</requirement>

<requirement id="R-024" priority="should" source="user" status="active">
<title>Timing game</title>
<statement>The game SHOULD offer a timing game in the Projection Room, won by stopping a self-moving, intermittently stalling playhead on April 2010, then January 2015.</statement>
<verification>
<criterion>Given April 2010 is done, when the player stops on January 2015, then a win message shows.</criterion>
<criterion>Given either target is pending, when the player stops on another month, then the game restarts at April 2010.</criterion>
<criterion>Given the timing game is running, when 10 seconds pass without input, then the playhead has paused at least once for 1 second, then resumed.</criterion>
</verification>
</requirement>

<requirement id="R-025" priority="should" source="user" status="active">
<title>Game fails do not count</title>
<statement>The game SHOULD leave a room's fail count unchanged when an optional game is failed.</statement>
<verification>
<criterion>Given two interaction fails, when the player fails the optional game, then no hint appears.</criterion>
</verification>
</requirement>

<requirement id="R-026" priority="must" source="user" status="active">
<title>Enter rooms</title>
<statement>The game MUST let the player enter any of the five rooms from the foyer in any order.</statement>
<verification>
<criterion>Given a new visit, when the player selects any of the five doors, then that room appears.</criterion>
<criterion>Given the foyer is shown, when the player clicks an area with nothing to select, then the view does not change.</criterion>
</verification>
</requirement>

<requirement id="R-027" priority="must" source="user" status="active">
<title>Return to the foyer</title>
<statement>The game MUST let the player return to the foyer from any room while the kill switch is not flipped.</statement>
<verification>
<criterion>Given the player is in any room, including the vault with the switch not flipped, when they choose to go back, then the foyer appears.</criterion>
<criterion>Given keyframes are earned, when the player returns, then the timeline still shows them.</criterion>
</verification>
</requirement>

<requirement id="R-028" priority="must" source="user" status="active">
<title>Keep fail counts</title>
<statement>The game MUST keep each room's fail count for the whole visit.</statement>
<verification>
<criterion>Given two fails, when the player leaves, returns, then fails again, then the hint appears.</criterion>
</verification>
</requirement>

<requirement id="R-029" priority="must" source="user" status="active">
<title>Restart on return</title>
<statement>The game MUST restart an unfinished interaction when the player returns to its room.</statement>
<verification>
<criterion>Given two indictments are uncovered, when the player leaves then returns, then all four are covered.</criterion>
</verification>
</requirement>

<requirement id="R-030" priority="must" source="user" status="active">
<title>Legacy Plugin drain</title>
<statement>The game MUST drain the Memo Study battery faster while "Legacy Plugin" is on.</statement>
<verification>
<criterion>Given a started interaction with a full battery and the plugin off, when left alone, then the battery empties in 90 seconds.</criterion>
<criterion>Given a started interaction with a full battery and the plugin on, when left alone, then the battery empties in 30 seconds.</criterion>
</verification>
</requirement>

<requirement id="R-031" priority="should" source="user" status="active">
<title>Evidence board</title>
<statement>The game SHOULD show an evidence board, opened from the foyer desk, listing each suspect's alias with earned clues marked.</statement>
<verification>
<criterion>Given one clue is earned, when the player opens the board, then six aliases show with that one marked.</criterion>
<criterion>Given the board is open, when the player closes it, then the foyer appears.</criterion>
</verification>
</requirement>

<requirement id="R-032" priority="must" source="user" status="active">
<title>Fan noise</title>
<statement>The game MUST play a rising fan noise while "Legacy Plugin" is on.</statement>
<verification>
<criterion>Given sound is on, when the player turns the plugin on, then the noise grows louder over 5 seconds.</criterion>
<criterion>Given the noise is playing, when the player turns the plugin off or leaves the room, then it stops.</criterion>
</verification>
</requirement>

<requirement id="R-033" priority="must" source="user" status="active">
<title>2004 microsite</title>
<statement>The game MUST present a running 2004-style microsite in the Vector Gallery.</statement>
<verification>
<criterion>Given reduced motion is not selected, when a menu opens, then it bounces past its resting place before settling.</criterion>
<criterion>Given the microsite is running, when the pointer rests on a button, then the button changes shape.</criterion>
<criterion>Given reduced motion is not selected, when the pointer moves, then a fading particle trail follows.</criterion>
</verification>
</requirement>

<requirement id="R-034" priority="must" source="user" status="active">
<title>Soundboard</title>
<statement>The game MUST offer three sounds on the Audio Booth soundboard: a sci-fi click, a whoosh, a looping techno track.</statement>
<verification>
<criterion>Given sound is on, when the player triggers each one, then three distinct sounds play.</criterion>
<criterion>Given the loop is playing, when the player triggers it again or leaves the room, then it stops.</criterion>
</verification>
</requirement>

<requirement id="R-035" priority="must" source="user" status="active">
<title>Player eras</title>
<statement>The game MUST show the video player style matching the scrubber's date.</statement>
<verification>
<criterion>Given a date before January 2015, when it is selected, then the plug-in style player shows.</criterion>
<criterion>Given January 2015 or later, when it is selected, then the native style player shows.</criterion>
</verification>
</requirement>

<requirement id="R-036" priority="must" source="user" status="active">
<title>Scrubbed animation</title>
<statement>The game MUST show an animation in the player whose picture follows the scrubber position.</statement>
<verification>
<criterion>Given one month is selected, when the player moves to another, then the picture changes.</criterion>
<criterion>Given the player returns to an earlier month, when it is selected, then the same picture shows.</criterion>
</verification>
</requirement>

<requirement id="R-037" priority="must" source="user" status="active">
<title>Stability meter</title>
<statement>The game MUST crash the Server Ward browser when its stability meter empties 30 seconds after the start.</statement>
<verification>
<criterion>Given fewer than 15 popups are closed, when 30 seconds pass, then a crash screen shows.</criterion>
<criterion>Given the interaction is running, when 10 seconds pass, then the meter reads one third lower.</criterion>
</verification>
</requirement>

<requirement id="R-038" priority="must" source="user" status="active">
<title>Popup stream</title>
<statement>The game MUST add at least one new update popup every second while the interaction runs.</statement>
<verification>
<criterion>Given the interaction is running, when 10 seconds pass, then at least 10 popups have appeared.</criterion>
<criterion>Given the crash screen shows or 15 popups are closed, when time passes, then no more appear.</criterion>
</verification>
</requirement>

<requirement id="R-039" priority="must" source="user" status="active">
<title>Timed interactions wait for Start</title>
<statement>The game MUST begin a timed interaction only when the player selects "Start" in its room.</statement>
<verification>
<criterion>Given the player has entered the Memo Study without selecting "Start", when time passes, then the battery stays full.</criterion>
<criterion>Given the player has entered the Server Ward, when they select "Start", then popups begin to appear.</criterion>
</verification>
</requirement>

</requirements>

<data_contracts>
<contract id="DC-01">Nothing persists between visits. Within a visit: six keyframes (earned or not), one fail count per room, mute setting, reduced-motion setting.</contract>
<contract id="DC-02">Fixed suspect list as number, alias, identity, room:
1, The Archivist, Steve Jobs' open letter, Memo Study;
2, Vector Replicator, Canvas / SVG / CSS3, Vector Gallery;
3, Audio Specialist, Web Audio API, Audio Booth;
4, The Projectionist, HTML5 video and YouTube, Projection Room;
5, Server Operator, Zero-day patch popups, Server Ward;
6, The Vault Keeper, Adobe, Vault.</contract>
</data_contracts>

<non_goals>
<item>SWF files or a Flash emulator: the user ruled out SWF.</item>
<item>Phone and tablet support: desktop only, like Myst.</item>
<item>Saved progress: not wanted between visits.</item>
<item>Skipping a room: stuck players get hints instead.</item>
<item>Early accusations: none before the verdict.</item>
</non_goals>

<later>
<item priority="later">gotoAndStop() naming nod</item>
<item priority="later">Console message nod</item>
<item priority="later">Birth certificate find in the foyer</item>
</later>

<constraints>
<constraint basis="given" area="technical">Vanilla JavaScript and HTML.</constraint>
<constraint basis="given" area="technical">No SWF files.</constraint>
<constraint basis="given" area="technical">Soundboard sounds are generated; no audio files.</constraint>
<constraint basis="given" area="technical">Vector Gallery runs at 60 fps.</constraint>
<constraint basis="chosen" area="technical">60 fps is measured on the user's own machine.</constraint>
<constraint basis="given" area="technical">The dead-plugin icon is original art.</constraint>
<constraint basis="given" area="technical">Scene art: ten existing 2560x1600 images, about 27 MB.</constraint>
<constraint basis="chosen" area="technical">Latest stable desktop Chrome and Firefox.</constraint>
<constraint basis="chosen" area="technical">Smallest window: 1280x800.</constraint>
<constraint basis="chosen" area="technical">Internet required; no offline mode.</constraint>
<constraint basis="chosen" area="technical">No player data, analytics or external services.</constraint>
<constraint basis="chosen" area="technical">No third-party libraries or fonts.</constraint>
<constraint basis="chosen" area="technical">No load-time budget.</constraint>
<constraint basis="given" area="environment">Desktop browser; public.</constraint>
<constraint basis="chosen" area="environment">Static hosting; no server-side code.</constraint>
<constraint basis="chosen" area="environment">Cost ceiling $0; no build step; no deadline.</constraint>
<constraint basis="chosen" area="working">One coding agent: Claude Code.</constraint>
<constraint basis="chosen" area="working">Plan on a higher model; code on a lower one.</constraint>
<constraint basis="chosen" area="working">The user makes all commits; weekday commits and pushes after 6 PM ET.</constraint>
<constraint basis="chosen" area="working">User review at the end of each stage.</constraint>
</constraints>

<assumptions_and_debt>
<assumption status="confirmed">The Audio Booth, Vector Gallery, vault interactions have no fail state, so no hint appears there.</assumption>
<assumption status="confirmed">The Memo Study has no separate optional game; the Server Ward popups serve as both.</assumption>
<assumption status="confirmed">The timeline is visible in the foyer and every room.</assumption>
<assumption status="confirmed">Completed rooms can be revisited and replayed.</assumption>
<assumption status="confirmed">Optional games start only when the player chooses them.</assumption>
<assumption status="confirmed">Starting the techno loop counts as triggering it.</assumption>
<assumption status="confirmed">A room's hint stays available for the rest of the visit once shown.</assumption>
</assumptions_and_debt>

<open_questions>
<question blocks="design">What does each room's hint say?</question>
<question blocks="design">Do Simon says sounds reuse the three soundboard sounds?</question>
<question blocks="design">Are the letter indictments shown as short excerpts, summaries, a link to the original?</question>
<question blocks="design">Art fixes: garbled lettering; Audio Specialist placed under 2015 on the board; Flash-like "f" mark in both vault images; double dots in two file names.</question>
<question blocks="nothing">What can the player do after the verdict?</question>
</open_questions>

<change_log>
<entry version="0.1" date="2026-12-08" r_ids="R-001 to R-039">Initial spec.</entry>
<entry version="0.2" date="2026-12-08" r_ids="R-007">R-007 criterion 2 allows the count to reset at the crash or at "Restart browser". Tier deviation added: no automated tests.</entry>
</change_log>

<gate_report stage="requirements_chat" date="2026-12-08">
<check n="1" result="na">No packet.</check>
<check n="2" result="pass">All 39 have source, matching keyword, criterion.</check>
<check n="3" result="fixed">R-024 stall criterion added; R-037 meter made measurable.</check>
<check n="4" result="pass">Statements are solution-neutral.</check>
<check n="5" result="pass">Five non-goals.</check>
<check n="6" result="na">No packet.</check>
<check n="7" result="pass">All constraints have a basis.</check>
<check n="8" result="pass">R-027 conflict with R-010 resolved.</check>
<check n="9" result="pass">No unconfirmed defaults remain.</check>
<summary>Decided: 39 requirements (34 must, 5 should) covering six clues, vault, verdict, intro, timeline, sound and motion options, three optional games, navigation, room content. Desktop only, static hosting, no libraries. Deferred: three Macromedia nods; hint wording, Simon sounds, letter presentation, art fixes go to design; what follows the verdict stays open.</summary>
</gate_report>

</requirements_spec>
