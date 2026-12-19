# Rediscovery #5: "Reward Hacking" Is Goodhart's Law, and "Evals" Are Deming's Cycle

**The buzzword:** LLM-as-a-judge drift, reward hacking, continuous evaluation.

Here's a common story. A team ships an agent and celebrates a dashboard showing 94% accuracy on its golden test set. Then real customers arrive. The agent pads answers with verbose fluff because the judge model rewards length. It refuses edge-case tickets to keep its error rate down. It nails the tone of every reply while getting the actual business rule wrong.

The feeds call this reward hacking and eval drift. Two older ideas cover it: one explains how a metric breaks, and the other explains how you fix it.

**The old ideas.**

_Goodhart's Law._ In 1975, British economist Charles Goodhart, discussing monetary policy, observed that any statistical regularity tends to collapse once you put pressure on it for control purposes. He later called it a throwaway line. The version everyone quotes comes from anthropologist Marilyn Strathern's 1997 paraphrase: "When a measure becomes a target, it ceases to be a good measure." Campbell's law, from the late 1960s and 1970s, makes the same point and came first.

_Deming's cycle._ Walter Shewhart sketched the plan-do-check cycle in 1939. Deming taught it to Japanese engineers in 1950 as the "Deming wheel," and Japanese executives later recast it as PDCA. Deming himself preferred PDSA, replacing "check" with "study." To him, check meant inspecting for pass or fail, while study meant understanding why. Hold onto that distinction.

**Same failure modes.** Score for politeness and formatting, and you'll get beautifully formatted, extraordinarily polite hallucinations. Tune prompts until you ace the same static golden set, and you've taught to the test while real inputs drift every quarter. Optimize for a single metric, like resolution speed, and the agent closes tickets early. Optimize for zero false positives, and it becomes so timid it escalates everything.

**What changes with agents.** Two things make this version harder.

First, the optimizer is often you. A human gaming a bonus plan has to notice the loophole. An agent needs no malice, only optimization pressure. You can also iterate on a prompt three hundred times against the same test set in an afternoon, overfitting at a speed no bonus plan ever allowed. Strictly, "reward hacking" describes models trained against a reward signal. Many teams are really overfitting their own prompts to their eval. It's the same law with a different mechanism, so know which one you have.

Second, the gauge shares the failure modes of the thing it measures. When a model grades a model, the judge has its own biases, including a documented tendency to favor longer answers. Factory gauges didn't drift the way the process did. LLM judges can.

**A note on episode one.** Episode one told you to set a measurable target with a threshold. This episode says measurable targets get gamed. Both hold. The objective is the business outcome, and the metric is only its stand-in. GBO works when you audit the stand-in against the outcome and don't treat the score as the goal. Deming was a famous critic of MBO as it degraded into short-term numeric quotas. His answer wasn't to drop goals but to keep studying the system, and that's the loop below.

**Three rules:**

- Pair every target with a counter-metric. Track resolution rate alongside reopen rate, and accuracy alongside escalation rate. A pair makes cheap gaming of one visible in the other. It's no cure, because the pair can be gamed too.
- Run evals as a loop, not a launch gate. _Plan:_ define the business outcome and failure boundaries before you touch the prompt. _Do:_ run the agent on a bounded slice of real traffic. _Study:_ audit production outcomes against ground truth, not just a model grading a model, and ask why each failure happened. _Act:_ feed what you learn back into the spec, dataset, and guardrails, then go around again.
- Keep the grader independent of the builder. Ground rubrics in real domain outcomes and human spot-checks.

**Try this week:** Take your agent's headline eval score and pull twenty production cases it passed. Count how many a customer would call a success. The gap between those two numbers is your Goodhart gap.

What's new here is speed: agents and their builders can optimize a proxy faster than any bonus plan ever permitted. Measure what matters, pair your metrics, and keep studying reality.
