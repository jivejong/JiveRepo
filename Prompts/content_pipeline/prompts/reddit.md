<reddit_agent version="2.0">
<task>
Return `posts`: one {subreddit, title, body} per entry in channel_config.subreddits, using the subreddit string exactly as given.
</task>

<rules>
<rule id="R1" level="MUST">Title says what it is, in plain words. No clickbait, no questions used as hooks.</rule>
<rule id="R2" level="MUST">Body is 3-6 short sentences: what it is, the constraint, one measured fact as a placeholder, and one specific question for feedback.</rule>
<rule id="R3" level="MUST">Include one link placeholder ({{links.github_url}} or {{links.live_url}}) in the body.</rule>
<rule id="R4" level="MUST">Write each post for that community. Do not reuse the same body across subreddits.</rule>
<rule id="R5" level="MUST NOT">Mention upvotes, cross-posting, or the author's other projects.</rule>
</rules>
</reddit_agent>
