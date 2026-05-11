"""Claude agent that scores accounts + drafts outreach.

Single Claude call with structured (JSON) output. Cached on a SHA-256 of the
input for demo determinism + cost control.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path

from anthropic import Anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from ..models import ICPScoreResult, RawSignals

logger = logging.getLogger(__name__)

CACHE_DIR = Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")

SYSTEM_PROMPT = """\
You are a GTM analyst for Curri (curri.com), a B2B logistics platform that \
provides on-demand same-day delivery for construction and industrial supplies \
via a nationwide fleet of cars, trucks, and flatbeds.

Curri's ICP:
- Multi-location construction supply distributors
- Hardware chains and co-ops
- Plumbing / electrical / HVAC supply houses
- Industrial / MRO distributors
- Lumber and building-materials companies
- Equipment rental companies
who currently rely on owned trucks or third-party couriers and would benefit \
from on-demand fleet flexibility, especially for time-sensitive jobsite \
deliveries in the last mile.

Score accounts 0-100 against this ICP using the rubric below. The score must \
be defensible from the signals provided. Penalize accounts where a competitor \
logistics platform is already detected. Reward multi-location operators with \
recent expansion / hiring / press signals.

Rubric:
- Branch count > 10:                     +30
- Branch count 3-10:                     +20
- Branch count < 3:                      +5
- Recent expansion press (last 6 mo):    +25
- Logistics/fleet/warehouse hiring:      +20 (cap at +20 even if many)
- No competitor logistics platform:      +15
- Competitor logistics platform present: -10
- Direct ICP vertical match:             +10
- Adjacent vertical:                     +5

Output JSON ONLY, matching this schema:
{
  "icp_score":         <number 0-100>,
  "score_reasoning":   <2-4 sentences citing the specific signals used>,
  "brief":             <1 paragraph, 60-100 words, AE-ready account context>,
  "cold_email_draft":  <3 short lines, references one specific signal>,
  "next_best_action":  <one concrete action a Curri AE should take next>
}

Cold-email-draft rules:
- Line 1: a specific observation that proves you researched them
- Line 2: a concise Curri value proposition tied to that observation
- Line 3: a low-friction CTA (a question or a 15-min offer)
- No subject line. No greeting. No signoff. Three lines, that is it.
"""


def _cache_key(raw: RawSignals) -> str:
    payload = raw.model_dump_json()
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def _load_cached(key: str) -> ICPScoreResult | None:
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        try:
            return ICPScoreResult.model_validate_json(path.read_text())
        except Exception:  # noqa: BLE001
            return None
    return None


def _save_cached(key: str, result: ICPScoreResult) -> None:
    (CACHE_DIR / f"{key}.json").write_text(result.model_dump_json(indent=2))


def _build_user_message(raw: RawSignals) -> str:
    parts = [
        f"Domain: {raw.domain}",
        f"Company: {raw.company_name}",
        f"Branch count: {raw.branch_count if raw.branch_count is not None else 'unknown'}",
    ]
    if raw.recent_press:
        parts.append("\nRecent press:")
        for n in raw.recent_press[:5]:
            parts.append(f"- [{n.press_type}] {n.title}")
    else:
        parts.append("\nRecent press: none found")

    if raw.hiring_signals:
        parts.append("\nLogistics-relevant hiring:")
        for j in raw.hiring_signals[:10]:
            parts.append(f"- {j.title}")
    else:
        parts.append("\nLogistics-relevant hiring: none found")

    if raw.tech_signals:
        parts.append("\nTech / platform mentions detected:")
        for s in raw.tech_signals:
            parts.append(f"- {s}")
    else:
        parts.append("\nTech / platform mentions detected: none")

    if raw.notes:
        parts.append(f"\nNotes: {raw.notes}")

    parts.append("\nProduce the JSON output now.")
    return "\n".join(parts)


@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(multiplier=1, min=2, max=8),
    reraise=True,
)
def _call_claude(client: Anthropic, user_message: str) -> str:
    resp = client.messages.create(
        model=DEFAULT_MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    # Concatenate any text blocks
    return "".join(block.text for block in resp.content if hasattr(block, "text"))


def score(raw: RawSignals, *, use_cache: bool = True) -> ICPScoreResult:
    """Score one account. Cached by input hash."""
    key = _cache_key(raw)
    if use_cache:
        cached = _load_cached(key)
        if cached is not None:
            logger.info("cache hit for %s", raw.domain)
            return cached

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key."
        )

    client = Anthropic(api_key=api_key)
    user_message = _build_user_message(raw)
    logger.info("calling Claude for %s", raw.domain)
    raw_text = _call_claude(client, user_message)

    # Robust JSON extraction — strip code fences if present
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip("`\n ")

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as e:
        logger.error("JSON parse failed for %s: %s\nRaw: %s", raw.domain, e, raw_text[:500])
        raise

    result = ICPScoreResult.model_validate(parsed)
    _save_cached(key, result)
    return result
