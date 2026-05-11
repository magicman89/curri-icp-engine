"""CLI entry point. `python -m curri_icp.cli run --limit 30`."""

from __future__ import annotations

import asyncio
import logging

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from . import db, pipeline

load_dotenv()

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@app.command()
def run(
    seed_csv: str = typer.Option("data/seed_accounts.csv", help="Path to seed accounts CSV"),
    limit: int | None = typer.Option(None, help="Process only first N accounts"),
    use_fixtures: bool = typer.Option(False, help="Use cached agent results (instant demo)"),
    verbose: bool = typer.Option(False, "-v", "--verbose"),
):
    """Run the full pipeline: scrape → score → persist."""
    _setup_logging(verbose)
    console.print(f"[bold cyan]Curri ICP Engine[/bold cyan] — running on {seed_csv}")
    if use_fixtures:
        console.print("[dim]using cached agent results[/dim]")

    accounts = asyncio.run(
        pipeline.run_many(seed_csv=seed_csv, limit=limit, use_cache=use_fixtures)
    )

    table = Table(title=f"Top accounts by ICP score ({len(accounts)} total)")
    table.add_column("Score", justify="right", style="bold")
    table.add_column("Company")
    table.add_column("Branches", justify="right")
    table.add_column("Press", justify="right")
    table.add_column("Hires", justify="right")
    table.add_column("NBA")

    for a in sorted(accounts, key=lambda x: x.icp_score, reverse=True)[:10]:
        score_color = "green" if a.icp_score >= 70 else "yellow" if a.icp_score >= 50 else "red"
        table.add_row(
            f"[{score_color}]{a.icp_score:.0f}[/{score_color}]",
            a.company_name,
            str(a.branch_count) if a.branch_count else "—",
            str(len(a.recent_press)),
            str(len(a.hiring_signals)),
            a.next_best_action[:60],
        )
    console.print(table)
    console.print(f"\n[bold green]✓[/bold green] CSV at data/accounts.csv")
    console.print(f"[bold green]✓[/bold green] DB at data/accounts.db")
    console.print(f"[bold green]✓[/bold green] Run [cyan]make dashboard[/cyan] to launch Streamlit")


@app.command(name="show")
def show_top(n: int = typer.Option(10, help="Top N to show")):
    """Show top N accounts from the SQLite cache."""
    accounts = db.list_accounts()
    table = Table(title=f"Top {n} by ICP score")
    table.add_column("Rank", justify="right")
    table.add_column("Score", justify="right", style="bold")
    table.add_column("Company")
    table.add_column("Brief")
    for i, a in enumerate(accounts[:n], 1):
        table.add_row(str(i), f"{a.icp_score:.0f}", a.company_name, a.brief[:80] + "…")
    console.print(table)


@app.command(name="load-fixtures")
def load_fixtures(
    path: str = typer.Option("data/fixtures/accounts.json", help="Path to fixtures JSON"),
):
    """Load pre-built Account fixtures into SQLite. No API key required.

    Use this for the no-network demo path: it populates data/accounts.db
    and data/accounts.csv from the hand-curated fixtures file so the
    Streamlit dashboard works immediately.
    """
    import json as _json
    from pathlib import Path as _Path
    from .models import Account

    fixtures_path = _Path(path)
    if not fixtures_path.exists():
        console.print(f"[red]✗[/red] fixtures file not found: {path}")
        raise typer.Exit(code=1)

    raw = _json.loads(fixtures_path.read_text())
    accounts = [Account.model_validate(item) for item in raw]

    for a in accounts:
        db.upsert(a)

    # Also export the CSV
    csv_path = _Path("data/accounts.csv")
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    import csv as _csv
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = _csv.writer(f)
        w.writerow([
            "icp_score", "domain", "company_name", "branch_count",
            "press_count", "hiring_count", "tech_signals",
            "score_reasoning", "brief", "cold_email_draft", "next_best_action",
        ])
        for a in sorted(accounts, key=lambda x: x.icp_score, reverse=True):
            w.writerow([
                f"{a.icp_score:.1f}", a.domain, a.company_name,
                a.branch_count if a.branch_count is not None else "",
                len(a.recent_press), len(a.hiring_signals),
                "; ".join(a.tech_signals),
                a.score_reasoning, a.brief, a.cold_email_draft, a.next_best_action,
            ])

    table = Table(title=f"Loaded {len(accounts)} accounts from fixtures")
    table.add_column("Score", justify="right", style="bold")
    table.add_column("Company")
    table.add_column("Next action")
    for a in sorted(accounts, key=lambda x: x.icp_score, reverse=True)[:10]:
        color = "green" if a.icp_score >= 70 else "yellow" if a.icp_score >= 50 else "red"
        table.add_row(
            f"[{color}]{a.icp_score:.0f}[/{color}]",
            a.company_name,
            a.next_best_action[:60],
        )
    console.print(table)
    console.print(f"\n[bold green]✓[/bold green] SQLite at data/accounts.db")
    console.print(f"[bold green]✓[/bold green] CSV at data/accounts.csv")
    console.print(f"[bold green]✓[/bold green] Run [cyan]make dashboard[/cyan] to launch Streamlit")


if __name__ == "__main__":
    app()
