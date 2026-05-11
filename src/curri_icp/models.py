"""Pydantic models for the Curri ICP pipeline."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class PressType(str, Enum):
    EXPANSION = "expansion"
    FUNDING = "funding"
    HIRING = "hiring"
    PARTNERSHIP = "partnership"
    PRODUCT = "product"
    OTHER = "other"


class NewsItem(BaseModel):
    title: str
    url: str
    published: datetime | None = None
    press_type: PressType = PressType.OTHER
    summary: str = ""


class JobPosting(BaseModel):
    title: str
    location: str | None = None
    posted_at: datetime | None = None
    url: str | None = None


class RawSignals(BaseModel):
    """What the scraper layer produces. Input to the agent."""

    domain: str
    company_name: str
    branch_count: int | None = None
    recent_press: list[NewsItem] = Field(default_factory=list)
    hiring_signals: list[JobPosting] = Field(default_factory=list)
    tech_signals: list[str] = Field(default_factory=list)
    notes: str = ""


class ICPScoreResult(BaseModel):
    """What the Claude agent returns."""

    icp_score: float = Field(ge=0, le=100)
    score_reasoning: str
    brief: str
    cold_email_draft: str
    next_best_action: str


class Account(BaseModel):
    """The full enriched record persisted to SQLite + CSV."""

    domain: str
    company_name: str
    branch_count: int | None = None
    recent_press: list[NewsItem] = Field(default_factory=list)
    hiring_signals: list[JobPosting] = Field(default_factory=list)
    tech_signals: list[str] = Field(default_factory=list)
    icp_score: float
    score_reasoning: str
    brief: str
    cold_email_draft: str
    next_best_action: str
    enriched_at: datetime
    enrichment_failed: bool = False

    @classmethod
    def from_signals_and_score(
        cls, raw: RawSignals, score: ICPScoreResult
    ) -> "Account":
        return cls(
            domain=raw.domain,
            company_name=raw.company_name,
            branch_count=raw.branch_count,
            recent_press=raw.recent_press,
            hiring_signals=raw.hiring_signals,
            tech_signals=raw.tech_signals,
            icp_score=score.icp_score,
            score_reasoning=score.score_reasoning,
            brief=score.brief,
            cold_email_draft=score.cold_email_draft,
            next_best_action=score.next_best_action,
            enriched_at=datetime.utcnow(),
        )


class ScraperResult(BaseModel):
    """Wrapper for any scraper's output."""

    ok: bool
    data: dict | list | int | str | None = None
    error: str | None = None
