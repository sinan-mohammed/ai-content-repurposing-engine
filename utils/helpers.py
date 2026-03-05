"""Shared utility helpers for LLM setup and parsing."""

from __future__ import annotations

import json
import os
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_groq import ChatGroq

DEPRECATED_MODEL_MAP = {
    "llama-3.1-70b-versatile": "llama-3.3-70b-versatile",
    "llama-3.1-70b-specdec": "llama-3.3-70b-specdec",
}


def get_llm_client() -> BaseChatModel:
    """Create a Groq chat model client."""
    groq_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("LLM_MODEL", "qwen/qwen3-32b")

    # Optional fallback for Streamlit deployments using secrets.toml
    if not groq_key:
        try:
            import streamlit as st  # type: ignore

            groq_key = st.secrets.get("GROQ_API_KEY")
            model_name = st.secrets.get("LLM_MODEL", model_name)
        except Exception:
            pass

    model_name = DEPRECATED_MODEL_MAP.get(model_name, model_name)

    if not groq_key:
        raise ValueError(
            "No API key found. Set GROQ_API_KEY in environment, "
            "or provide it in Streamlit sidebar / secrets."
        )

    return ChatGroq(
        model=model_name,
        api_key=groq_key,
        temperature=0.4,
    )


def safe_json_parse(raw_text: str) -> dict[str, Any]:
    """Parse JSON defensively from LLM outputs."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[0].startswith("```") and lines[-1].startswith("```"):
            text = "\n".join(lines[1:-1]).strip()
        if text.startswith("json"):
            text = text[4:].strip()

    try:
        value = json.loads(text)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        snippet = text[start : end + 1]
        try:
            value = json.loads(snippet)
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            pass

    return {}
