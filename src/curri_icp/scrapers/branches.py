"""Branch / location count heuristic scraper."""

from __future__ import annotations

import re

import httpx

from ..models import ScraperResult
from .base import normalize_url, parse, safe_fetch

LOCATOR_PATH_HINTS = [
    "locations",
    "stores",
    "branches",
    "find-a-store",
    "find-a-branch",
    "store-locator",
    "find-store",
    "our-locations",
]

ZIP_RE = re.compile(r"\b\d{5}(?:-\d{4})?\b")


def _find_locator_url(homepage_html: str, domain: str) -> str | None:
    tree = parse(homepage_html)
    for a in tree.css("a"):
        href = (a.attributes.get("href") or "").lower()
        text = (a.text() or "").lower()
        for hint in LOCATOR_PATH_HINTS:
            if hint in href or hint in text:
                if href.startswith("http"):
                    return href
                return normalize_url(domain, href)
    return None


def _count_branches(html: str) -> int | None:
    """Two heuristics; return the larger as the estimate."""
    tree = parse(html)
    text = tree.text(separator=" ")

    # Heuristic 1: count US ZIP codes appearing on the page
    zip_count = len(set(ZIP_RE.findall(text)))

    # Heuristic 2: count list items that look like location cards
    li_count = sum(1 for li in tree.css("li") if any(c in (li.text() or "").lower() for c in [","]))

    candidates = [c for c in (zip_count, li_count) if c > 1]
    if not candidates:
        return None
    estimate = max(candidates)
    # Cap obviously broken outputs (a contact page might have hundreds of zips)
    return min(estimate, 5000)


async def scrape(client: httpx.AsyncClient, domain: str, company_name: str) -> ScraperResult:
    """Try to find a store-locator and estimate branch count."""
    homepage_url = normalize_url(domain)
    homepage_html = await safe_fetch(client, homepage_url)
    if not homepage_html:
        return ScraperResult(ok=False, error=f"could not fetch {homepage_url}")

    locator_url = _find_locator_url(homepage_html, domain)
    if not locator_url:
        # Fallback: try the most common path directly
        locator_url = normalize_url(domain, "locations")

    locator_html = await safe_fetch(client, locator_url)
    if not locator_html:
        return ScraperResult(ok=True, data=None, error="locator page not reachable")

    count = _count_branches(locator_html)
    return ScraperResult(ok=True, data=count)
