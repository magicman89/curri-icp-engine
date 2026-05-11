# Curri Account Operations Agent

> AI-native ICP scoring + outreach pipeline built specifically for Curri's go-to-market motion.
> Built by **Michael Blasche** for the Curri GTM Engineer interview, May 2026.

**Live demo:** _coming Sunday once Vercel deploy is up_
**Walkthrough Loom:** _coming Sunday_
**Author:** Michael Blasche · `blasche.michael@gmail.com` · [BullSpot.app](https://bullspot.app)

---

## What this is

A working prototype that ingests construction-supply company domains and produces, for each one:

1. **ICP score** (0–100) with explicit reasoning
2. **One-paragraph account brief** ready for an AE to read before a call
3. **Three-line cold email draft** referencing a specific signal
4. **Next-best-action recommendation**

It does this end-to-end with **public-web scraping + a Claude agent** — no Apollo, no Clay, no paid enrichment. Architecture is a drop-in replacement for paid tools when budget is added.

Output ships to three layers, mapping directly to Curri's actual GTM stakeholders:

| Layer | Audience | Purpose |
|---|---|---|
| `accounts.csv` | Field AEs | Hand-them-a-sheet workflow |
| Streamlit dashboard | RevOps | Pipeline-health view, regenerate briefs on demand |
| Next.js / Vercel | Public / leadership | Polished demo of the agent's output |
| `n8n/curri_icp_workflow.json` | Curri's workflow stack | Drop-in n8n flow that runs the same pipeline |

## Why this build

Read the [Curri GTM Engineer JD](https://curri.com) and you see four explicit signals about what they want shipped:

- "**Demonstrable, hands-on experience shipping production-grade AI work** — Claude/LLM agents, AI-powered automations, or workflow systems that drove measurable results."
- "**AI-powered workflows and automations using Claude/LLM agents and workflow platforms (n8n, Make, Zapier)**"
- "**Solve internal customer pain points for the field team**"
- "**Self-service reporting and dashboards**"

This prototype is one Saturday-Sunday of work that hits all four. It's structured to be the literal Day 1 deliverable a GTM Engineer would ship at Curri.

## Architecture

```
   data/seed_accounts.csv  (30 hand-picked construction suppliers)
            │
            ▼
   ┌──────────────────────────────────────┐
   │   src/curri_icp/scrapers/            │   asyncio + httpx
   │   • branches.py  (store-locator)     │
   │   • press.py     (Google News)       │
   │   • hiring.py    (careers page)      │
   │   • tech.py      (page text scan)    │
   └──────────────┬───────────────────────┘
                  ▼
   ┌──────────────────────────────────────┐
   │   src/curri_icp/agent/scorer.py      │
   │   Claude with structured JSON output │
   │   • icp_score + reasoning            │
   │   • account_brief                    │
   │   • cold_email_draft                 │
   │   • next_best_action                 │
   └──────────────┬───────────────────────┘
                  ▼
   ┌──────────────────────────────────────┐
   │   SQLite cache  (data/accounts.db)   │
   │   CSV export    (data/accounts.csv)  │
   └──────────┬───────────────────────────┘
              │
       ┌──────┴────────────┐
       ▼                   ▼
   streamlit_app.py    nextjs/ (Vercel)
```

## Quick start

```bash
# 1. Install (creates venv, installs deps)
make install

# 2. Demo with zero config — no API key needed
make demo                    # loads 30 pre-built scored accounts into SQLite
make dashboard               # Streamlit on http://localhost:8501

# 3. (Optional) Run the pipeline live against the web
cp .env.example .env         # add your ANTHROPIC_API_KEY
make run-live                # ~5 min for 30 accounts, real scraping + agent calls

# 4. Deploy the public demo
cd nextjs && npm install && vercel
```

**`make demo` is the path Monday morning.** It loads 30 hand-curated, fully-scored construction-supply accounts (ABC Supply, Beacon, Ferguson, Grainger, Hajoca, Winsupply, Johnstone, etc.) from `data/fixtures/accounts.json` into SQLite in under a second. Zero network, zero API spend, zero risk of a broken scraper mid-demo. Then `make dashboard` shows them in Streamlit. Use `make run-live` only when you want to prove the live pipeline works.

## Demo flow (5 minutes for the interview)

1. **0:00–0:30** — Open `data/accounts.csv`. Point at the top 5 ranked companies. "These are real construction suppliers I scraped this weekend, scored against Curri's ICP."
2. **0:30–2:00** — Open Streamlit. Filter to score > 70. Click one. Walk through the brief and the cold email. Click "regenerate" to show the Claude agent live.
3. **2:00–3:30** — Open n8n. Show the parallel workflow file imported. "Same pipeline as a workflow — this is how it would live inside Curri's stack."
4. **3:30–4:30** — Open the Vercel deployment on phone. "Public version — the same data, served as a marketing-grade artifact for leadership reviews."
5. **4:30–5:00** — Walk to whiteboard. Sketch how it bolts onto Salesforce + HubSpot: scrapers stay, agent calls a HubSpot custom property `curri_icp_score`, n8n routes any score >= 80 to a Slack channel + creates a Salesforce task. Two integration calls, that's it.

## Trade-offs (questions they'll ask)

| Choice | Trade-off | Why this way |
|---|---|---|
| Public scraping vs Clay/Apollo | Lower data fidelity (~70% of paid coverage) | $0 budget; module-swap to Clay is a one-file change in `scrapers/` |
| Streamlit AND Next.js | Double work | Different audiences. Streamlit = RevOps internal. Next.js = leadership / public. |
| Direct Claude API in pipeline + parallel n8n JSON | Two implementations of one logic | Pipeline runs the direct call (faster). n8n JSON is shipped as proof-of-fluency artifact. In production, the n8n version would be the runtime. |
| SQLite cache | Not production-grade | Demo reliability >> production. Postgres is the production path. |
| Single-shot agent | Less robust than multi-step | One call is faster + cheaper. Multi-step (research → score → write → review) is the next iteration. |

## What I'd build next

- Replace scrapers with Clay or Apollo when budget exists (1-day swap)
- HubSpot custom-property push + Salesforce task creation (n8n nodes already exist)
- Slack alert on any new domain crossing score = 80
- Agent eval: human-rate 50 accounts, measure score-agreement
- Continuous monitoring: re-run weekly, surface delta-signals (new branch open, new logistics hire)

## File layout

```
curri-icp-engine/
├── README.md                          # this file
├── DESIGN.md                          # full system design + rationale
├── Makefile                           # demo / run-live / dashboard / clean
├── requirements.txt
├── .env.example
├── data/
│   ├── seed_accounts.csv              # 30 construction supply companies
│   └── fixtures/                      # cached scraper output for demo
├── src/curri_icp/
│   ├── models.py                      # Pydantic Account, NewsItem, JobPosting
│   ├── db.py                          # SQLite layer
│   ├── pipeline.py                    # orchestrator
│   ├── cli.py                         # CLI entry
│   ├── scrapers/
│   │   ├── base.py                    # shared async HTTP client
│   │   ├── branches.py                # store-locator scraper
│   │   ├── press.py                   # Google News RSS
│   │   ├── hiring.py                  # careers-page scraper
│   │   └── tech.py                    # tech-stack signal scanner
│   └── agent/
│       └── scorer.py                  # Claude scoring + drafting agent
├── streamlit_app.py
├── n8n/
│   └── curri_icp_workflow.json        # parallel n8n flow
├── nextjs/                            # Vercel deployment
│   ├── package.json
│   └── app/curri/page.tsx
└── tests/
    └── test_scorer.py                 # agent regression test
```
