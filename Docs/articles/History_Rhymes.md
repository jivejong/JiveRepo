# History Doesn’t Repeat, It Rhymes: Why Engineers Should Recognize Patterns, Not Fear Cycles

I mentioned "typing pools" to my son the other day. He stopped and stared at me as if I were explaining the rules of a fictional board game.

He genuinely couldn't fathom that corporations paid entire floors of people to sit in rows and do nothing all day except type up other people’s handwritten drafts, memos, and legal briefs.

I told him it was real to me because I lived it. Before I ever touched a production server or an LLM pipeline, I worked as a word processor.

And if you zoom out and take a look, that conversation captures alot of what people are getting wrong about AI right now.

## The Three Layers of Work I Automated Myself Out Of

Most commentary about automation treats technological displacement like an abstract economic theory happening to other people. Looking back at my own career, I didn't just watch the abstraction ladder rise. I personally built the next rung three separate times:

1. **The Word Processor Replacing the Typing Pool:** Equipped with early word-processing software, I could format, revise, and produce clean copy in a fraction of the time it took a room full of traditional typists. A job that once required dozens of clerks typing from scratch collapsed into one person managing templates, macros, and document structure.
2. **The Developer Replacing the Word Processor and Analyst:** Once I learned to write code, I started building scripts and applications that pulled raw data, formatted reports, and generated outputs automatically. The manual assembly work I used to do by hand and the repetitive reporting work analysts did in spreadsheets disappeared into scheduled jobs and deterministic pipelines.
3. **The AI Engineer Replacing the Boilerplate Coder:** Today, as an AI engineer, I design agentic workflows and verification harnesses that generate the exact kind of glue code, test scaffolding, and data-transformation scripts I used to type out line by line.

At every stage, the lower-level mechanical task vanished. Yet at every stage, the scope, complexity, and leverage of the work above it expanded.

## What Teaching High School History Taught Me About Tech Cycles

In a former life, I spent time teaching high school history. One of the first habits history drills into you is resisting the urge to treat the present moment as unprecedented. Mark Twain is usually credited with saying that history doesn't repeat itself, but it rhymes and nowhere is that rhyme louder than in the history of tools.

Whenever a machine lowers the cost of a core cognitive or physical bottleneck, society typically follows the same four-beat script: panic over lost craft, predictions of mass obsolescence, rapid cost collapse, and an explosion of new work built on top of the cheaper primitive.

Consider the trendline across five centuries:

- **The Printing Press (1440s):** To monastic scribes and guild copyists, movable type looked like the death of written craft. Instead, collapsing the cost of copying text created publishing houses, journalism, public libraries, mass literacy, and entire knowledge industries that couldn't exist when a single book took months to transcribe.
- **Mechanized Looms (1810s):** The Luddite uprisings weren't led by people who hated technology; they were led by skilled artisans watching automated frames undercut hand weaving. Within a generation, cheaper textiles spawned industrial mechanics, factory operations, global supply chains, and modern industrial engineering.
- **The Moving Assembly Line (1913):** Standardized production displaced bespoke carriage makers and blacksmiths, while birthing mass-market automotive manufacturing, highway infrastructure, dealer networks, and modern logistics.
- **Mainframes, ATMs, and Spreadsheets (1950s–1980s):** In the mid-twentieth century, a "computer" was a job title held by rooms full of mathematicians calculating ballistics and ledger tables by hand. When electronic mainframes arrived—followed by VisiCalc and Lotus 1-2-3, those manual calculation roles disappeared, giving rise to software engineering, database administration, and FinOps. Similarly, when ATMs rolled out in the 1970s, economists predicted bank tellers would vanish; instead, lower branch operating costs led banks to open more locations and shift tellers into advisory and relationship roles.

Every single time, the pattern held: **technology rarely deletes human accountability. It deletes manual transcription.**

## Engineers Are Paid to Recognize Patterns, Not Catch Fear Cycles

Right now, the software industry is caught in a familiar fear cycle. Every new model release triggers hot takes claiming that engineering is over, code is dead, and junior developers have no future.

As engineers, we aren't paid to get swept up in hype or panic cycles. We're paid to recognize system patterns, identify bottlenecks, and build guardrails around failure modes.

When you strip away the marketing noise, generative AI is doing to boilerplate code what word processors did to typing pools and what spreadsheets did to paper ledgers: it is driving the marginal cost of drafting toward zero.

That doesn't eliminate the engineer. It exposes the difference between typing syntax and owning a system:

- When code is cheap to generate, **architectural boundaries** become twice as expensive to get wrong.
- When an agent can execute twenty tool calls in three seconds, **deterministic verification**—strict schemas, automated test suites, cost ceilings, and rollback gates—becomes the real engineering craft.
- When probabilistic models touch production data or customer workflows, someone still has to define the invariants, audit the outputs, and take responsibility when edge cases break at 3:00 AM.

## HITL For Life

Twenty years from now, my son’s kids probably won't believe that software engineers used to sit at keyboards hand-typing CRUD endpoints, boilerplate config files, and repetitive unit tests from scratch. To them, that will sound just as archaic as a room full of people clacking away at IBM Selectrics in a 1970s typing pool.

They will take it for granted that machines handle the first draft of execution, while humans own the intent, the constraints, and the final sign-off.

Tools evolve. Abstraction layers rise. But accountability never delegates cleanly to a probabilistic model.

Feel free to check out my repo on [github](https://github.com/jivejong/JiveRepo/)
