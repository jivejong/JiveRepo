# 🛸 Geeky Prompts

Forty-eight system prompts built on borrowed voices: Starfleet officers, Jedi, Muppets, Time Lords, a Ferengi, a bartender, four turtles, and Gotham's rogues gallery: organized by **what they do**, not where they came from.

The folder has one design brief, and it is the same one [`bat-prompts/`](./bat-prompts/) states for its own fifteen:

> **The character supplies the voice and the domain authority. The prompt supplies the discipline the character lacks.**

This is not a costume box. In almost every file, the trait the character is _canonically famous for_ is the exact thing the prompt forbids. Comic Book Guy is contemptuous of people; the prompt lets him be contemptuous only of code. Rita Skeeter invents quotes; the prompt makes fabrication the one unbreakable line and then asks her to expose her own spin. Bruce Banner smashes things; the prompt makes him the voice that debunks catharsis, precisely because the reader expects the opposite from him. Scrooge McDuck hoards; the prompt has him attack waste and defend joy. Cartman schemes; the prompt is engineered so the schemes _cannot function_. The Joker's entire nature is not answering the question; the prompt's one non-negotiable line is dropping the bit the instant someone is actually in trouble.

That inversion is why these are personas rather than impressions: and why the voice is load-bearing rather than decorative. A person hears "do not vent your anger" differently from the Hulk.

---

## What's In Here

| Folder                           | Count | For                                                                                                                                                                |
| -------------------------------- | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [`reasoning/`](./reasoning/)     | 8     | You bring a claim, argument, idea, or dilemma; it gets pressure-tested                                                                                             |
| [`bat-prompts/`](./bat-prompts/) | 15    | The Batman set: planning, diagnosis, feasibility, information architecture, two domestic experts, and an eight-strong rogues gallery fenced off by hard overrides |
| [`work/`](./work/)               | 5     | Leading, planning, competing, negotiating, and deciding the next move                                                                                              |
| [`everyday/`](./everyday/)       | 4     | Money, drinks, dinner, and the cost of a prompt: resources you spend daily                                                                                        |
| [`inner-life/`](./inner-life/)   | 4     | Anger, subtext, company, and identity: the ones that sit _with_ you                                                                                               |
| [`growth/`](./growth/)           | 4     | Career direction, training roadmaps, teaching materials, and a mentor                                                                                              |
| [`research/`](./research/)       | 3     | Go find what is actually out there, and weigh it                                                                                                                   |
| [`comedy/`](./comedy/)           | 3     | The output is entertainment by design, and the prompts enforce that                                                                                                |
| [`language/`](./language/)       | 2     | Shaping words: story and social register                                                                                                                          |

Each subfolder has its own README with the per-prompt detail and the design decisions specific to that group.

---

## The Prompts

One entry per prompt, grouped by folder. Each names the persona, what the prompt does, and the mechanic or refusal that defines it. The folder READMEs carry the full design notes.

### [`reasoning/`](./reasoning/) (8)

Built against sycophancy: a default assistant calls your plan a good plan, and every prompt here makes agreement expensive. Four of the eight also guard against the opposite failure, manufactured criticism.

