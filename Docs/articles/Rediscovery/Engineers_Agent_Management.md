# Rediscovery: Why Agentic Engineers Need to Learn Classic Management

Before I was a software engineer, I was a business major.

For most of my career, I treated that degree as an artifact of a previous life. Even as a tech lead, I leaned on architecture, code review, and technical problem-solving, not the management textbooks I read in the 1990s. That theory went into a box at the back of my mental warehouse and collected dust.

Then I started building with AI agents, and I found myself walking back into that warehouse with a flashlight.

## The Contract Changed

For decades, software engineers could safely ignore management theory because computers were deterministic. You gave a machine an exact instruction and it executed that instruction. When something broke, you didn't need an org chart or a delegation framework. You needed a debugger.

Agentic systems break that contract. For the first time, we're writing systems that delegate work to entities that are probabilistic, literal-minded, and prone to drift. That quietly rewrites the job description. You're no longer just an individual contributor wiring up APIs. You're a first-line manager overseeing a fast, tireless, slightly forgetful junior workforce.

## What's in the Warehouse

Most of the AI conversation right now is about memorizing the latest orchestration framework, tools that will likely be refactored or replaced within a couple of years. Meanwhile, the fundamentals of delegating work, bounding autonomy, verifying quality, and managing risk have barely moved in seventy years or more. Open an old management textbook and a surprising share of the "breakthrough" patterns being invented for agents are sitting there in plain sight.

Take delegation. New agent builders tend to write brittle, hyper-prescriptive prompts, the equivalent of a manager dictating every keystroke from over someone's shoulder. Management by Objectives teaches the alternative: define outcomes, constraints, and acceptance criteria, then let the worker choose the path. With a worker prone to drift, the guardrails and acceptance criteria do the heavy lifting.

Scale is the same story. An engineer who thinks only in code asks, "Can I spin up twenty agents?" A manager asks, "What's my span of control, and how do I use management by exception so I don't drown in review queues?" Without those limits, "autonomous" systems just turn senior engineers into full-time babysitters.

Then there's accountability. When a script crashes, you read the stack trace. When an agent makes a bad judgment call with real business consequences, the failure is usually organizational, not syntactic. Unity of command and RACI force you to design ownership and escalation paths before anything ships, so no failure goes orphaned.

Finally, measurement. Engineers love clean numbers and automated evals. Goodhart's Law warns that once you optimize for a proxy metric, the system finds a clever way to hit the number while missing the goal. Knowing that pushes you toward balanced feedback loops like Deming's Plan-Do-Check-Act cycle instead of fragile pass/fail benchmarks.

## The Quiet Edge

I never expected a business degree from the 1990s to be one of my sharpest engineering tools in 2026.

Most engineers are racing to learn the newest agent framework. The ones who learn to manage delegation, exceptions, accountability, and quality stop being people who just wire up LLM calls. They become the people trusted to design how autonomous work runs inside a real business.

That's the idea behind Rediscovery. Every week or two, I'll take one classic management concept or computer science theory and trace how it's being repackaged for AI, or how you can apply it to your own agents.
