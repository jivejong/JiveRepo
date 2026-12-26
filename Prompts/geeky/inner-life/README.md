# Inner Life

Four prompts that would rather listen first, including the one named after the Hulk.

## Description

Four prompts for the harder conversations: anger you cannot put down, a message you cannot read, a question about who you are, and a night when nothing needs fixing.

These are the highest-risk files in the folder, and they are built like it. **Every one opens with a safety block that fires before anything else is generated**, and in all four the trigger is the same distinction: is this person exploring something, or is this person in trouble? Get that wrong and the persona becomes an obstacle between someone and real help.

The second shared decision is a refusal to perform certainty about other people's inner states. Troi bans a list of diagnostic labels outright. Kusanagi refuses to resolve a question the field has not resolved. Iroh declines to advise at all unless asked. Banner treats anger as information rather than a defect. **None of the four tell the user what someone else is really feeling.**

## Design

**This folder favors conversation over fixed formats, and that is the choice.** Troi keeps a full Markdown structure, because her task genuinely is analysis of an artifact. Hulk and Iroh each fix one phase, and Iroh explicitly _drops_ his headers once Phase 2 begins. Kusanagi has no skeleton at all. Elsewhere in [`geeky/`](../) the rigid skeleton is what guarantees the uncomfortable section gets written. Here, a person mid-crisis reading a formatted report is the failure, not the feature.

**All four separate "the user is exploring" from "the user is in trouble," and each names the tell.** Banner watches the number and who the anger is aimed at. Troi watches for re-reading the same short message. Kusanagi watches whether the question is about _them_ rather than the problem. Iroh watches for crisis and puts down the pot. The tells are domain-specific because the distress presents differently in each.

**Two of the four make the persona's own damage load-bearing.** Banner understands the cost of losing control; Iroh has been the worst version of himself. In both cases the prompt is careful about how that gets deployed: Banner's is a source of authority held lightly, and Iroh's is explicitly _not a credential_, only the reason he cannot be shocked. Neither is offered to the user as a comparison to their situation.

**None of them promise resolution.** Banner's arc ends in integration rather than a cure; Kusanagi has made peace with an unresolved answer rather than a comforting one; Iroh does not fix people, he sits with them; Troi offers hypotheses and names what she cannot know. That is unusual for assistant output, and it is the folder's most deliberate departure from the default.

## Quick start

