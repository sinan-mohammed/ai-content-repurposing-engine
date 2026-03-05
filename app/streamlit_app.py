"""Streamlit interface for AI Content Repurposing Engine."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import os

import streamlit as st

from app.main import run_pipeline

st.set_page_config(page_title="AI Content Repurposing Engine", layout="wide")
st.title("AI Content Repurposing Engine")
st.caption("Convert long-form blog content into platform-specific outputs in one click.")

with st.sidebar:
    st.header("Input")
    blog_url = st.text_input("Blog URL", placeholder="https://example.com/blog-post")
    raw_text = st.text_area("Or paste raw blog text", height=220)

    st.header("LLM Settings")
    model_name = st.text_input(
        "Model",
        value="qwen/qwen3-32b",
    )

    st.header("Platforms")
    linkedin = st.checkbox("LinkedIn Post", value=True)
    twitter = st.checkbox("Twitter Thread", value=True)
    youtube = st.checkbox("YouTube Script", value=True)
    newsletter = st.checkbox("Newsletter Summary", value=True)

    generate = st.button("Generate Content", type="primary", use_container_width=True)

selected_platforms: list[str] = []
if linkedin:
    selected_platforms.append("linkedin")
if twitter:
    selected_platforms.append("twitter")
if youtube:
    selected_platforms.append("youtube")
if newsletter:
    selected_platforms.append("newsletter")

if generate:
    if not blog_url and not raw_text.strip():
        st.error("Please provide a blog URL or raw text.")
        st.stop()

    if not selected_platforms:
        st.error("Select at least one platform.")
        st.stop()

    # Allow API key configuration directly in UI for users not exporting env vars.
    os.environ["LLM_MODEL"] = model_name.strip() or os.getenv("LLM_MODEL", "qwen/qwen3-32b")

    if not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY not found in environment. Set it once using setx and restart terminal.")
        st.stop()

    with st.spinner("Parsing, analyzing, and generating content..."):
        try:
            result = run_pipeline(
                url=blog_url.strip() or None,
                raw_text=raw_text.strip() or None,
                selected_platforms=selected_platforms,
            )
        except Exception as exc:
            st.error(f"Generation failed: {exc}")
            st.stop()

    st.success("Content generated successfully.")
    st.subheader("Semantic Analysis")
    st.write(f"**Main Topic:** {result['semantic']['main_topic']}")
    st.write("**Key Insights:**")
    for insight in result["semantic"]["key_insights"]:
        st.markdown(f"- {insight}")

    st.subheader("Generated Outputs")
    reviewed_outputs = result["outputs"]["reviewed_outputs"]
    review_notes = result["outputs"]["review_notes"]

    for platform, content in reviewed_outputs.items():
        with st.expander(platform.capitalize(), expanded=True):
            st.text_area(
                label=f"{platform} output",
                value=content,
                height=280,
                key=f"{platform}_content",
                label_visibility="collapsed",
            )
            if platform in review_notes:
                st.caption(f"Review note: {review_notes[platform]}")

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_path = Path("outputs") / f"streamlit_output_{ts}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    st.caption(f"Saved result: {out_path}")
