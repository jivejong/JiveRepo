# Rediscovery #6: "Agentic Security" Starts With the Principle of Least Privilege

**The buzzword:** agentic access control, zero-trust tool calling, blast-radius containment.

Here is the shortcut behind a lot of first tool-calling agents. The team wants the demo to look effortless, so instead of wiring up a scoped read-only role or a narrow endpoint, they hand the agent an admin service-account token, connect it to the full database schema, or grant blanket write access to Slack, Jira, and GitHub. No permission errors mid-presentation.

Then the agent meets a subtle prompt injection, or just misreads an ambiguous request, and it starts issuing refunds it shouldn't, exporting tables it was never meant to see, or dropping records it had no business touching.

The feeds are inventing vocabulary for this. The core idea is half a century old.

**The old idea.** In 1975, Jerome Saltzer and Michael Schroeder published "The Protection of Information in Computer Systems," which included the Principle of Least Privilege. Every program and every user should operate with the fewest privileges needed to do the job. Nothing "just in case."

The idea kept turning into tooling. Sudo was conceived around 1980 at SUNY Buffalo, so a user could run specific commands with elevated rights instead of living as root. A general-purpose model of role-based access control was proposed in 1992 by Ferraiolo and Kuhn. Cloud IAM roles and zero-trust architectures are the same principle at modern scale.

**Same failure modes.** A deterministic script runs only the path you wrote. A probabilistic model holding a static admin key can hallucinate, or be talked into, a sequence of perfectly valid calls nobody planned. Writing "please don't delete production data" in a system prompt doesn't fix that. It's a sticky note on an unlocked safe. And excess scope multiplies injection risk: an attacker doesn't have to breach your server if your agent holds the keys and will read an untrusted email, PDF, or web page.

**What changes with agents.** It's tempting to say an LLM doesn't change the threat model. It does, in two ways.

First, a classic program does what its code says, so least privilege limits what it can touch. An agent's behavior is steered by whatever text enters its context, including untrusted content, and it can't reliably tell data from instructions. Security people have a name for this: the confused deputy. Norm Hardy described it in 1988, as a compiler tricked into overwriting a file with authority its caller didn't have. Prompt injection is that attack at scale. Least privilege doesn't stop it. It caps the damage.

Second, a set of permissions that looks minimal can still be lethal in combination. Simon Willison named the pattern in 2025: access to private data, exposure to untrusted content, and the ability to communicate externally. An agent with all three can be tricked into leaking what it can read. His advice is to cut off one of the three legs, since no prompt-level guard reliably closes the gap.

**Five rules:**

- Default to read-only. An agent that summarizes tickets or diagnoses an outage should hold read-only credentials. Write access is earned reluctantly and isolated.
- Scope the credential, not just the prompt. Give each agent its own service identity limited to the tables, endpoints, or repos it needs. Never reuse a human's or a global admin token.
- Put deterministic gates in front of destructive actions. Deletes, transfers, deployments, and outbound email shouldn't execute on an LLM's decision alone. Require a code-level confirmation or human approval, tiered by consequence as in #2.
- Use short-lived, task-bound tokens so a mistake has a clock on it.
- Break the trifecta. Don't let a single agent run combine private data, untrusted input, and an outbound channel. Remove one.

**Try this week:** List every credential your agents hold. For each, ask what the worst outcome would be if the agent obeyed the next email it reads. If the answer is "whatever the admin token allows," that's your bug.

Prompts guide behavior. Permissions enforce boundaries. When untrusted text can steer your agent, permissions are the only boundary that holds.
