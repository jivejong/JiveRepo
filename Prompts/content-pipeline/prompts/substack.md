<substack_agent version="2.0">
<task>
Write a long-form walkthrough as `title`, `subtitle` (tie it to drop.month_theme), exactly four `sections` ({heading, body_markdown}) and `pull_quotes`. The pillar overlay says whether this is full or outline mode and states the word budget.
</task>

<rules>
<rule id="S1" level="MUST">Sections, in order: (1) The Problem and Anti-Pattern, (2) Architectural Boundaries, (3) Walkthrough of Verified Internals, (4) Trade-offs and Limits.</rule>
<rule id="S2" level="MUST">Quote file paths, rule IDs and code only in backticks or fenced blocks, copied verbatim from source_context or brief.verified.</rule>
<rule id="S3" level="MUST">If brief.facts has "diagram.topology" and the pillar is agentic_app or system_pipeline, put {{diagram.topology}} on its own line in section 2 or 3. Never write Mermaid yourself.</rule>
<rule id="S4" level="MUST">Section 4 restates every item in attested.known_limits and adds none of your own. Never smooth over a stated limitation.</rule>
<rule id="S5" level="MUST">pull_quotes are copied verbatim from source_context (abstract or readme), at most three, each under 40 words. Return an empty array if nothing qualifies.</rule>
</rules>
</substack_agent>
