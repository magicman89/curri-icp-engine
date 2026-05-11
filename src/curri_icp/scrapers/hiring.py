"""Hiring signal scraper — careers page job-title filtering."""

from __future__ import annotations

import re

import httpx

from ..models import JobPosting, ScraperResult
from .base import normalize_url, parse, safe_fetch

CAREERS_PATH_HINTS = [
    "careers",
    "jobs",
    "join",
    "work-with-us",
    "work-here",
    "open-positions",
    "employment",
]

LOGISTICS_KEYWORDS = re.compile(
    r"\b(logistics|fleet|warehouse|distribution|delivery|driver|"
    r"operations\s+manager|transportation|dispatch|supply\s+chain|inventory)\b",
    re.IGNORECASE,
)


def _find_careers_url(homepage_html: str, domain: str) -> str | None:
    tree = parse(homepage_html)
    for a in tree.css("a"):
        href = (a.attributes.get("href") or "").lower()
        text = (a.text() or "").lower()
        for hint in CAREERS_PATH_HINTS:
            if hint in href or hint in text:
                if href.startswith("http"):
                    return href
                return normalize_url(domain, href)
    return None


def _extract_titles(html: str) -> list[str]:
    """Heuristic: pull text from common job-listing patterns."""
    tree = parse(html)
    titles: list[str] = []

    # Common patterns: <a href="/jobs/...">Job Title</a>, <h3 class="job-title">, etc.
    for selector in ["a[href*='job']", "a[href*='career']", ".job-title", ".position-title", "h3", "h4", "li"]:
        for node in tree.css(selector):
            text = (node.text() or "").strip()
            if 5 < len(text) < 120:
                titles.append(text)

    # Dedupe while preserving order
    seen: set[str] = set()
    out: list[str] = []
    for t in titles:
        norm = t.lower()
        if norm in seen:
            continue
        seen.add(norm)
        out.append(t)
    return out


async def scrape(client: httpx.AsyncClient, domain: str, company_name: str) -> ScraperResult:
    homepage_html = await safe_fetch(client, normalize_url(domain))
    if not homepage_html:
        return ScraperResult(ok=False, error="homepage unreachable")

    careers_url = _find_careers_url(homepage_html, domain) or normalize_url(domain, "careers")
    careers_html = await safe_fetch(client, careers_url)
    if not careers_html:
        return ScraperResult(ok=True, data=[], error="careers page not reachable")

    titles = _extract_titles(careers_html)
    matched: list[JobPosting] = []
    for title in titles:
        if LOGISTICS_KEYWORDS.search(title):
            matched.append(JobPosting(title=title, url=careers_url))
        if len(matched) >= 10:
            break

    return ScraperResult(ok=True, data=[jp.model_dump(mode="json") for jp in matched])
