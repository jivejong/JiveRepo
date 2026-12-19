# Rediscovery #4: "Agent Sprawl" Is a Broken Span of Control

**The buzzword:** agent sprawl, also sold as "multi-agent orchestration complexity."

Picture the demo slide: _"We deployed 40 autonomous agents in an afternoon."_ Everyone claps. Nobody asks who is supervising all forty.

Then comes the familiar sequel. Outputs drift quietly. Two agents contradict each other in a shared database. Someone spends a morning in execution logs hunting for the agent behind a strange retry loop. Eventually leadership pulls the plug on half the fleet because the automation created more babysitting than it removed.

Management theory named this problem nearly a century ago.

**The old idea.** Span of control is the number of subordinates one manager can effectively oversee. A British general, Sir Ian Hamilton, is credited with first bringing the principle to public attention. In 1933, V.A. Graicunas put numbers on it in _Relationship in Organization_. He counted three kinds of relationships a supervisor has to track: the supervisor with each individual, the supervisor with every combination of individuals, and the individuals with each other.

His count is brutal. With two subordinates there are 6 relationships. With five there are 100, and with ten there are 5,210. Going from two reports to ten multiplies the supervision burden by roughly 870, not by five.

The exponential growth doesn't come from the subordinates chatting with each other, which grows only with the square of the headcount. It comes from the supervisor having to reason about every combination of them. That distinction becomes the design lever below.

One caveat: the formula counts _possible_ relationships, not the ones that matter. Treat it as the shape of the problem, not a law. Real spans depend heavily on the work. Supervisors of standardized, repetitive tasks can manage far more people than supervisors of ambiguous, high-judgment ones.

**Same failure modes.** A new agent takes ten seconds and pennies to spin up, while watching its edge cases, prompt drift, and tool failures still costs scarce human attention. Interactions also multiply failure modes. One agent has one input and output surface. Ten agents passing state and triggering each other's workflows create hidden paths, where a small hallucination in Agent 2 quietly corrupts Agent 7 three steps later. Wide spans only work for standardized work. If the task is narrow and deterministic, go wide. If it's ambiguous and high-stakes, keep the span tight.

**What changes with agents.** Three things make this problem both worse and more fixable than the human version.

First, you can design the topology. A manager can't forbid their reports from talking to each other. You can. If agents share no state and communicate only through a defined interface, the cross-relations and group combinations collapse, and the supervision burden grows closer to linearly. Sprawl is what you get when you don't design it.

Second, the middle manager is also probabilistic. An orchestrator agent isolates complexity, as middle managers do, but it also summarizes, and summaries lose information. Your human now reviews the orchestrator's account of the work, not the work. That's the case for sampling beneath the layer, as in #2.

Third, observability only stretches the span so far. Logs and traces extend what one person can watch, though only for the failures they were built to surface. It's the same limit exception reporting has.

**Four rules:**

- Size the span to the ambiguity. Don't put a dozen open-ended, tool-calling agents under one reviewer. Widen only once the task is bounded and repeatable and exception reporting (#2) is in place.
- Add layers sparingly. An orchestrator is middle management. It buys isolation, but it's one more probabilistic worker to supervise and one more lossy filter.
- Cut cross-talk before you add oversight. Isolate agents and constrain how they communicate. If three specialized agents can collapse into one deterministic workflow with fewer handoffs, delete two of them.
- Budget review capacity before you deploy. Never run more agents than your team can audit, evaluate, and maintain. An unsupervised agent isn't autonomous. It's unmonitored risk.

**Try this week:** For each human who reviews agent output, count how many agents report to them, and how many of those agents share state or trigger each other. If the answer is "I'm not sure," that's your finding.

Most multi-agent systems don't fail because the models aren't smart enough. They fail because engineers recreated the flattest, least manageable org chart imaginable at machine speed. Supervision burden grows faster than headcount, unless you design it not to.
