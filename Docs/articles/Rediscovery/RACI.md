# Rediscovery #3: "Agent Governance" Is Unity of Command and RACI

**The buzzword:** agentic governance.

Picture the post-mortem. An autonomous agent issues a bad refund, emails a customer an unapproved discount, or overwrites a production record. Leadership asks the obvious question: _who owns this?_

Engineering points at the product team that wrote the prompt. Product points at compliance, which signed off on the guardrails. Compliance points at the vendor whose model hallucinated. Everyone was involved, nobody was in charge, and the incident dies in committee.

Vendors are rushing in to sell "agentic governance" to fix this. The problem is real. The answer has been in management textbooks for a century, and it's two ideas that people tend to blur together.

**The old idea.** Henri Fayol's _unity of command_ (1916) says an employee should take orders from, and report to, one superior. Give a worker two managers with conflicting priorities, or vague shared authority, and you get paralysis, finger-pointing, and silent failures instead of collaboration.

The RACI matrix answers a different question. Unity of command governs who gives the instructions. RACI governs who answers for the outcome: for each task, who is Responsible, Accountable, Consulted, and Informed, with exactly one Accountable. Nobody invented it; it's been in use since at least the 1970s under names like the responsibility assignment matrix. Agents need both.

**Same failure modes.** Conflicting prompts are conflicting bosses. When sales, legal, and engineering all edit the same system prompt with no single arbiter, the agent gets contradictory directives. Shared accountability is just as bad: if five teams "co-own" an agent, nobody gets the 2 a.m. page when it drifts, and nobody owns the kill switch.

Then there's the "blame the model" trap. A probabilistic tool can't be fired or disciplined, and it isn't a legal person either. When Air Canada argued its chatbot was a separate entity responsible for its own actions, a B.C. tribunal called that a "remarkable submission" and held the airline liable for what its bot told a customer. A human, or an organization, always ends up on the hook.

**What changes with agents.** The org-chart analogy is not perfect, and the differences make the old rules matter more. A human caught between two bosses notices, pushes back, and escalates. An agent doesn't. Contradictory instructions merge into one prompt, and the agent resolves the conflict silently, sometimes differently on each run. There's no "I got two conflicting asks" email.

A prompt edit also changes behavior for every run instantly, with no negotiation, so authority over changes counts for more than it does with a human employee. And agents act faster than any accountable person can review, as #2 showed. That means accountability has to be built into controls (limits, sampling, a kill switch), not delivered through approval after the fact.

**The one-page document:**

- Assign one A per agent, and always a human. An agent can be R, the one doing the work. It can never be A. Every production agent needs one named human with the authority to approve changes, pause execution, and pull the plug.
- Enforce unity of command at the prompt and policy layer. Many teams can be C during design (legal on boundaries, security on access, ops on edge cases), but only one owner pushes changes to the live instructions, and every change is versioned and logged.
- Separate execution from escalation. The chart should already say who's Informed and who makes the judgment call when the agent hits an exception. No Slack scramble.
- Scale the A to the consequences. If the agent drafts internal summaries, a team lead can be A. If it moves money or touches regulated data, the A has to sit high enough to absorb the risk.

**Try this week:** List your agents on a blank page and write one human name next to each. A team is not a person. Any agent without a single name is your bug.

An agent can do the work. Only a human can own it.
