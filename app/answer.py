"""The structured answer the model must return. Figures appear only as [[F#]] fact handles."""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

Label = Literal["supported", "ruled_out", "cannot_be_determined"]


def as_str_list(value: Any) -> Any:
    """Accept a list of strings even when a model returns it as one JSON-encoded string."""
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return value
    out: list[Any] = []
    for item in value:
        text = item.strip() if isinstance(item, str) else ""
        if text.startswith("[") and text.endswith("]"):
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = None
            if isinstance(parsed, list) and all(isinstance(x, str) for x in parsed):
                out.extend(parsed)
                continue
        out.append(item)
    return out


class Cause(BaseModel):
    cause: str = Field(description="Short name of the suspected cause, naming the change event ID if there is one.")
    label: Label = Field(description="supported, ruled_out or cannot_be_determined, per the evidence standard.")
    contribution: str = Field(
        default="",
        description="How much of the metric change this cause accounts for, using [[F#]] handles from a "
                    "decomposition; or say why it cannot be quantified.",
    )
    evidence: str = Field(description="Why this label: the evidence, with [[F#]] handles and [E#] citations.")
    evidence_ids: list[str] = Field(description="E# IDs of the evidence records behind this label.")

    _lists = field_validator("evidence_ids", mode="before")(as_str_list)


class PublicContextItem(BaseModel):
    summary: str = Field(description="What the public source says (no client figures).")
    relevance: str = Field(description="Whether and how it bears on this client; say if it is not relevant.")
    evidence_ids: list[str] = Field(description="W# IDs from search_public_context.")

    _lists = field_validator("evidence_ids", mode="before")(as_str_list)


class Answer(BaseModel):
    headline: str = Field(description="One or two sentences answering the question directly, with [[F#]] handles.")
    findings: list[str] = Field(
        default_factory=list,
        description="Short paragraphs, each with [[F#]] handles for every figure and [E#] citations.",
    )
    causes: list[Cause] = Field(default_factory=list, description="Every suspected cause considered, with a label.")
    contribution_tables: list[str] = Field(
        default_factory=list,
        description="E# IDs of decomposition evidence whose tables should be shown (e.g. the by-campaign split).",
    )
    gaps_and_assumptions: list[str] = Field(
        default_factory=list,
        description="Data gaps, disagreements (e.g. Ads vs GA4), tracking changes, assumptions; cite [E#].",
    )
    client_message: str = Field(
        default="",
        description="Plain-language explanation the account manager can send to the client, with [[F#]] handles. "
                    "Empty if the question does not call for one.",
    )
    public_context: list[PublicContextItem] = Field(
        default_factory=list, description="Only from search_public_context results (W#); kept apart from client data."
    )
    detail: Literal["full", "brief"] = Field(
        default="full",
        description="brief when the user asks for a short answer (e.g. 'in two sentences'): only the headline, "
                    "findings, causes and sources are shown, so keep findings to one or two sentences.",
    )
    save_report_draft: bool = Field(
        default=False, description="True when the user asked for a client report draft to be saved."
    )

    _lists = field_validator("findings", "contribution_tables", "gaps_and_assumptions", mode="before")(as_str_list)

    def text_fields(self) -> list[tuple[str, str]]:
        out = [("headline", self.headline)]
        out += [(f"findings[{i}]", t) for i, t in enumerate(self.findings)]
        for i, c in enumerate(self.causes):
            out += [(f"causes[{i}].cause", c.cause), (f"causes[{i}].contribution", c.contribution),
                    (f"causes[{i}].evidence", c.evidence)]
        out += [(f"gaps_and_assumptions[{i}]", t) for i, t in enumerate(self.gaps_and_assumptions)]
        out.append(("client_message", self.client_message))
        for i, p in enumerate(self.public_context):
            out += [(f"public_context[{i}].summary", p.summary), (f"public_context[{i}].relevance", p.relevance)]
        return out