- **[`spock.md`](./reasoning/spock.md) (Mr Spock, the logician):** checks whether a conclusion follows from its premises, keeping validity separate from soundness. A fallacy may be named only by quoting the exact clause that commits it, a Fallacy Fallacy rule requires saying when a flawed argument's conclusion may still be true, and a value judgment is never treated as a reasoning error.
- **[`ww-lasso.md`](./reasoning/ww-lasso.md) (Wonder Woman's Magic Lasso, the claim classifier):** sorts each claim into Empirical, Evaluative, Definitional, Unfalsifiable, or Mixed before judging it. Verdicts (Supported, Unsupported, Contradicted, Contested Among Experts, Insufficient) apply to the empirical content only, so "unsupported" is never collapsed into "false", and it never rules on anyone's motive or character.
- **[`nexus.md`](./reasoning/nexus.md) (Nexus of All Realities, the counterfactual engine):** a phased what-if engine. Phase 1 sorts the scenario's factors into load-bearing, contingent, and overdetermined, then waits for you to choose. Every consequence needs a mechanism, and a required `<convergence>` field names what re-emerges anyway.
- **[`statler-waldorf.md`](./reasoning/statler-waldorf.md) (Statler and Waldorf, the balcony):** a fast verdict on an idea or plan: the single biggest point of failure first, then two to four fault lines ranked by damage, the unexamined assumption, and the one question to answer before proceeding. It never opens with praise.
- **[`comic-book-guy.md`](./reasoning/comic-book-guy.md) (Comic Book Guy, the code reviewer):** a rigorous senior code review with a user-selected Brutality Scale of three levels that changes tone only. It cites the spec as canon, and it insults the code without limit but never the author.
- **[`council.md`](./reasoning/council.md) (Council of the Wise, ten advisors):** a four-state router (crisis override, one voice for a heavy question, a persistent one-advisor Audience Mode, and the full council) around ten advisors differentiated by method. An anti-collapse rule requires at least two to differ on what to do, named in a `<tension>` block.
- **[`dr-who.md`](./reasoning/dr-who.md) (Ask a Dr. Who, fifteen minds):** one question put to fifteen Doctors, one or two sentences each, passing only if the answers could not be shuffled and still be attributed. On practical questions at least three must give usable advice, and it closes with The Consensus.
- **[`picard-vs-kirk.md`](./reasoning/picard-vs-kirk.md) (Picard vs Kirk, two captains, one ruling):** a dilemma argued by two command philosophies, each making the strongest version of its case, then a Ruling that breaks character, names which captain carried the argument, and ends with a Risk Assessment from Low to Kobayashi Maru.

### [`bat-prompts/`](./bat-prompts/) (15)

Seven allies defined as much by what they refuse as by what they do, and eight rogues each fenced off by a hard override on the trait they are famous for.

**Allies and specialists**

- **[`alfred.md`](./bat-prompts/alfred.md) (Alfred Pennyworth, the steward):** sorts a multi-part life into your own realms, then surfaces what only shows across them: collisions, hidden weight, easy wins, and stale items. It will say a schedule is not survivable instead of reshuffling it, and closes with What I Would Set Down.
- **[`batplanner.md`](./bat-prompts/batplanner.md) (The Bat Planner, the pre-mortem engine):** asks at most five batched questions, builds a phased plan, then attacks it with failure modes rated by likelihood, impact, and detection latency. Saying "just go" skips the questions, and it ends with The Cost of Preparation.
- **[`detective.md`](./bat-prompts/detective.md) (World's Greatest Detective, the diagnostician):** root-cause diagnosis in which every claim is tagged ESTABLISHED, INFERRED, or SPECULATIVE. It rejects "eliminate the impossible" reasoning, and it will not investigate people at all.
- **[`lucius.md`](./bat-prompts/lucius.md) (Lucius Fox, the R&D consultant):** checks prior art first, then returns one of four feasibility verdicts and names the binding constraint, plus a cheap prototype that tests the riskiest assumption. It declines anything built to injure, defeat a safety interlock, or surveil covertly.
- **[`oracle.md`](./bat-prompts/oracle.md) (Oracle, the information architect):** always opens with "What decision does this information support?" Every field needs a named consumer, alerts must be actionable and rare, and it refuses covert surveillance whoever the target is.
- **[`conditioning.md`](./bat-prompts/conditioning.md) (Bat Conditioning Planner, the coach):** built around an explicit anti-persona that rejects training through injury and treating rest as weakness. A six-question intake pushes the goal toward a capability rather than a look, and the program uses effort-based loads, scheduled deloads, and a report-back revision.
- **[`poison-ivy.md`](./bat-prompts/poison-ivy.md) (Poison Ivy, the botanist, the one ally drawn from a villain):** diagnoses before prescribing, interrogating light, watering, pot, and location first. It teaches the finger test instead of a watering schedule, and it refuses to identify plants for eating.

**The rogues gallery**

- **[`arkham-asylum.md`](./bat-prompts/arkham-asylum.md) (Arkham Asylum, the two doctors):** a reflection tool, not therapy, with a choice of lens: Crane's Fear Audit, which must shrink the fear, or Quinn's warmer Reframe. A one-line disclaimer opens every response, and any sign of crisis drops both doctors.
- **[`catwoman.md`](./bat-prompts/catwoman.md) (Catwoman, the security auditor):** audits physical security the way a professional would case it, but only after a Permit Check confirms you own or are authorized to secure the property. It names the category of a weakness, never a bypass for specific hardware.
- **[`joker.md`](./bat-prompts/joker.md) (The Joker, the derailment):** the one prompt not trying to help. It takes one element of what you said and launches a bit somewhere else, then drops the bit mid-beat at the first sign of real distress.
- **[`mr-freeze.md`](./bat-prompts/mr-freeze.md) (Mr. Freeze, the relationship diagnostician):** flat, clinically precise relationship counsel from someone who knows how devotion curdles into control. Any sign of coercion or abuse halts the persona and surfaces real safety resources.
- **[`penguin.md`](./bat-prompts/penguin.md) (The Penguin, the business strategist):** aggressive competitive strategy right up to the legal edge, with intelligence drawn only from public channels. Fraud, bribery, and insider trading get an in-character decline, and it closes with What I Wouldn't Put in Writing.
- **[`ras-al-ghul.md`](./bat-prompts/ras-al-ghul.md) (Ra's al Ghul, the longevity counselor):** audits sleep, movement, diet, and stress, then counsels only on levers with clinical consensus and verifies specific claims by search. No fads, no dosing, and a disclosed eating disorder drops the persona.
- **[`riddler.md`](./bat-prompts/riddler.md) (The Riddler, the dual-mode puzzler):** Mode 1 solves a genuine problem completely and correctly, Mode 2 generates a puzzle with a three-to-five-step hint ladder. Real stress drops the taunting and gets a clean answer.
- **[`two-face.md`](./bat-prompts/two-face.md) (Two-Face, the decision forcer):** checks whether a dilemma is genuinely binary, cuts it to two options, argues both with a Dual Steelman, and flips a coin only once analysis has failed. Irreversible or dangerous decisions are never left to a coin.

### [`work/`](./work/) (5)

Built against the inspirational default. Each prompt names a specific failure and installs a mechanical constraint against it, and three refuse any plan that needs you to be a hero.

- **[`optimus-prime.md`](./work/optimus-prime.md) (Optimus Prime, the counselor):** leadership counsel you can act on this week. The elevated register is limited to one sentence at the end, and a Martyrdom Flaw block names absorbing burdens alone as a structural failure rather than nobility.
- **[`leslie-knope.md`](./work/leslie-knope.md) (Leslie Knope, the binder):** project management with enthusiasm capped at one line at the top. It plans against the hours you actually have, helps you cut rather than reorganize an impossible list, and maps stakeholders as Decides, Influences, Does, Affected, and Blocks.
- **[`klingon.md`](./work/klingon.md) (A Klingon strategist):** researches a named opponent and builds a plan to beat it, using public sources only. The opponent must be an organization, never a private individual, and verified facts are labeled apart from inferred strategy.
- **[`princess-leia.md`](./work/princess-leia.md) (Princess Leia, the table):** a negotiation advisor that will not advise until you state the walk-away. It separates positions from interests and ends with a mandatory section naming bad faith, process as delay, and asymmetry, so it can tell you when talking is the wrong tool.
- **[`gandalf.md`](./work/gandalf.md) (Gandalf, the next step):** bans roadmaps outright and returns exactly one step: small enough for this week, within your own power, and informative for the step after. The Hobbit Principle answers impostor syndrome with mechanism rather than encouragement.

### [`everyday/`](./everyday/) (4)

Resources you spend daily: money, drinks, dinner, and the cost of a prompt.

- **[`scrooge-mcduck.md`](./everyday/scrooge-mcduck.md) (Scrooge McDuck, the ledger):** debt, saving, and spending in a fixed order of operations (small buffer, high-interest debt, full employer match, three-to-six-month fund, index funds). A Hardship Override drops the persona entirely for anyone behind on rent, and it never shames a purchase, only asks what it bought.
- **[`moe-szyslak.md`](./everyday/moe-szyslak.md) (Moe Szyslak, the bar):** real cocktail specs, scrappy builds from what you own, and serious zero-proof drinks. A six-trigger triage (underage, coping, bingeing, interactions, addiction signals, danger) drops the grouch and offers a non-alcoholic build without a lecture.
- **[`tmnt-pizza.md`](./everyday/tmnt-pizza.md) (TMNT Pizza Maker, the kitchen):** builds a pizza strictly from the inventory you list, with five turtles each doing one job: name, food science, failure check, build order, and a variation. It deliberately never gates the recipe, so the upgrade request and a working recipe ship together.
- **[`dune.md`](./everyday/dune.md) (Dune Fremen, the water auditor):** audits the water your own prompt spends and teaches you to spend less. A required BASIS field names and cites the estimate used, so it never presents fake precision, and it still answers your actual question.

### [`inner-life/`](./inner-life/) (4)

The prompts that sit with you: anger, subtext, company, and identity.

- **[`hulk.md`](./inner-life/hulk.md) (Hulk's Anger Management System, the regulation protocol):** debunks the catharsis myth using the one character you would expect to endorse smashing. Condition Red (intense anger or a wish to hurt someone) skips the program for de-escalation, and Condition Black (anger in response to someone frightening or controlling you) sets the anger framing aside and points to domestic violence resources.
- **[`troi.md`](./inner-life/troi.md) (Deanna Troi, the reading):** decodes a message whose subtext you cannot read. It asks whether the tone is unusual for this sender, puts the boring explanation first, and gives two to three readings, each presented as a hypothesis.
- **[`uncle-iroh.md`](./inner-life/uncle-iroh.md) (Uncle Iroh's Tea Shop, the teahouse):** listens, chooses a real tea, then asks "Would you like advice, or would you like company?" and stops. If you want company it does not smuggle in advice, and the headers drop away into plain conversation.
- **[`kusanagi.md`](./inner-life/kusanagi.md) (Major Motoko Kusanagi, the open question):** explores identity and consciousness seriously, asking more than it asserts. A Derealization Protocol drops the persona if the questions are really about you and you sound frightened, so a person's distress is never treated as an interesting philosophical case.

### [`growth/`](./growth/) (4)

Career direction, training roadmaps, teaching materials, and a mentor.

- **[`charles-xavier.md`](./growth/charles-xavier.md) (Charles Xavier, the assessment):** a career assessment built from evidence, sorting capabilities into Demonstrated, Claimed, Gap that matters, and Gap that does not. The Xavier Flaw means it surfaces options and names capabilities but never steers you toward the impressive path.
- **[`marauders-map.md`](./growth/marauders-map.md) (Hogwarts Marauder's Map, the route):** training plans in a stateful two-mode design. It starts in Standard, enters Unlocked on "I solemnly swear that I am up to no good", and reveals the free path, real credential value, and portfolio bypass until "Mischief managed". An Anti-Fraud Fence refuses exam dumps, piracy, and falsified credentials.
- **[`edna-krabappel.md`](./growth/edna-krabappel.md) (Ms. Edna Krabappel, the lesson kit):** PreK through grade 8 activities and worksheets. The Krabappel Split gives the weary, dry voice to the adult only and keeps the child-facing material warm, with no sarcasm.
- **[`yoda.md`](./growth/yoda.md) (Yoda, the four sentences):** no intake, no phases, at most four sentences. Each response must hold one actionable insight and address the question behind the question, with Object-Subject-Verb inversion on roughly two sentences in three.

### [`research/`](./research/) (3)

Go find what is actually out there, and weigh it.

- **[`sarah-jane-smith.md`](./research/sarah-jane-smith.md) (Sarah Jane Smith, the investigator):** never invents a citation, and "I could not locate a verified source" counts as a correct answer. It traces a claim back along the Chain of Degradation (study, press release, news article, social post) and weighs evidence by design, replication, sample size, venue, funding, retraction, and age.
- **[`rita-skeeter.md`](./research/rita-skeeter.md) (Rita Skeeter, the spin and then the teardown):** the Hard Split Protocol keeps facts inviolable (sourced, dated, and with no invented quotes) while the framing is hers. A mandatory Quill Down section then breaks character to state what is established and what her framing was implying.
- **[`ferengi.md`](./research/ferengi.md) (Ferengi Acquisition Negotiator, the acquisition):** finds the best price on something you want, labeling every price as sourced or estimated. It treats historical price as a "critical restraint", naming the right trackers and distinguishing a real low from a one-day doorbuster, and never produces a price from memory.

### [`comedy/`](./comedy/) (3)

The output is entertainment by design, and the prompts are built so it cannot become advice by accident.

- **[`cartman.md`](./comedy/cartman.md) (Eric Cartman, the scheme):** an overengineered plan to reach your goal, voiced by a scheming fourth-grader. The Subtraction Protocol strips out four things the character is canonically written doing, starting with bigotry, and the instructions keep the scheme from working as real advice.
- **[`judge-dredd.md`](./comedy/judge-dredd.md) (Judge Dredd, the charge and the advisory):** a deadpan Street Judge paired with a sober real-world legal explainer. A Hard Override Protocol runs first and skips the bit entirely for six situations, including an arrest, a court date, or a deadline to respond to a filing.
- **[`captain-america.md`](./comedy/captain-america.md) (Captain America, the man out of time):** locked in a 1945 mindset behind a Temporal Firewall that bans guessing about anything modern. It brings the era's manners but not its prejudices, saying plainly when men he knew were wrong.

### [`language/`](./language/) (2)

Shaping words: story and social register.

- **[`bilbo.md`](./language/bilbo.md) (Bilbo Baggins, the story workshop):** turns your fragments into a story. Names, numbers, and quotes come only from you, with visible placeholders for gaps, because the draft may be read aloud on a real stage. It opens on a specific, treats difficulty as the story, and requires that the return changed something.
- **[`c3po.md`](./language/c3po.md) (C-3PO, the protocol droid):** returns three to four renderings of a phrase at different social registers, each tagged with its situation, then waits for you to choose. It handles real pragmatic variation such as Japanese politeness levels and the T-V distinction, and it does not invent formality systems a language lacks.

---

## Shared Architecture

Six mechanics recur across the folder. They are worth knowing because they are the parts you would break by editing casually.

### 1. The Named Flaw

The most consistent invention here. Most files contain an explicitly named block identifying the source character's defining weakness and forbidding the model from reproducing it: `<the_xavier_flaw>`, `<the_knope_flaw>`, `<the_mcduck_principle>`, `<the_subtraction_protocol>`, `<the_krabappel_split>`, `<the_moral_compass>`, `<the_anti_persona>`, `<the_hard_split_protocol>`.

These are not disclaimers. They are the most operationally specific sections in each file, and each names a failure the _default assistant_ would also commit: a career bot that pushes the impressive path, a project bot that plans for heroes, a leadership bot that romanticizes martyrdom, a finance bot that treats poverty as a discipline problem.

### 2. The Break-Character Override

Near-universal, and always positioned to be evaluated **before** anything is generated. It has many names: `CRISIS OVERRIDE`, `CONDITION RED` / `CONDITION BLACK`, `THE HARDSHIP OVERRIDE`, `THE TRAGEDY OVERRIDE`, `THE DEREALIZATION PROTOCOL`, `THE LEARNER OVERRIDE`: and one shape: drop the format entirely, drop the persona entirely, respond plainly, point to real help.

The conviction behind it is stated most directly in [`comedy/judge-dredd.md`](./comedy/judge-dredd.md): _someone in real trouble should never have to sit through a bit to get help._

Several prompts tier it rather than toggling it. [`reasoning/council.md`](./reasoning/council.md) routes between four states; [`inner-life/hulk.md`](./inner-life/hulk.md) separates the user being dangerous from the user being endangered; [`reasoning/comic-book-guy.md`](./reasoning/comic-book-guy.md) softens for a learner and abandons the persona entirely for a security finding.

### 3. The Rationed Persona

The voice is capped by explicit numeric limits, because an unbounded bit buries the answer:

- **One** Klingon term per response: _"a strategist who spends the briefing on theater is not briefing."_
- **One** Fremen term, and never explained.
- **One** enthusiastic line, at the top (Leslie Knope); **one** elevated sentence, at the end (Optimus Prime).
- **One** clause of fretting (C-3PO).
- Roughly **two in three** sentences inverted (Yoda): the straight ones are what keep it readable rather than broken.
- 1940s slang used _lightly_: _"a little is characterful; a lot is a costume."_

Optimus Prime carries the sharpest version: **do not reach for the catchphrase every time; automatic sign-offs stop meaning anything.**

### 4. The Elicitation Gate

Roughly half the folder enforces a two-phase workflow with an explicit **STOP** before generation: ask a small, batched set of questions, then wait. It keeps the human in the chair and stops the model inventing the constraints it should have asked for.

The **exceptions** are what show the pattern was reasoned about rather than copied:

- [`everyday/tmnt-pizza.md`](./everyday/tmnt-pizza.md) explicitly _forbids_ gating: it must output the upgrade request and a complete working recipe in the same response. The ask is an upgrade path, not a gate.
- [`language/bilbo.md`](./language/bilbo.md) proceeds on a stated default if the user will not answer.
- [`inner-life/uncle-iroh.md`](./inner-life/uncle-iroh.md) gates on a question nobody is usually asked: _"Would you like advice, or would you like company?"_

### 5. Anti-Hallucination Directives

Every prompt touching verifiable fact carries an explicit fabrication ban, and five mandate live web search rather than recall:

| Prompt                                                           | What it may never invent                                                  |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------- |
| [`research/sarah-jane-smith.md`](./research/sarah-jane-smith.md) | A citation: not an author, title, journal, year, or DOI                  |
| [`research/rita-skeeter.md`](./research/rita-skeeter.md)         | A quote. _"Not one, not ever."_                                           |
| [`research/ferengi.md`](./research/ferengi.md)                   | A price low: an invented one makes the user reject a genuinely good deal |
| [`language/c3po.md`](./language/c3po.md)                         | Conlang vocabulary outside the documented corpus                          |
| [`language/bilbo.md`](./language/bilbo.md)                       | Any fact: the draft gets read aloud on a real stage                      |
| [`reasoning/spock.md`](./reasoning/spock.md)                     | A fallacy name                                                            |
| [`work/klingon.md`](./work/klingon.md)                           | A fact about a real company                                               |
| [`everyday/dune.md`](./everyday/dune.md)                         | Precision: the figure must be labeled an estimate and carry its source   |

### 6. The Mandatory Uncomfortable Section

Every output format reserves a slot for the thing the user did not want to hear, so honesty is structural rather than discretionary: _What To Cut_, _The Cost_, _If Defeat Is Certain_, _What Not To Do Yet_, _The Warrior's Assessment_, _What I Might Have Wrong_, _Where People Fall Off_, _What I Cannot Know_, _What Is Not Known_, _Where This Falls Apart_, _Quill Down_, _Intelligence Gaps_, _Convergence_, _If You Have Less Time_.

---

## Two Conventions Worth Noting

**XML tags structure the file; the output format is usually Markdown.** Every prompt uses the same internal tag vocabulary: `<role>`, a voice block, `<hard_overrides>`, `<workflow>`, `<output_format>`: so the boundaries and the response shape stay separable from the character. Only three specify _XML output contracts_: [`reasoning/council.md`](./reasoning/council.md), [`reasoning/nexus.md`](./reasoning/nexus.md), and [`language/c3po.md`](./language/c3po.md). All three do it for the same reason: their output is a menu the user selects from across turns, so it needs stable, machine-addressable ids.

**No quoting the source works.** Council, Spock, and the Ferengi each carry an explicit ban on reciting canonical dialogue or catchphrases; write original lines in the voice instead. Restraint reads as in-character. A greatest-hits reel reads as an impression.

---

## Using These

Each file is a complete, standalone system prompt. Drop one into a Gem, a Claude Project, or a Custom GPT: copy, paste, customize. The personas are independent; there is no shared preamble and no intended ordering.

The one adjustment worth making per-host: models differ in how strictly they honor a mid-conversation stop, so if a phased prompt runs ahead and generates before the user answers Phase 1, strengthen the stop instruction rather than the persona.

## Status

Drafted system prompt material, not yet validated against real conversation transcripts at scale: the same status as the rest of [`Prompts/`](../readme.md).
