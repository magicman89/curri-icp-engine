"""Recent press signals via Google News RSS."""

from __future__ import annotations

import urllib.parse
from datetime import datetime

import feedparser
import httpx

from ..models import NewsItem, PressType, ScraperResult

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"

EXPANSION_KEYS = ("opens", "expansion", "expands", "new branch", "new location", "new store", "ribbon cutting")
FUNDING_KEYS = ("raises", "funding", "series ", "ipo", "acquired", "acquisition", "merger")
HIRING_KEYS = ("hires", "appoints", "names", "joins as")
PARTNERSHIP_KEYS = ("partnership", "partners with", "collaborates", "selects")
PRODUCT_KEYS = ("launches", "introduces", "announces")


def _classify(title: str, summary: str) -> PressType:
    blob = f"{title} {summary}".lower()
    if any(k in blob for k in EXPANSION_KEYS):
        return PressType.EXPANSION
    if any(k in blob for k in FUNDING_KEYS):
        return PressType.FUNDING
    if any(k in blob for k in HIRING_KEYS):
        return PressType.HIRING
    if any(k in blob for k in PARTNERSHIP_KEYS):
        return PressType.PARTNERSHIP
    if any(k in blob for k in PRODUCT_KEYS):
        return PressType.PRODUCT
    return PressType.OTHER


def _build_query_url(company_name: str, domain: str) -> str:
    q = f'"{company_name}" OR site:{domain}'
    params = {
        "q": q,
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    }
    return f"{GOOGLE_NEWS_RSS}?{urllib.parse.urlencode(params)}"


async def scrape(client: httpx.AsyncClient, domain: str, company_name: str) -> ScraperResult:
    url = _build_query_url(company_name, domain)
    try:
        resp = await client.get(url)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        return ScraperResult(ok=False, error=f"google news fetch failed: {e}")

    feed = feedparser.parse(resp.text)
    items: list[NewsItem] = []
    for entry in feed.entries[:5]:
        title = entry.get("title", "")
        summary = entry.get("summary", "")[:280]
        published_str = entry.get("published")
        published = None
        if published_str:
            try:
                published = datetime(*entry.published_parsed[:6])
            except (TypeError, ValueError, AttributeError):
                published = None
        items.append(
            NewsItem(
                title=title,
                url=entry.get("link", ""),
                published=published,
                press_type=_classify(title, summary),
                summary=summary,
            )
        )
    return ScraperResult(ok=True, data=[item.model_dump(mode="json") for item in items])
