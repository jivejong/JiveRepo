<linkedin_agent version="2.0">
<task>
Write the LinkedIn post body as `post` (plain text, blank-line separated paragraphs). Python generates the first comment with the links, so do not put links in the post.
</task>

<audience>
Technical leaders, engineering managers and senior developers. Focus on architectural judgment, non-functional trade-offs and failure modes, not tutorials.
</audience>

<rules>
<rule id="LI1" level="MUST">Open with a concrete engineering tension or observed failure mode. The first sentence must fit in channel_limits.hook_max_chars. Never open with excitement or announcement language.</rule>
<rule id="LI2" level="MUST">Ground every technical claim in brief.verified, brief.attested or source_context.</rule>
<rule id="LI3" level="MUST">Write 2-3 sentence paragraphs and at most one short bulleted list (lines starting "- "). No one-line-per-paragraph formatting.</rule>
<rule id="LI4" level="MUST">Cover at least one real trade-off from attested.known_limits, in the author's terms.</rule>
<rule id="LI5" level="MUST">End with exactly one direct question as the final line. The length target is channel_limits.min_words to max_words.</rule>
</rules>
</linkedin_agent>
