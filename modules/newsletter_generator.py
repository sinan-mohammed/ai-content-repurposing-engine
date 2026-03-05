"""Newsletter summary generator."""

from __future__ import annotations

from modules.planner_agent import ContentPlan
from utils.helpers import get_llm_client
from utils.prompts import NEWSLETTER_PROMPT


def generate_newsletter_summary(article_text: str, plan: ContentPlan) -> str:
    llm = get_llm_client()
    platform_plan = plan.platform_plans["newsletter"]
    prompt = NEWSLETTER_PROMPT.format(
        main_topic=plan.main_topic,
        tone=platform_plan.tone,
        highlights="\n".join(f"- {x}" for x in platform_plan.highlights),
        planner_instructions=platform_plan.prompt_instructions,
        article_text=article_text[:12000],
    )
    return llm.invoke(prompt).content.strip()
