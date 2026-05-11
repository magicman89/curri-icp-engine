"""Tech-stack signal scraper — looks for incumbent logistics platforms."""

from __future__ import annotations

import httpx

from ..models import ScraperResult
from .base import normalize_url, safe_fetch

INCUMBENT_LOGISTICS_PLATFORMS = [
    "dispatchtrack",
    "onfleet",
    "bringg",
    "routific",
    "fleet complete",
    "samsara",
    "fleetio",
    "verizon connect",
    "geotab",
    "trimble transportation",
    "manhattan associates",
    "blue yonder",
    "descartes",
    "project44",
]

GENERIC_LOGISTICS_TERMS = [
    "tms ",
    "wms ",
    "route optimization",
    "dispatch software",
    "fleet management software",
]


async def scrape(client: httpx.AsyncClient, domain: str, company_name: str) -> ScraperResult:
    """Fetch homepage and a few common pages, scan for tech mentions."""
    pages_to_check = ["", "about", "technology", "operations", "press"]
    found: list[str] = []
    for path in pages_to_check:
        url = normalize_url(domain, path)
        html = await safe_fetch(client, url)
        if not html:
            continue
        blob = html.lower()
        for needle in INCUMBENT_LOGISTICS_PLATFORMS + GENERIC_LOGISTICS_TERMS:
            if needle in blob and needle not in found:
                found.append(needle)
        if found:
            break  # enough signal; no need to keep crawling

    return ScraperResult(ok=True, data=found)
