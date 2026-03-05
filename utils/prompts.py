"""Prompt templates used by planning and generation agents."""

MAIN_TOPIC_AND_INSIGHTS_PROMPT = """
You are a semantic analysis agent.
Read the blog content and extract:
1) the main topic
2) 5-8 key insights

Return STRICT JSON with keys:
{{
  "main_topic": "...",
  "key_insights": ["...", "..."]
}}

Blog content:
{article_text}
"""


CONTENT_PLANNING_PROMPT = """
You are a content planning agent.
Given the blog content, main topic, key insights and platform list, create an editorial plan.

Main topic:
{main_topic}

Key insights:
{key_insights}

Platforms:
{platforms}

Return STRICT JSON:
{{
  "main_topic": "...",
  "global_summary": "...",
  "platform_plans": {{
    "linkedin": {{
      "tone": "...",
      "highlights": ["...", "..."],
      "prompt_instructions": "..."
    }},
    "twitter": {{
      "tone": "...",
      "highlights": ["...", "..."],
      "prompt_instructions": "..."
    }},
    "youtube": {{
      "tone": "...",
      "highlights": ["...", "..."],
      "prompt_instructions": "..."
    }},
    "newsletter": {{
      "tone": "...",
      "highlights": ["...", "..."],
      "prompt_instructions": "..."
    }}
  }}
}}

Blog content:
{article_text}
"""


LINKEDIN_PROMPT = """
You are a LinkedIn content specialist.
Write one LinkedIn post between 150 and 300 words.
Tone: {tone}
Topic: {main_topic}

Highlights to include:
{highlights}

Planner instructions:
{planner_instructions}

Constraints:
- Professional, insight-driven, no fluff.
- Include one clear CTA at the end.
- Avoid hashtags spam (max 3 hashtags).

Source content:
{article_text}
"""


TWITTER_PROMPT = """
You are a Twitter/X thread specialist.
Write a thread of 5 to 10 tweets.
Tone: {tone}
Topic: {main_topic}

Highlights to include:
{highlights}

Planner instructions:
{planner_instructions}

Constraints:
- Number tweets as 1/, 2/, etc.
- Keep each tweet concise and punchy.
- End with a CTA tweet.

Source content:
{article_text}
"""


YOUTUBE_PROMPT = """
You are a YouTube script writer.
Write a script with these sections:
1) Hook
2) Explanation
3) Closing CTA

Tone: {tone}
Topic: {main_topic}

Highlights to include:
{highlights}

Planner instructions:
{planner_instructions}

Constraints:
- Conversational but informative.
- Make transitions smooth.
- Keep it practical and engaging.

Source content:
{article_text}
"""


NEWSLETTER_PROMPT = """
You are a newsletter editor.
Create a structured newsletter summary with:
- Title
- TL;DR
- Key Takeaways (bullets)
- Why It Matters
- Action Steps

Tone: {tone}
Topic: {main_topic}

Highlights to include:
{highlights}

Planner instructions:
{planner_instructions}

Source content:
{article_text}
"""


QUALITY_REVIEW_PROMPT = """
You are a quality reviewer for multi-platform content.
Review each platform output for:
- readability
- tone consistency
- redundancy removal
- clarity

Input outputs dictionary:
{outputs_json}

Return STRICT JSON:
{{
  "reviewed_outputs": {{
    "linkedin": "...",
    "twitter": "...",
    "youtube": "...",
    "newsletter": "..."
  }},
  "review_notes": {{
    "linkedin": "...",
    "twitter": "...",
    "youtube": "...",
    "newsletter": "..."
  }}
}}
Only include platforms present in input.
"""
