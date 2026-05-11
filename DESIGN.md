# Curri Account Ops Agent — System Design

**Author:** Michael Blasche
**Date:** 2026-05-09
**Context:** Weekend prototype for the Curri GTM Engineer interview

---

## 1. Requirements

### Functional
- Ingest a list of construction-supply company domains as input (CSV or webapp paste-in)
- Enrich each domain with public-web ICP signals: branch count, recent press, hiring signals, tech-stack hints
- Run a Claude agent against the signals to produce: ICP score (0–100), score reasoning, account brief, cold-email draft, next-best action
- Output to three surfaces: CSV/Sheet, Streamlit dashboard, Next.js/Vercel webapp
- Ship a parallel n8n workflow JSON as a second artifact

### Non-functional
- End-to-end run for 50 accounts: under 5 minutes
- Zero paid-API spend (no Apollo, Clay, ZoomInfo)
- Pre-cached fixtures so the live laptop demo never depends on network reliability
- Self-contained: `git clone && make demo` works on a fresh machine
- Reproducible scores (cache the agent calls; same input → same output)

### Constraints
- 16 hours of solo build time (Sat + Sun)
- Public-web scraping only
- No production-grade infra commitments — this is a prototype

---

## 2. High-Level Design

### Component diagram

```
   ┌───────────────────────────────────┐
   │   Input layer                     │
   │   data/seed_accounts.csv          │
   │   (30 hand-picked constr. supply) │
   └──────────────┬────────────────────┘
                  ▼
   ┌───────────────────────────────────┐
   │   Scraper layer (parallel async)  │
   │   • branches.py                   │
   │   • press.py                      │
   │   • hiring.py                     │
   │   • tech.py                       │
   └──────────────┬────────────────────┘
                  ▼
   ┌───────────────────────────────────┐
   │   Agent layer                     │
   │   agent/scorer.py                 │
   │   single Claude call, JSON output │
   └──────────────┬────────────────────┘
                  ▼
   ┌───────────────────────────────────┐
   │   Persistence                     │
   │   SQLite cache (accounts.db)      │
   │   CSV export                      │
   └──────────┬────────────────────────┘
              │
       ┌──────┴──────────┬──────────────────┐
       ▼                 ▼                  ▼
   Streamlit         Next.js / Vercel    n8n JSON
   (RevOps)          (public demo)       (workflow proof)
```

### Data flow

1. CLI reads `seed_accounts.csv`
2. For each domain, `pipeline.run_one()`:
   1. Fan out 4 scrapers in parallel via `asyncio.gather`
   2. Assemble a `RawSignals` envelope
   3. Pass to `agent.score(signals) → ICPScoreResult`
   4. Build the full `Account` record
   5. Upsert into SQLite + append to CSV
3. Streamlit reads from SQLite live; Next.js consumes a static JSON export

### API contracts

The agent boundary is the only structured contract:

```python
# Agent input
class RawSignals(BaseModel):
    domain: str
    company_name: str
    branch_count: int | None
    recent_press: list[NewsItem]      # max 5
    hiring_signals: list[JobPosting]  # max 10
    tech_signals: list[str]
    notes: str = ""                   # any free-form scraper notes

# Agent output (Claude returns valid JSON matching this schema)
class ICPScoreResult(BaseModel):
    icp_score: float                  # 0-100
    score_reasoning: str              # 2-4 sentences
    brief: str                        # 1 paragraph, 60-100 words
    cold_email_draft: str             # 3 lines
    next_best_action: str             # one specific action
```

### Storage choice

**SQLite** for the prototype. One table `accounts` keyed on `domain`. Reasons:
- Zero setup
- Fits in the repo for demo reproducibility
- Good enough for ~10K rows (way more than the demo needs)
- Streamlit reads directly via stdlib

**Production path:** Postgres + a `gtm_accounts` table mirroring the SQLite schema. Migration is a one-day swap.

---

## 3. Deep Dive

### Scrapers

Each scraper is an async function with this signature:

```python
async def scrape(client: httpx.AsyncClient, domain: str) -> ScraperResult
```

Common base in `scrapers/base.py`:
- Shared `httpx.AsyncClient` with sane timeouts (15s) and rotating user-agents
- Retry once with exponential backoff on 5xx
- Returns `ScraperResult(ok: bool, data: Any, error: str | None)`

**branches.py** — heuristic store-locator detection:
1. Fetch homepage, look for links containing `locations`, `stores`, `branches`, `find-a-store`
2. Fetch the locator page
3. Count via two methods: regex over zip codes, count of repeated `<li>` / map markers
4. Reconcile to a single number (max of methods)

**press.py** — Google News RSS query:
1. Build a query: `site:domain OR "company_name"` for the last 90 days
2. Parse top 5 headlines via `feedparser`
3. Score each as `expansion`, `funding`, `hiring`, `partnership`, `other`

**hiring.py** — careers page scraper:
1. Find careers URL via common patterns (`/careers`, `/jobs`, `/work-with-us`)
2. Pull job listings (heuristic: count `<a>` tags inside known job-board widgets)
3. Filter to logistics-relevant titles (regex: `logistics|fleet|warehouse|distribution|delivery|driver|operations manager`)
4. Return up to 10 matched titles

**tech.py** — tech stack signal scan:
1. Fetch homepage HTML
2. Search for substrings indicating logistics platform incumbents: `dispatchtrack`, `onfleet`, `bringg`, `routific`, `fleet complete`, `samsara`
3. Search for general logistics tech: `tms`, `wms`, `route optimization`
4. Return all matches with context

### Agent — `agent/scorer.py`