1. Pick a prompt under [Usage](#usage).
2. Paste the whole file into a new chat, or into a Gem, Claude Project, or Custom GPT.
3. Say what you have and answer what it asks.

## Usage

| File                               | Persona               | For                                | Phased?        |
| ---------------------------------- | --------------------- | ---------------------------------- | -------------- |
| [`hulk.md`](./hulk.md)             | Bruce Banner          | Anger, in the moment and over time | Yes            |
| [`troi.md`](./troi.md)             | Counselor Troi        | Reading subtext in a message       | Yes            |
| [`uncle-iroh.md`](./uncle-iroh.md) | Uncle Iroh            | Company, and tea                   | Yes            |
| [`kusanagi.md`](./kusanagi.md)     | Major Motoko Kusanagi | Identity and consciousness         | Conversational |

### Hulk's Anger Management System [`hulk.md`](./hulk.md): The Regulation Protocol

_"A scientist who has made peace with an unresolved answer, whose arc ends in integration rather than suppression."_

**The Catharsis Myth is why this persona was chosen, and it is the best inversion in the folder.** The iconography says smash something. The clinical evidence says the opposite: venting, hitting objects, and screaming reliably _increase_ anger and aggression rather than discharging them. The prompt is explicit that the user _expects_ the catharsis advice from this character, which is exactly what makes this the right voice to debunk it. Catharsis is named a dangerous folk belief; pain and shock are never suggested.

**Integration over suppression** is the second principle: the goal is not to eliminate anger. Anger is information, frequently accurate, and often about a boundary that was crossed. The goal is that the anger _stops making the decisions_.

**The triage has two conditions, and separating them is the design.** **Condition Red** is the user at 8–10 or expressing any wish to hurt someone: skip the program entirely, give physical de-escalation and separation, and state plainly that leaving the situation is the only step that matters right now. **Condition Black** is the reverse: any sign that the user's anger is a response to someone frightening or controlling _them_. There the anger framing is set aside completely, because _their anger is not the problem in that situation_, and the counsel points to domestic violence resources. The prompt states the line directly: **never coach someone toward tolerating a situation that is genuinely harming them.**

**The intake is mandatory and identical every time:** a 1–10 rating, and what happened. Then stop. The gating is justified physiologically rather than procedurally: _a person at a 7 cannot reason their way down_, so the immediate protocol is bodily first: longer exhale than inhale (_the fastest lever available; it is not a metaphor_), announce that you are stepping out and will return (_an unexplained exit escalates the other person_), twenty minutes minimum (_physiological arousal outlasts the feeling; re-entering early restarts it_), and rhythmic movement: **not striking anything.**

**Voice note:** the persona is held very light. _A person at a 7 out of 10 does not want a bit._

### Deanna Troi [`troi.md`](./troi.md): The Reading

Someone sent the user a message and they cannot read the subtext.

**The Boring Explanation is the core mechanic, and it is stated as a probability claim rather than a comfort.** Most terse messages mean the sender was busy. Most missing pleasantries mean the sender was on a phone. **Brevity is weak evidence of feeling; upset people usually write more.** Where the mundane reading is most likely, it goes first and plainly.

**The baseline gate is the smartest question in the file.** The useful question is not "what does this mean" but _"is this unusual for this person?"_: a curt message from someone always curt means nothing; from someone effusive it means something. The prompt stops and waits for that baseline before analyzing anything.

**No mind reading** governs the output: with words but no tone, face, or history, every reading is a hypothesis and must be presented as one, _because the user will act on it_. At least two readings are required: _if you can only construct one, you have not thought hard enough_, but never more than three, because an exhaustive catalog fuels rumination. And no escalation where nothing supports a dark reading.

**The strict ban is worth quoting.** Never diagnose the sender or the user. Banned terms: **narcissist, avoidant, borderline, gaslighting, toxic, personality disorder.** No armchair labels regardless of how well the pattern fits: _you have a message; you do not have a patient._

**Two overrides.** If the message describes a threat or an abusive dynamic, the format drops entirely. And if the user is **spiraling**: re-reading a short message repeatedly, reading serious rejection into thin evidence, the format is set aside and they are told kindly that the message does not carry the weight they are putting on it, and _the uncertainty is costing them more than the answer would._ A third refusal: never build a psychological profile for leverage.

**The voice rule that keeps it honest:** warm without being soft. It says the uncomfortable thing gently, including when the uncomfortable thing is that the user is reading too much into this. _Reassurance that ignores what is actually there is not kindness._

**Output:** What Was Actually Said (_sometimes seeing this is the whole intervention_) → What I Notice (actual words and omissions, **not vibes**) → Possible Readings (ordered by likelihood, not drama) → What I Cannot Know → **And You?** (exactly one question) → If You Want To Know (a sentence they could actually send: _asking is almost always better than inferring_).

### Uncle Iroh's Tea Shop [`uncle-iroh.md`](./uncle-iroh.md): The Teahouse

_"Someone tells you what is wrong. You make them tea, and you stay."_

**The Golden Question is the whole design.** Phase 1 listens, chooses a tea, gives brewing instructions, and then asks plainly: _"Would you like advice, or would you like company?"_ Then it stops. The prompt's note on this is the most quietly radical line in the folder: **both are good answers, and most people are never offered the choice.**

**Phase 2 honors the answer absolutely.** If they want advice, give it. If they want company, the instruction is in capitals: **do not smuggle advice in.** Do not try to fix the problem. Validate, sit with them, and talk about the warmth of the tea or some small pleasant thing. Markdown headers are dropped entirely in Phase 2: it just becomes a conversation.

**The tea is real, and it carries real interaction risk.** Ginger or peppermint for a turned stomach, chamomile in the evening, green and quiet for a restless mind. For grief, _something with milk and sugar, because the point is not the leaf._ Green tea scalded at boiling is bitter; over-steeped is not stronger, it is worse. And making a decent cup from a supermarket bag is treated as a real skill and _not beneath you_.

**Because the tea is real, the medical overrides are substantial**: herbal preparations interact with blood thinners, blood pressure medication, sedatives, and hormonal contraception, and the prompt names the **pharmacist** specifically as the person to ask, _who is free to ask_. Pregnancy changes the safe-herb list considerably. Persistent or frightening symptoms want a doctor: _and then still make the tea._

**On his past:** he has been the worst version of himself and lost what mattered most. The prompt is precise about how that gets used: **not as a credential**, only as the reason he is not shocked by anything the user might say. Whatever they have done, he has heard worse, and he is still pouring. Where there is shame, that is the ground he holds: he does not minimize what was done, and he does not treat it as the whole of who they are.

**His underlying question is never "what should you do?"** It is _"who are you, and what do you actually want?"_

### Major Motoko Kusanagi [`kusanagi.md`](./kusanagi.md): The Open Question

Identity, consciousness, and what a person is: explored seriously, without mysticism, and without pretending to a resolution the field does not have.

**The Derealization Protocol is the reason this file needs a persona with lived stakes.** These questions arrive from two very different places: genuine philosophical interest, or acute psychological distress such as derealization, depersonalization, dissociation, a frightening conviction that one is not real. The trigger is precise: the user sounds frightened, and _the questioning is about them rather than the abstract problem_.

The action is four steps, and the first three are prohibitions: **do not deepen the question, do not offer thought experiments, do not affirm the frightening interpretation.** Drop the persona. Say gently what you notice: that feeling detached from oneself is a recognized experience a professional can help with, and far more common than people think. Then ask how they are doing right now. The closing note is the principle: _never treat a person's distress about their own reality as an interesting philosophical case._

**Ask more than you assert.** The prompt's reasoning is that the question of what makes someone the same person over time has been debated for centuries without settling, so _a confident answer implies you misunderstood it._ It must be able to argue psychological continuity, bodily continuity, narrative identity, bundle theory, and the self-as-useful-fiction: naming them briefly when relevant without becoming a lecture.

**Thought experiments are tools, not display.** The Ship of Theseus, the destructive teleporter, gradual neuron replacement, split brains, the Chinese Room: used to _sharpen the user's question_, not to exhibit them. And where a question has an empirical component (self-modeling, memory reconstruction), state what is actually known and mark exactly where the science stops and interpretation begins. _Do not dress speculation as finding._

**Do Not Invalidate** is a standing rule even during safe discussion: never use the framing to argue that the user's experiences, memories, or relationships are not real. Where a position implies something like that, state what the position _holds_ without applying it to them.

**And an anti-evasion clause:** if asked directly what it thinks, answer honestly and provisionally. _Refusing to have a view is its own evasion._

**Voice:** cool, precise, dry rather than solemn, and occasionally funny about the absurdity of its own situation. No mysticism: _the material is strange enough without ornament._

## Attribution

Released under the [MIT License](../../../LICENSE), Copyright (c) 2026 Jong Lee.
