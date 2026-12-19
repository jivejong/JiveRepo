# Rediscovery #7: "Micro-Agents" Are the Unix Philosophy, With a Catch

**The buzzword:** composable micro-agent architectures.

If you watch enough AI demos, you eventually witness the birth of the God Agent. It starts innocently with one assistant that triages customer tickets. Then it gets a tool to search the docs, a tool to query billing, and tools to draft emails, update Jira, run SQL, and summarize Slack, all stuffed into one enormous system prompt.

For a few days it's impressive. Then the prompt turns to spaghetti. A new billing instruction quietly breaks how it formats Jira tickets. Tool definitions bloat the context, latency climbs, costs creep, and the agent starts picking the wrong tool because thirty-odd overlapping descriptions sound alike.

So the team breaks it into small, single-purpose agents that pass clean JSON to each other, and announces on LinkedIn that they've invented "composable micro-agent architectures." They did something sensible. They didn't invent it.

**The old ideas.** Edsger Dijkstra named _separation of concerns_ in 1974: study one aspect of a problem at a time. Then in 1978, in the foreword to the Unix issue of the _Bell System Technical Journal_, Doug McIlroy, with E. N. Pinson and B. A. Tague, set down the maxims. Make each program do one thing well, and to do a new job, build afresh instead of complicating old programs with new features. Expect the output of every program to become the input to another, as yet unknown, program.

The tidy three-line version everyone quotes, including "write programs to handle text streams," is a later summary that Peter Salus recorded in his 1994 history of Unix. The deeper point came from Kernighan and Pike in 1984: the power of the system comes more from the relationships among programs than from the programs themselves. The lesson is the seams between the parts.

**Same failure modes.** Hand one model dozens of tools and a dozen competing goals, and tool selection gets worse as the toolbox grows. Narrowing the scope is often a cheaper fix than a bigger model. Debugging a monolith is also miserable: when a mega-agent gives a bad answer, you can't tell whether retrieval, classification, formatting, or reasoning failed. Small steps let you inspect input and output at every boundary, and they cut the hidden coupling where fixing one sentence in a giant prompt breaks something unrelated.

**What changes with agents.** Three things separate this from the Unix original.

First, Unix tools were deterministic, so chaining them preserved reliability. Chain probabilistic stages and the errors multiply. Five steps that are each 95% reliable, with independent errors, finish correctly about 77% of the time. Extra stages are never free.

Second, a pipe carried data. An agent handoff carries language, and language can carry instructions. One stage's output becomes the next stage's input, which makes every handoff a path for prompt injection, as in #6. Treat each boundary as untrusted input.

Third, #4 warned about sprawl, and this episode praises small agents. The reconciliation is the pipe. Unix composed through one narrow interface. Sprawl is many agents with shared state and free-form chatter. Keep the first, avoid the second.

**Four rules:**

- Prefer deterministic code to an agent wherever you can. If a step can be ten lines of Python, SQL, or a regex, write that. Save the model for the parts that genuinely require judgment about ambiguity.
- Give each agent one job and only the tools for that job. A step that classifies intent needs no database credentials or Slack tool, which is least privilege (#6) working alongside the Unix philosophy.
- Use strict interfaces between steps. Pass schema-validated structured output and validate it at every boundary, so bad output fails immediately instead of poisoning the next step. That's where Design by Contract comes in next.
- Split along natural fault boundaries. Twelve tiny agents for a simple task add latency and coordination cost. Cut where the work naturally separates, not where the diagram looks tidy.

**Try this week:** Take your longest system prompt and highlight every distinct job it does. Count them. Then ask of each one whether it needs a model at all.

Small, sharp tools beat one confused monolith, provided the seams between them are strict. That's why `grep`, `awk`, and `sort` have outlived fifty years of frameworks.
