# Rediscovery #10: "Iteration Caps and Token Budgets" Are Fuses, Circuit Breakers, and Bulkheads

**The buzzword:** agentic cost governance, runaway-loop protection.

Here's a nightmare most agent builders meet eventually. An agent gets stuck in a polite retry loop with a flaky API. It calls a tool, gets a slightly malformed error, tweaks its query, fails again, and keeps going until someone notices that one background job burned through a few hundred dollars in tokens, or hammered a downstream database into the ground.

So the team adds a `max_iterations` counter, a dollar cap per run, and separate queues for the flaky tools, and calls it "agentic cost governance." They've actually reached for three different old ideas, and each one does a different job.

**The old ideas.** The metaphors are physical. An electrical fuse or breaker stops a short circuit from burning down the house, and a ship's watertight bulkheads keep one hull breach from sinking the vessel. Software borrowed both. Michael Nygard introduced the bulkhead pattern to software in his 2007 book _Release It!_, and he popularized the circuit breaker pattern there too. The idea spread widely after Netflix open-sourced Hystrix in late 2012. The principle behind all of it: assume components will fail, hang, or misbehave, and build hard boundaries so one failure stays local.

The three tools do different jobs:

- **The fuse** is a hard ceiling that trips no matter what. In software, that's timeouts and quotas on iterations, wall-clock time, tokens, and dollars.
- **The circuit breaker** watches a dependency. After repeated failures it opens and stops sending calls. After a cooldown, it lets a few requests through, and if enough succeed, the breaker resets.
- **The bulkhead** separates resources into compartments so one overloaded compartment can't drain the others.

**Same failure modes.** A deterministic script throws an exception and halts. An agent handed a vague error may treat it as a puzzle and keep trying variations of the same failing call. If your customer-facing chatbot and a nightly batch job share a rate limit, connection pool, or token budget, one stuck job starves the system your customers use. And a brief downstream blip can trigger a retry storm that multiplies traffic and drains budgets faster than a human can read the alert.

**What changes with agents.** Three things.

First, the caller improvises. A classic breaker works because the caller is dumb code that obeys an open circuit. An agent told "service unavailable" may rephrase, try another tool, or reach the same system a different way. A breaker has to be enforced in code at the tool layer, outside the agent's reach. A message saying "do not retry" is a request, not a barrier.

Second, runaways don't always involve failures. A loop can burn money while every call succeeds, such as endlessly "improving" a draft or re-querying with identical arguments. A failure counter never trips. You need triggers based on progress and spend: repeated identical calls, no change in state, and how fast the budget is draining.

Third, killing a run mid-flight leaves a mess. A cap that cuts an agent off after step three of five leaves half-finished side effects. Safe termination needs actions that are idempotent or can be undone, which is what the idempotency episode (#9) covers.

**Five rules:**

- Trip the breaker on repeated failure, and on repeated identical calls. Track consecutive errors or identical arguments. After three, open the circuit, stop calling, and degrade gracefully or escalate to a human (#2). After a cooldown, allow a probe call. A breaker with no recovery path either never reopens or needs manual rescue.
- Put hard ceilings on every run, in code. Cap iterations, wall-clock time, tokens, and dollars at the orchestration layer, not as a suggestion inside the system prompt.
- Partition by criticality. Give customer-facing agents and batch or experimental agents separate keys, rate-limit quotas, and queues, so a runaway drains only its own compartment.
- Return a clear failure state, and enforce it. "Service temporarily unavailable. Do not retry. Escalate." beats a raw stack trace, but only the breaker actually stops the call.
- Back off with jitter and cap retries. Spacing retries out keeps a blip from turning into a storm.

**Try this week:** Find the agent that could run longest unattended and ask what stops it at hour two. If the answer is "the prompt tells it to stop," nothing does.

Build the limits in code, isolate the compartments, and assume that someday the loop will get stuck.
