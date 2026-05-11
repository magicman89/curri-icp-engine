"""Shared async HTTP client + helpers for scrapers."""

from __future__ import annotations

import asyncio
import logging

import httpx
from selectolax.parser import HTMLParser
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) "
        "Version/17.0 Safari/605.1.15"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

DEFAULT_TIMEOUT = httpx.Timeout(15.0, connect=10.0)


def make_client() -> httpx.AsyncClient:
    """Build a configured async client."""
    return httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=DEFAULT_TIMEOUT,
        follow_redirects=True,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
    )


@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(multiplier=1, min=1, max=4),
    reraise=True,
)
async def fetch_html(client: httpx.AsyncClient, url: str) -> str:
    """Fetch a URL with one retry. Raises on final failure."""
    resp = await client.get(url)
    resp.raise_for_status()
    return resp.text


def parse(html: str) -> HTMLParser:
    return HTMLParser(html)


def normalize_url(domain: str, path: str = "") -> str:
    """Build https://domain/path safely."""
    domain = domain.strip().lstrip("https://").lstrip("http://").rstrip("/")
    path = path.lstrip("/")
    return f"https://{domain}/{path}" if path else f"https://{domain}"


async def safe_fetch(client: httpx.AsyncClient, url: str) -> str | None:
    """Fetch and return HTML, or None on any failure (with logging)."""
    try:
        return await fetch_html(client, url)
    except (httpx.HTTPError, asyncio.TimeoutError) as e:
        logger.warning("safe_fetch failed for %s: %s", url, e)
        return None
