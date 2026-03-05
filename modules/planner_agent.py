"""Planning agent to create platform-specific generation guidance."""

from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, Field

from utils.helpers import get_llm_client, safe_json_parse
from utils.prompts import CONTENT_PLANNING_PROMPT


class PlatformPlan(BaseModel):
    tone: str
    highlights: List[str] = Field(default_factory=list)
    prompt_instructions: str


class ContentPlan(BaseModel):
    main_topic: str
    global_summary: str
    platform_plans: Dict[str, PlatformPlan]


def build_content_plan(
    article_text: str,
    main_topic: str,
    key_insights: list[str],
    available_platforms: list[str],
) -> ContentPlan:
    llm = get_llm_client()
    prompt = CONTENT_PLANNING_PROMPT.format(
        article_text=article_text[:12000],
        main_topic=main_topic,
        key_insights="\n".join(f"- {i}" for i in key_insights),
        platforms=", ".join(available_platforms),
    )
    response = llm.invoke(prompt).content
    data = safe_json_parse(response)

    fallback_plan = {
        p: PlatformPlan(
            tone="Professional and informative",
            highlights=key_insights[:4],
            prompt_instructions=f"Generate optimized content for {p}.",
        )
        for p in available_platforms
    }

    raw_platforms = data.get("platform_plans", {})
    platform_plans: Dict[str, PlatformPlan] = {}
    for platform in available_platforms:
        raw = raw_platforms.get(platform, {})
        if isinstance(raw, dict):
            platform_plans[platform] = PlatformPlan(
                tone=str(raw.get("tone", fallback_plan[platform].tone)),
                highlights=[str(x) for x in raw.get("highlights", fallback_plan[platform].highlights)],
                prompt_instructions=str(
                    raw.get("prompt_instructions", fallback_plan[platform].prompt_instructions)
                ),
            )
        else:
            platform_plans[platform] = fallback_plan[platform]

    return ContentPlan(
        main_topic=data.get("main_topic", main_topic),
        global_summary=data.get("global_summary", "Concise summary unavailable."),
        platform_plans=platform_plans,
    )