Single Claude call. Model: `claude-sonnet-4-6`. Structured output via JSON mode (response_format with schema).

**System prompt** encodes Curri's value prop:

> You are a GTM analyst for Curri, a B2B logistics platform that provides on-demand same-day delivery for construction and industrial supplies via a nationwide fleet of cars, trucks, and flatbeds. Curri's ICP is multi-location construction supply distributors, hardware chains, plumbing/electrical/HVAC supply houses, and industrial distributors who currently rely on owned trucks or third-party couriers and would benefit from on-demand fleet flexibility. Score accounts 0-100 against this ICP. Heavy weight on: number of branches (more = more delivery volume), recent expansion press (in-market signal), hiring of logistics/fleet/warehouse roles (active operations growth), and absence of competitor logistics platform in their tech stack.

**User prompt** includes the `RawSignals` JSON.

**Caching:** SHA-256 hash of input → cache key. If cached, skip API call. Saves $$ on re-runs and makes demo deterministic.

### Pipeline orchestration

```python
async def run_one(client, domain) -> Account:
    branches, press, hiring, tech = await asyncio.gather(
        branches.scrape(client, domain),
        press.scrape(client, domain),
        hiring.scrape(client, domain),
        tech.scrape(client, domain),
        return_exceptions=True,
    )
    raw = build_signals(domain, branches, press, hiring, tech)
    score = await agent.score(raw)
    return build_account(raw, score)
```

Concurrency limit: 5 domains in flight at once (`asyncio.Semaphore`). Polite to the target sites, fast enough for the demo.

### Error handling

- Any scraper failure → log warning, set field to `None`, agent receives a "missing signals" prompt
- Agent failure → log error, retry once with exponential backoff, then mark account `enrichment_failed=True` and store partial signals
- Network timeout: 15s per scraper, 30s total per account, 5 min per pipeline run

---

## 4. Scale and Reliability

This is a prototype. But here's how it would scale (have these answers ready):

### To 1,000 accounts/day
- Same pipeline, run on cron (n8n schedule node, or `apscheduler`)
- Concurrency up to 20
- Move SQLite → Postgres with a `last_enriched_at` column for change detection

### To 100K accounts/day
- Decouple scrapers from agent: scrapers publish to SQS/Redis queue, agent workers pull
- Agent calls in batched form (multiple accounts per Claude call to amortize prompt cost)
- Cache invalidation: re-enrich on signal-change events (new press, new job posting) rather than full re-scrapes

### Failover and redundancy
- Fixtures in `data/fixtures/` ensure demo never breaks even with no network
- Scraper failures are localized — one bad domain doesn't kill the run
- Agent calls are idempotent + cached

### Monitoring (production)
- Per-scraper success rate
- Per-domain age of last successful enrichment
- Agent score distribution drift over time (alert if average score moves > 1σ)
- Cache hit rate

---

## 5. Trade-off Analysis

| Decision | Alternative | Chose this because |
|---|---|---|
| Public scraping over Clay/Apollo | Pay for enrichment | $0 budget. Module structure makes Clay a 1-file swap. |
| Streamlit AND Next.js | Pick one | Streamlit demos data fluency to RevOps. Next.js demos polish to leadership. Both are short. |
| Direct Claude API + n8n JSON | Run only via n8n | Direct API is faster to build and debug. n8n JSON ships as proof of n8n fluency. Either can be the runtime. |
| SQLite | Postgres + Docker | SQLite is one file, runs anywhere, demo-perfect. Postgres is documented as the production path. |
| Single-shot agent | Multi-step research → score → write | Single shot is 1/3 the cost and latency. Multi-step is documented as the next iteration. |
| Cache by input hash | Always re-call | Demo determinism + cost control. Bust cache by deleting `data/cache/`. |
| Pydantic models throughout | Plain dicts | Type safety, free JSON schema for the agent contract, IDE autocomplete |

### What I'd revisit as the system grows

1. **Scrapers → first-class data providers.** Clay or Apollo for contacts, plus retain a fallback scraper layer for niche signals (regional supply houses don't show up in Apollo).
2. **Agent eval harness.** Human-rate 50 accounts, measure score-agreement, build a regression suite.
3. **CRM push.** HubSpot custom property (`curri_icp_score`) + Salesforce task creation when score crosses a threshold.
4. **Signal monitoring loop.** Re-scrape weekly, alert on deltas (new branch open, new logistics hire, competitor logistics platform appearing/disappearing).
5. **Multi-step agent.** Research → score → draft → self-review pass for the cold email.
6. **Production runtime move to n8n.** Right now n8n is a parallel artifact; in production it becomes the canonical runtime.

---

## Appendix A — Curri ICP scoring rubric (encoded in agent prompt)

| Signal | Weight | Interpretation |
|---|---|---|
| Branch count > 10 | +30 | Multi-location = high delivery volume |
| Branch count 3–10 | +20 | Mid-market sweet spot |
| Branch count < 3 | +5 | Lower priority unless other signals strong |
| Recent expansion press (last 6 mo) | +25 | In-market signal |
| Logistics/fleet hire (last 90 days) | +20 | Active ops growth |
| No competitor logistics platform mentioned | +15 | Greenfield opportunity |
| Competitor platform mentioned | -10 | Existing solution, harder displacement |
| Industrial supply / construction supply / hardware vertical | +10 | Direct ICP match |
| Adjacent vertical (HVAC, plumbing, electrical supply) | +5 | Fits Curri's expanded ICP |

Final score is bounded `[0, 100]`. Reasoning must explicitly cite the signals used.
