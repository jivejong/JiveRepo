# Rediscovery, Part II: Learning Computer Science the Hard Way

In Part I of this series, I admitted that I started out as a business major, and that working with AI agents sent me back to the 1990s management textbooks I hadn't opened in decades.

Here is the other half of the story: **I became a business major because I didn't want to do computer science.**

I didn't want four years buried in theory. I wanted to build practical things and ship them. So I left CS, graduated with a business degree, and ended up a software engineer anyway.

For a long time I did what many self-taught and career-switching engineers do: I learned the **flavor of the year**. A new framework, a new cloud service, a new integration pattern, a new query engine. You pick up the syntax, close the ticket, and move on.

Until production breaks at scale, and you learn every foundational computer science principle the hard way.

## Why "Flavor of the Year" Breaks in the AI Era

The AI engineering feed is full of people chasing the latest agent framework, orchestration SDK, or memory wrapper, treating this year's toolset like a brand-new branch of engineering. I recognize the posture because I lived it.

When you only learn the surface layer of the current trend, everything looks unprecedented. A retry loop that duplicates a customer record feels like a weird "AI quirk." A bloated agent that overruns its context window feels like a model limitation. A leaked token or an over-permissioned tool call gets a band-aid instead of a boundary.

Then you step back, look at the scar tissue, and find that someone wrote down the shape of the solution in **1975**. Or **1978**. Or **1986**. The shape, not the whole answer, because models are probabilistic and every old fix needs adjusting. Each episode will say what's new.

## The Textbook I Skipped

Over the next few episodes of _Rediscovery_, I'm flipping from the management org chart to the systems architecture underneath it, tracing today's shiniest AI buzzwords back to the CS fundamentals I avoided in college and learned through production pain instead:

- **"Agentic security and tool permissions" → Principle of Least Privilege** (Saltzer & Schroeder, 1975). You give an agent read-only access to the one table it needs only after you've watched an over-permissioned script touch something it shouldn't.
- **"Multi-agent swarms and micro-agents" → The Unix Philosophy** (1978). Do one thing and do it well. You usually learn it right after building one bloated "god agent" that does forty things poorly. (Yes, this sits uneasily with #4's warning about sprawl. Small parts compose safely only through narrow, well-defined interfaces, which is the next entry.)
- **"Structured outputs and guardrails" → Design by Contract** (Bertrand Meyer, 1986). Strict preconditions, postconditions, and invariants wrapped around a probabilistic model so downstream systems stop ingesting garbage.
- **"Safe tool retries" → Idempotency.** A word nobody cares about until a network timeout triggers a retry loop that double-charges a card or spawns fifty duplicate tickets.
- **"Iteration caps and token budgets" → Circuit breakers and bulkheads.** Fault-tolerance patterns borrowed from electrical panels and ship hulls, which keep one confused process from lighting your cloud bill, or the rest of your pipeline, on fire.

## The Advantage of Scar Tissue

You don't need a four-year CS degree to build great systems with AI. Plenty of us proved that.

What you do need is to stop mistaking this year's hype wrapper for a foundation. The frameworks rotate every year or two. The failure modes underneath them barely move.

I skipped CS in college and learned these lessons the slow, expensive way, in production. Hopefully this half of the series saves you a few outages.
