"""End-to-end orchestration: scrape → score → persist."""

from __future__ import annotations

import asyncio
import csv
import logging
import os
from pathlib import Path

from . import db
from .agent import score as score_account
from .models import (
    Account,
    JobPosting,
    NewsItem,
    RawSignals,
    ScraperResult,
)
from .scrapers import (
    base as scraper_base,
    branches as branches_scraper,
    hiring as hiring_scraper,
    press as press_scraper,
    tech as tech_scraper,
)

logger = logging.getLogger(__name__)

MAX_CONCURRENCY = int(os.getenv("MAX_CONCURRENCY", "5"))


def _build_signals(
    domain: str,
    company_name: str,
    branches_res: ScraperResult,
    press_res: ScraperResult,
    hiring_res: ScraperResult,
    tech_res: ScraperResult,
) -> RawSignals:
    branch_count = branches_res.data if isinstance(branches_res.data, int) else None
    recent_press = (
        [NewsItem.model_validate(n) for n in press_res.data]
        if press_res.ok and isinstance(press_res.data, list)
        else []
    )
    hiring_signals = (
        [JobPosting.model_validate(j) for j in hiring_res.data]
        if hiring_res.ok and isinstance(hiring_res.data, list)
        else []
    )
    tech_signals = tech_res.data if tech_res.ok and isinstance(tech_res.data, list) else []

    notes_parts = []
    for name, res in [
        ("branches", branches_res),
        ("press", press_res),
        ("hiring", hiring_res),
        ("tech", tech_res),
    ]:
        if not res.ok and res.error:
            notes_parts.append(f"{name}: {res.error}")
    notes = "; ".join(notes_parts)

    return RawSignals(
        domain=domain,
        company_name=company_name,
        branch_count=branch_count,
        recent_press=recent_press,
        hiring_signals=hiring_signals,
        tech_signals=tech_signals,
        notes=notes,
    )


async def _run_scrapers(client, domain: str, company_name: str) -> tuple[ScraperResult, ...]:
    return await asyncio.gather(
        branches_scraper.scrape(client, domain, company_name),
        press_scraper.scrape(client, domain, company_name),
        hiring_scraper.scrape(client, domain, company_name),
        tech_scraper.scrape(client, domain, company_name),
        return_exceptions=False,
    )


async def run_one(
    client,
    domain: str,
    company_name: str,
    *,
    use_cache: bool = True,
) -> Account:
    branches_res, press_res, hiring_res, tech_res = await _run_scrapers(
        client, domain, company_name
    )
    signals = _build_signals(
        domain, company_name, branches_res, press_res, hiring_res, tech_res
    )
    score_result = await asyncio.to_thread(score_account, signals, use_cache=use_cache)
    account = Account.from_signals_and_score(signals, score_result)
    db.upsert(account)
    return account


async def run_many(
    seed_csv: str = "data/seed_accounts.csv",
    *,
    limit: int | None = None,
    use_cache: bool = True,
) -> list[Account]:
    rows = _read_seed(seed_csv, limit=limit)
    sem = asyncio.Semaphore(MAX_CONCURRENCY)
    results: list[Account] = []

    async with scraper_base.make_client() as client:
        async def _bounded(domain: str, company_name: str) -> Account:
            async with sem:
                logger.info("processing %s", domain)
                return await run_one(client, domain, company_name, use_cache=use_cache)

        tasks = [_bounded(r["domain"], r["company_name"]) for r in rows]
        gathered = await asyncio.gather(*tasks, return_exceptions=True)

    for r, value in zip(rows, gathered):
        if isinstance(value, Exception):
            logger.error("failed for %s: %s", r["domain"], value)
            continue
        results.append(value)

    _export_csv(results)
    return results


def _read_seed(path: str, limit: int | None = None) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if limit:
        rows = rows[:limit]
    return rows


def _export_csv(accounts: list[Account], path: str = "data/accounts.csv") -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "icp_score",
                "domain",
                "company_name",
                "branch_count",
                "press_count",
                "hiring_count",
                "tech_signals",
                "score_reasoning",
                "brief",
                "cold_email_draft",
                "next_best_action",
            ]
        )
        for a in sorted(accounts, key=lambda x: x.icp_score, reverse=True):
            writer.writerow(
                [
                    f"{a.icp_score:.1f}",
                    a.domain,
                    a.company_name,
                    a.branch_count if a.branch_count is not None else "",
                    len(a.recent_press),
                    len(a.hiring_signals),
                    "; ".join(a.tech_signals),
                    a.score_reasoning,
                    a.brief,
                    a.cold_email_draft,
                    a.next_best_action,
                ]
            )
    logger.info("wrote %d rows to %s", len(accounts), path)
