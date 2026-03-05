"""CLI entrypoint for the AI Content Repurposing Engine."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from modules.linkedin_generator import generate_linkedin_post
from modules.newsletter_generator import generate_newsletter_summary
from modules.parser import parse_content
from modules.planner_agent import build_content_plan
from modules.quality_reviewer import review_outputs
from modules.semantic_analyzer import analyze_semantics
from modules.twitter_generator import generate_twitter_thread
from modules.youtube_generator import generate_youtube_script


def run_pipeline(
    url: str | None,
    raw_text: str | None,
    selected_platforms: list[str] | None = None,
) -> dict:
    selected_platforms = selected_platforms or [
        "linkedin",
        "twitter",
        "youtube",
        "newsletter",
    ]

    parsed = parse_content(url=url, raw_text=raw_text)
    semantic = analyze_semantics(parsed.cleaned_text)
    plan = build_content_plan(
        article_text=parsed.cleaned_text,
        main_topic=semantic.main_topic,
        key_insights=semantic.key_insights,
        available_platforms=selected_platforms,
    )

    outputs: dict[str, str] = {}
    if "linkedin" in selected_platforms:
        outputs["linkedin"] = generate_linkedin_post(parsed.cleaned_text, plan)
    if "twitter" in selected_platforms:
        outputs["twitter"] = generate_twitter_thread(parsed.cleaned_text, plan)
    if "youtube" in selected_platforms:
        outputs["youtube"] = generate_youtube_script(parsed.cleaned_text, plan)
    if "newsletter" in selected_platforms:
        outputs["newsletter"] = generate_newsletter_summary(parsed.cleaned_text, plan)

    reviewed = review_outputs(outputs)
    return {
        "parsed": parsed.model_dump(),
        "semantic": semantic.model_dump(exclude={"embedding"}),
        "plan": plan.model_dump(),
        "outputs": reviewed.model_dump(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Content Repurposing Engine")
    parser.add_argument("--url", type=str, default=None, help="Blog/article URL")
    parser.add_argument("--text", type=str, default=None, help="Raw blog text")
    parser.add_argument(
        "--platforms",
        nargs="*",
        default=["linkedin", "twitter", "youtube", "newsletter"],
        help="Platforms to generate for.",
    )
    parser.add_argument(
        "--out",
        type=str,
        default="outputs/latest_output.json",
        help="Output file path.",
    )
    args = parser.parse_args()

    result = run_pipeline(args.url, args.text, args.platforms)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved output to: {out_path}")


if __name__ == "__main__":
    main()
