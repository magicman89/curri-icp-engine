# Next.js — Curri ICP Engine public demo

Tiny Next.js app that reads `public/accounts.json` and renders the ranked list. Deployed to Vercel.

## Setup

```bash
cd nextjs
npm install
# After running the Python pipeline, export the JSON:
npm run import-data
npm run dev          # http://localhost:3000/curri
```

## Deploy to Vercel

```bash
npm i -g vercel
vercel               # follow prompts; takes ~30 seconds
vercel --prod        # promote to production once happy
```

Result: `https://<your-project>.vercel.app/curri`

Use this URL on your phone during the interview as a "live demo I can also pull up on a phone."

## Data sync

The app reads from `public/accounts.json`. Re-export after each Python pipeline run:

```bash
# from repo root
python -c "import json, sys; sys.path.insert(0, 'src'); from curri_icp import db; \
  data = [{'domain': a.domain, 'company_name': a.company_name, 'branch_count': a.branch_count, \
  'icp_score': a.icp_score, 'score_reasoning': a.score_reasoning, 'brief': a.brief, \
  'cold_email_draft': a.cold_email_draft, 'next_best_action': a.next_best_action, \
  'press_count': len(a.recent_press), 'hiring_count': len(a.hiring_signals), \
  'tech_signals': a.tech_signals} for a in db.list_accounts()]; \
  json.dump(data, open('nextjs/public/accounts.json', 'w'), indent=2)"
```

Add a Makefile target `make export-web` that wraps that one-liner.
