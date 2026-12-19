# Rediscovery #9: "Safe Tool Retries" and "Exactly-Once Execution" Are Idempotency

**The buzzword:** safe agentic retry orchestration, exactly-once tool execution.

Here's a production nightmare that tool-calling agents make easy. An agent calls an API to issue a refund, post to Slack, or create a Jira ticket. The downstream service does the work, then a network blip drops the response before it reaches the agent. The agent sees a timeout and, being persistent, retries the exact same call.

Five minutes later the customer has been refunded twice, the team has three identical tickets, and someone is reconciling a table by hand and wondering why the AI "went rogue." It didn't. It retried.

**The old ideas.** The math comes first. Benjamin Peirce introduced the terms "idempotent" and "nilpotent" in 1870. An operation is idempotent if applying it many times gives the same result as applying it once: $f(f(x)) = f(x)$.

Then comes the network problem. The classic Two Generals paradox shows that two parties communicating over an unreliable channel cannot reliably coordinate, which is why a timeout can't tell you whether the work finished. So distributed systems settle for at-least-once delivery and make the receiving side idempotent. "Exactly-once" in practice means at-least-once delivery plus idempotent handling, sometimes called effectively-once.

HTTP builds this in. Per the HTTP specification, GET, PUT, DELETE, HEAD, and OPTIONS are idempotent, while POST and PATCH are not, and refunds, tickets, and messages are almost always POSTs. Idempotency keys fix that. Stripe's API returns the same result for a repeated key, and errors if the same key arrives with different parameters. A standard header for this is working its way through the IETF.

**Same failure modes.** Even if your HTTP client never retries, the model often will. Hand an agent a gateway timeout and its instinct is to call again. It can't tell whether the side effect happened, because a request that succeeded just before the connection dropped looks identical to one that never left. Reading a table twice is harmless. Charging a card, inserting a row, or sending an email twice is an incident.

**What changes with agents.** Three things.

First, agent retries change the payload. A client library resends the identical request. An agent re-plans. It may reword the ticket, adjust the arguments, or reach the same goal through a different tool, so deduplicating on the payload misses it. The key has to represent the _intent_ (this task, this step), and it needs a business-level backstop too: one refund per order.

Second, agents can read. A blind retry can't check anything, but an agent can ask whether the refund went through before trying again. After an ambiguous timeout, reconcile first and retry only if the effect is absent.

Third, some actions can't be made idempotent. A sent email can't be unsent. For those, prefer at-most-once with human confirmation (#2, #6) over automatic retry.

**Five rules:**

- Require an idempotency key on every write tool. Generate it in the orchestration layer from the task and step (`order_12345_refund`), never in the model. The same key with the same payload returns the first result. The same key with a different payload gets rejected loudly. Keys expire, so pick a window longer than your retry horizon.
- Design writes as "set state," not "increment state." `SET status = 'approved'` or an upsert by unique ID survives a repeat. A blind insert or `balance -= 50` doesn't. Add a version check so a delayed retry can't overwrite newer state.
- Separate read tools from write tools. Reads retry freely. Writes are labeled, logged, and deduplicated.
- Reconcile before retrying. On an ambiguous failure, use a read tool to check whether the effect already happened.
- Return a clean "already completed." Send the original outcome with a success status, so the agent moves on instead of trying again.

**Try this week:** List your agent's write tools and ask of each one: if the agent called this twice with the same intent, what happens? Any answer except "nothing" is a defect.

If an action can be retried, it must be safe to retry. Networks will drop responses and agents will try again, so make sure your tools can handle it. This is also what makes the retry-on-breach advice in #8 and the loop limits in the next episode safe.
