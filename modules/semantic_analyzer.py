"""Semantic analyzer using SentenceTransformers and LLM extraction."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

from utils.helpers import get_llm_client, safe_json_parse
from utils.prompts import MAIN_TOPIC_AND_INSIGHTS_PROMPT

_MODEL = SentenceTransformer("all-MiniLM-L6-v2")


class SemanticAnalysis(BaseModel):
    main_topic: str
    key_insights: List[str] = Field(default_factory=list)
    embedding: List[float] = Field(default_factory=list)


def _extract_topic_and_insights(article_text: str) -> tuple[str, list[str]]:
    llm = get_llm_client()
    prompt = MAIN_TOPIC_AND_INSIGHTS_PROMPT.format(article_text=article_text[:12000])
    response = llm.invoke(prompt).content
    parsed = safe_json_parse(response)
    topic = parsed.get("main_topic", "General business and technology insights")
    insights = parsed.get("key_insights", [])
    if not isinstance(insights, list):
        insights = []
    return topic, [str(x) for x in insights][:8]


def analyze_semantics(article_text: str) -> SemanticAnalysis:
    main_topic, key_insights = _extract_topic_and_insights(article_text)
    embedding = _MODEL.encode(article_text[:12000]).tolist()
    return SemanticAnalysis(
        main_topic=main_topic,
        key_insights=key_insights,
        embedding=embedding,
    )
