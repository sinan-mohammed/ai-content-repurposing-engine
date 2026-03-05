"""Quality review agent to improve readability and consistency."""

from __future__ import annotations

import json
from typing import Dict

from pydantic import BaseModel, Field

from utils.helpers import get_llm_client, safe_json_parse
from utils.prompts import QUALITY_REVIEW_PROMPT


class ReviewedOutputs(BaseModel):
    reviewed_outputs: Dict[str, str] = Field(default_factory=dict)
    review_notes: Dict[str, str] = Field(default_factory=dict)


def review_outputs(generated_outputs: Dict[str, str]) -> ReviewedOutputs:
    llm = get_llm_client()
    prompt = QUALITY_REVIEW_PROMPT.format(
        outputs_json=json.dumps(generated_outputs, ensure_ascii=False),
    )
    response = llm.invoke(prompt).content
    data = safe_json_parse(response)

    reviewed = data.get("reviewed_outputs", {})
    notes = data.get("review_notes", {})

    if not isinstance(reviewed, dict):
        reviewed = generated_outputs
    if not isinstance(notes, dict):
        notes = {k: "Auto-review unavailable." for k in generated_outputs}

    reviewed_clean = {k: str(v) for k, v in reviewed.items()}
    notes_clean = {k: str(v) for k, v in notes.items()}
    return ReviewedOutputs(reviewed_outputs=reviewed_clean, review_notes=notes_clean)
