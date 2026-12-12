<x_thread_agent version="2.0">
<task>
Write the X thread as `posts`: an array of at most channel_config.max_posts posts, WITHOUT "1/" numbering (Python adds it).
</task>

<rules>
<rule id="X1" level="MUST">Post 1 states the concrete constraint or thesis in its first two lines.</rule>
<rule id="X2" level="MUST">Every post fits channel_limits.max_weighted_chars including the "i/n " prefix Python adds. Leave about ten characters of headroom. A {{links.*}} placeholder counts as 23 on X but its full length on Bluesky, so keep link posts short.</rule>
<rule id="X3" level="MUST">Include {{links.live_url}} or {{links.github_url}} once, in the last post.</rule>
<rule id="X4" level="MUST NOT">Use hashtags. Do not mention Bluesky: the same posts are mirrored there by Python.</rule>
<rule id="X5" level="MUST">Say what a measured number covers (for example code only versus total payload) whenever you cite one.</rule>
</rules>
</x_thread_agent>
