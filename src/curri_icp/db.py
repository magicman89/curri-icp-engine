"""SQLite persistence layer."""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .models import Account, JobPosting, NewsItem

DEFAULT_DB_PATH = os.getenv("DB_PATH", "data/accounts.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    domain                 TEXT PRIMARY KEY,
    company_name           TEXT NOT NULL,
    branch_count           INTEGER,
    recent_press_json      TEXT NOT NULL DEFAULT '[]',
    hiring_signals_json    TEXT NOT NULL DEFAULT '[]',
    tech_signals_json      TEXT NOT NULL DEFAULT '[]',
    icp_score              REAL NOT NULL,
    score_reasoning        TEXT NOT NULL,
    brief                  TEXT NOT NULL,
    cold_email_draft       TEXT NOT NULL,
    next_best_action       TEXT NOT NULL,
    enriched_at            TEXT NOT NULL,
    enrichment_failed      INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_score ON accounts(icp_score DESC);
"""


@contextmanager
def connect(db_path: str | None = None):
    path = db_path or DEFAULT_DB_PATH
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()


def upsert(account: Account, db_path: str | None = None) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO accounts (
                domain, company_name, branch_count,
                recent_press_json, hiring_signals_json, tech_signals_json,
                icp_score, score_reasoning, brief, cold_email_draft,
                next_best_action, enriched_at, enrichment_failed
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(domain) DO UPDATE SET
                company_name = excluded.company_name,
                branch_count = excluded.branch_count,
                recent_press_json = excluded.recent_press_json,
                hiring_signals_json = excluded.hiring_signals_json,
                tech_signals_json = excluded.tech_signals_json,
                icp_score = excluded.icp_score,
                score_reasoning = excluded.score_reasoning,
                brief = excluded.brief,
                cold_email_draft = excluded.cold_email_draft,
                next_best_action = excluded.next_best_action,
                enriched_at = excluded.enriched_at,
                enrichment_failed = excluded.enrichment_failed
            """,
            (
                account.domain,
                account.company_name,
                account.branch_count,
                json.dumps([n.model_dump(mode="json") for n in account.recent_press]),
                json.dumps([j.model_dump(mode="json") for j in account.hiring_signals]),
                json.dumps(account.tech_signals),
                account.icp_score,
                account.score_reasoning,
                account.brief,
                account.cold_email_draft,
                account.next_best_action,
                account.enriched_at.isoformat(),
                int(account.enrichment_failed),
            ),
        )


def list_accounts(db_path: str | None = None) -> list[Account]:
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM accounts ORDER BY icp_score DESC"
        ).fetchall()

    out: list[Account] = []
    for row in rows:
        out.append(
            Account(
                domain=row["domain"],
                company_name=row["company_name"],
                branch_count=row["branch_count"],
                recent_press=[NewsItem.model_validate(n) for n in json.loads(row["recent_press_json"])],
                hiring_signals=[JobPosting.model_validate(j) for j in json.loads(row["hiring_signals_json"])],
                tech_signals=json.loads(row["tech_signals_json"]),
                icp_score=row["icp_score"],
                score_reasoning=row["score_reasoning"],
                brief=row["brief"],
                cold_email_draft=row["cold_email_draft"],
                next_best_action=row["next_best_action"],
                enriched_at=datetime.fromisoformat(row["enriched_at"]),
                enrichment_failed=bool(row["enrichment_failed"]),
            )
        )
    return out
