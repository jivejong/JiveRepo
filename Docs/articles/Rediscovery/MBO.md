# Rediscovery #1: Your Prompt Isn't the Problem. Your Objective Is.

**The buzzword:** prompt engineering.

**The old idea:** In _The Practice of Management_ (1954), Peter Drucker described Management by Objectives. You define a clear objective, set measurable criteria for success, give the responsible party the autonomy to decide how to get there, and judge the outcome rather than the activity. Drucker warned about what happens otherwise. He called it the activity trap, where organizations optimize the process, measure what's easy to count, and lose sight of the purpose.

I first met MBO as a business major in the 1990s and filed it under "useful in school, ornamental in practice." Thirty years of enterprise IT later, I think it describes the governance problem we're failing to solve with AI.

**What the buzzword gets wrong.** Most prompt engineering is compensation for a badly defined objective. Give an agent a vague target and it will pursue that target with complete fidelity and no awareness that anything is wrong. Skip the success criteria and you'll judge the output against an unstated standard, then conclude the agent "didn't understand." Pile on contradictory constraints (be concise, be thorough, match our brand voice, satisfy these forty-seven requirements) and you'll get something that reads like it was written by a committee.

Plenty of what gets blamed on the model is objective design. Some of it really is the model, and you can't tell which until the objective is clean.

Teams also fall straight into the activity trap. They count prompt volume, API calls, response time, and token spend. None of those answer the only question that matters: did the agent achieve what it was deployed to do? A system can run perfectly inside its parameters while drifting away from its purpose.

**What changes with agents.** With a human, calibrating autonomy is a personnel decision. With an agent, it's an architectural one. An agent needs no motivation or mentoring. It needs a precise objective and a boundary, and it will run against both indefinitely without complaint.

I call my adaptation GBO, Governance by Objectives, for AI systems. It has five disciplines:

- Set one measurable objective with a defined threshold.
- Write acceptance criteria first. If you can't describe success and failure, you don't understand the process well enough to automate it.
- Define autonomy explicitly: what the agent may do alone, what needs human approval, and when it escalates.
- Make the agent earn autonomy. Start advisory and promote it on demonstrated performance, never as a configuration default.
- Close the loop through measurement, drift detection, and objective refinement, not encouragement.

We don't trust production systems because they exist. We trust them because they've shown predictable behavior under observation. Agents should meet the same standard. Humans don't leave the process, either. They stop performing every task and start governing the systems that do.

**Try this week:** Pick one agent you run. Write its objective in a single sentence with a measurable threshold. If you can't, you've found your bug.
