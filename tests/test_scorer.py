"""Smoke test for the agent scorer.

Runs against fixture input only — no live API call. Validates that the cache
read path works and the Pydantic model round-trips cleanly.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from curri_icp.agent.scorer import _build_user_message, _cache_key
from curri_icp.models import (
    ICPScoreResult,
    JobPosting,
    NewsItem,
    PressType,
    RawSignals,
)


def test_cache_key_is_deterministic():
    raw = RawSignals(domain="example.com", company_name="Example")
    assert _cache_key(raw) == _cache_key(raw)


def test_cache_key_changes_with_input():
    a = RawSignals(domain="a.com", company_name="A")
    b = RawSignals(domain="b.com", company_name="B")
    assert _cache_key(a) != _cache_key(b)


def test_user_message_includes_signals():
    raw = RawSignals(
        domain="hajoca.com",
        company_name="Hajoca Corporation",
        branch_count=400,
        recent_press=[
            NewsItem(
                title="Hajoca opens 401st branch in Tampa",
                url="https://example.com/article",
                published=datetime(2026, 4, 1),
                press_type=PressType.EXPANSION,
                summary="Hajoca expanded its Tampa footprint…",
            )
        ],
        hiring_signals=[
            JobPosting(title="Logistics Coordinator", url="https://hajoca.com/careers")
        ],
        tech_signals=[],
    )
    msg = _build_user_message(raw)
    assert "Hajoca Corporation" in msg
    assert "400" in msg
    assert "expansion" in msg.lower()
    assert "Logistics Coordinator" in msg


def test_icp_score_result_validates():
    result = ICPScoreResult(
        icp_score=85,
        score_reasoning="High branch count, recent expansion, no incumbent platform.",
        brief="Hajoca is a 400-branch plumbing distributor with active expansion…",
        cold_email_draft="Saw your Tampa branch announcement.\nCurri runs same-day fleet for distributors at your scale.\nWorth a 15-min call this week?",
        next_best_action="Email VP of Operations referencing the Tampa expansion.",
    )
    parsed = ICPScoreResult.model_validate_json(result.model_dump_json())
    assert parsed.icp_score == 85
