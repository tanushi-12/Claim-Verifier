from typing import Literal
from pydantic import BaseModel, Field


class Claims(BaseModel):
    claims: list[str] = Field(description="Distinct, checkable factual claims")


class Verdict(BaseModel):
    label: Literal["supported", "contradicted", "not_enough_info"]
    confidence: float = Field(description="Number from 0 to 1")
    reasoning: str = Field(description="Two or three sentences")
    sources: list[str] = Field(description="URLs relied on")


class Plan(BaseModel):
    queries: list[str] = Field(description="2 targeted web search queries")


class Sufficiency(BaseModel):
    enough: bool = Field(description="True if evidence explicitly settles the claim")
    missing: str = Field(description="What detail is missing, empty if enough")
    next_query: str = Field(description="One new search query, empty if enough")


class Critique(BaseModel):
    agrees: bool
    issue: str = Field(description="Short explanation of the problem, empty if agrees")
    suggested_label: Literal["supported", "contradicted", "not_enough_info"]