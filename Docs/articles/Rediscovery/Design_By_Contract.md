# Rediscovery #8: "Structured Outputs" Are Design by Contract, Enforced Defensively

**The buzzword:** structured outputs, deterministic guardrail layers. (This episode covers validating the structure and meaning of what a model returns. Content-safety filters are a different job.)

Every engineer who wires an LLM into a real pipeline learns the same uncomfortable lesson: prose is a terrible API.

You ask the model for a clean JSON object with a customer ID, a dollar amount, and a status code. Most of the time it obeys. Then on a Tuesday afternoon it wraps the JSON in conversational filler, invents a new status called `pending_review_soon`, or returns the amount as a string with a dollar sign, and the downstream service chokes.

So the team puts a strict schema validator around the call, adds checks on the inputs and types on the outputs, and announces a "deterministic guardrail layer." It's the right instinct, and it has a name.

**The old idea.** Preconditions and postconditions come from the formal-verification tradition around Tony Hoare. Design by Contract has its roots in work on formal verification, formal specification, and Hoare logic. Bertrand Meyer turned them into a design method for the Eiffel language, and first described it in articles starting in 1986. The idea is that a caller and a component are bound by an explicit contract, with three parts:

- **Preconditions** are what must be true before the component runs. They're the caller's obligation.
- **Postconditions** are what the component guarantees when it finishes. They're the supplier's obligation.
- **Invariants** are consistency rules that every operation preserves.

The contract also assigns blame. A broken precondition is the caller's bug, and a broken postcondition is the supplier's.

**Same failure modes.** Polite prompts are not contracts. "Please respond only in valid JSON" is hoping; a schema enforced at the boundary is a contract. Without a postcondition check, a hallucinated field or missing key travels three services downstream and surfaces as a cryptic null-pointer error, hiding the real source. You can't make a model stop being probabilistic, so you have to wrap it in a deterministic shell that guarantees nothing enters or leaves without passing a gate.

**What changes with agents.** Three things.

First, Meyer himself says DbC is not defensive programming. He calls defensive programming its exact opposite. In his world, a broken contract is a bug you fix, and you don't re-check everything everywhere. A model is different. Breaching the contract is the supplier's normal behavior at some rate, and you can't debug the model out of it. So you borrow DbC's explicit obligations and enforce them defensively: treat every output as untrusted input, and decide in advance what happens on a breach. Retry with the error, fall back, or escalate to a human (#2). Then measure your breach rate (#5).

Second, a schema is the thin part of the contract. Valid JSON can carry the wrong customer ID, or a plausible amount that's wrong. A schema checks shape. The invariants carry meaning.

Third, meeting the contract doesn't mean behaving the same. You can swap models and keep the schema satisfied, and the outputs still shift. Re-run your evals when you switch.

**Four rules:**

- Enforce preconditions before paying for tokens. Check input length, required context, and permissions first. If the caller supplied bad input, fail fast instead of asking a model to guess.
- Validate postconditions strictly on every output. Parse against a schema with required fields, enums, ranges, and types. If it breaks, retry with the error message or fall back cleanly, and never pass unvalidated output downstream. (Retrying is only safe if the operation is idempotent, which is the next episode.)
- Hard-code the business invariants. "Refund can't exceed the original charge" and "recipient must belong to the customer's domain" belong in deterministic code outside the prompt, not in the model's judgment.
- Separate the contract from the implementation. Downstream services should care only that the contract holds, so you can change prompts, models, or providers without breaking everything attached. Do that with your evals running.

**Try this week:** Pick one agent output that feeds another system. Write its contract in three lines: what must be true on the way in, what must be true on the way out, and what must never be true. Then check which of the three your code actually enforces.

Let the model handle the ambiguity, and let the contract protect production.
