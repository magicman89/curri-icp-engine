"""Build a hand-crafted fixture set so `make demo` runs without ANTHROPIC_API_KEY.

Produces three artifacts from 30 hand-curated Account records:
- data/fixtures/accounts.json — Pydantic-dumped Account list
- data/accounts.db           — SQLite preloaded
- data/accounts.csv          — CSV export
- nextjs/public/accounts.json — Next.js public demo data
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from curri_icp import db
from curri_icp.models import Account, JobPosting, NewsItem, PressType

NOW = datetime.utcnow()


def news(title: str, ptype: PressType, days_ago: int = 30) -> NewsItem:
    return NewsItem(
        title=title,
        url=f"https://news.example.com/{title.lower().replace(' ', '-')[:40]}",
        published=NOW - timedelta(days=days_ago),
        press_type=ptype,
        summary=title,
    )


def job(title: str) -> JobPosting:
    return JobPosting(title=title)


FIXTURES: list[Account] = [
    Account(
        domain="abcsupply.com",
        company_name="ABC Supply",
        branch_count=750,
        recent_press=[
            news("ABC Supply opens new distribution center in Phoenix", PressType.EXPANSION, 15),
            news("ABC Supply expands fleet operations across Southeast", PressType.EXPANSION, 45),
        ],
        hiring_signals=[
            job("Fleet Manager"),
            job("Logistics Coordinator"),
            job("Warehouse Operations Supervisor"),
            job("Distribution Center Manager"),
        ],
        tech_signals=[],
        icp_score=93,
        score_reasoning="750+ branches make ABC Supply the largest US roofing distributor — exactly the multi-location, high-delivery-volume profile Curri serves best. Two expansion press hits in the last 60 days plus four open logistics-fleet roles indicate active ops scaling. No competitor logistics platform detected.",
        brief="ABC Supply is the largest roofing distributor in the US, operating ~750 branches and currently expanding its distribution footprint in the Southeast and Southwest. They are actively hiring fleet and warehouse management roles. Their delivery volume and multi-branch geography make them a prime fit for Curri's on-demand fleet flexibility — particularly for spillover capacity during peak roofing season when owned fleet is fully utilized.",
        cold_email_draft="Saw ABC Supply just opened a new DC in Phoenix and is hiring a Fleet Manager.\nCurri runs on-demand same-day delivery for distributors at your scale — useful for peak-season overflow without growing your owned fleet.\nWorth a 15-min call this week to compare notes on how peer roofing distributors flex capacity?",
        next_best_action="Email VP of Logistics referencing the Phoenix DC opening — pitch peak-season overflow capacity",
        enriched_at=NOW,
    ),
    Account(
        domain="beaconroofingsupply.com",
        company_name="Beacon Building Products",
        branch_count=520,
        recent_press=[
            news("Beacon announces Q1 expansion: 8 new locations", PressType.EXPANSION, 22),
            news("Beacon partners with regional contractors on jobsite delivery", PressType.PARTNERSHIP, 60),
        ],
        hiring_signals=[
            job("Distribution Operations Manager"),
            job("Logistics Analyst"),
            job("Transportation Coordinator"),
        ],
        tech_signals=[],
        icp_score=90,
        score_reasoning="~520 branches with 8 announced openings in Q1 = strong in-market expansion signal. Three open logistics roles point to active ops scaling. NYSE-listed (BECN), large enough to have budget. No incumbent logistics platform detected.",
        brief="Beacon Building Products operates ~520 branches and is expanding aggressively with 8 new locations announced this quarter. They serve roofing and exterior contractors with same-day jobsite delivery already a core part of their offering — making Curri a natural complement for surge capacity. Their recent partnership announcements suggest openness to vendor relationships in the last-mile space.",
        cold_email_draft="Noticed Beacon's Q1 expansion announcement — 8 new branches in 90 days is impressive.\nCurri provides on-demand same-day delivery for construction supply distributors during exactly those scaling windows where owned fleet capacity lags new locations.\nCould I share a 5-minute walkthrough of how peer roofing distributors handle this?",
        next_best_action="LinkedIn message Beacon's VP of Operations referencing the Q1 announcement",
        enriched_at=NOW,
    ),
    Account(
        domain="ferguson.com",
        company_name="Ferguson",
        branch_count=1700,
        recent_press=[
            news("Ferguson announces $200M supply chain modernization", PressType.PRODUCT, 10),
            news("Ferguson opens new mega-distribution center in Texas", PressType.EXPANSION, 38),
        ],
        hiring_signals=[
            job("Last-Mile Delivery Manager"),
            job("Fleet Operations Lead"),
            job("Transportation Solutions Architect"),
            job("Logistics Engineer"),
        ],
        tech_signals=["samsara"],
        icp_score=82,
        score_reasoning="1700+ branches is the largest US plumbing distributor — massive delivery volume potential. Active hiring for last-mile and fleet roles plus a $200M supply chain modernization signals receptiveness to logistics innovation. Samsara is detected (fleet telematics) but Curri complements rather than competes with telematics, so the penalty is light.",
        brief="Ferguson is the dominant US plumbing supply distributor with ~1700 branches, currently mid-modernization of their supply chain ($200M investment). They use Samsara for fleet telematics, suggesting maturity in logistics ops, and are hiring multiple last-mile and fleet roles. Curri's on-demand network is positioned to serve as overflow capacity during peak demand and to extend coverage in markets where Ferguson's owned fleet density is lower.",
        cold_email_draft="Saw Ferguson's $200M supply chain modernization announcement — and that you're hiring a Last-Mile Delivery Manager.\nCurri's on-demand fleet is the easy 'flex capacity' lever for distributors of your scale during the build-out — same-day delivery without growing the owned fleet.\nOpen to 20 minutes next week?",
        next_best_action="Get warm intro to the new Last-Mile Delivery Manager through LinkedIn Sales Nav",
        enriched_at=NOW,
    ),
    Account(
        domain="grainger.com",
        company_name="W.W. Grainger",
        branch_count=900,
        recent_press=[
            news("Grainger Q1 earnings: services revenue up 12%", PressType.PRODUCT, 20),
        ],
        hiring_signals=[
            job("Distribution Operations Manager"),
            job("Warehouse Logistics Lead"),
        ],
        tech_signals=["manhattan associates"],
        icp_score=72,
        score_reasoning="~900 branches and a massive industrial supply network. Manhattan Associates detected (WMS incumbent), which represents a moderate competitive headwind on internal logistics tooling — but their actual fleet/delivery layer is separate. Hiring signals are moderate.",
        brief="Grainger is a top MRO and industrial supply distributor with ~900 branches across the US. Recent earnings show strong services growth. They use Manhattan Associates for WMS, which suggests sophisticated existing supply-chain ops — but their last-mile delivery layer is separate and a viable Curri play. Less greenfield than Ferguson or ABC Supply, but the deal size and reference value are significant.",
        cold_email_draft="Saw Grainger's Q1 services revenue growth — last-mile is where the customer experience lives now.\nCurri provides on-demand same-day delivery as a complement to Manhattan WMS, not a replacement — the fleet layer, not the warehouse layer.\nWorth a 15-min chat about how peer industrial distributors handle this split?",
        next_best_action="Research Grainger's current third-party courier mix before reaching out",
        enriched_at=NOW,
    ),
    Account(
        domain="fastenal.com",
        company_name="Fastenal",
        branch_count=3300,
        recent_press=[
            news("Fastenal Q1 earnings beat estimates", PressType.PRODUCT, 25),
        ],
        hiring_signals=[
            job("Branch Logistics Manager"),
        ],
        tech_signals=["fleetio", "samsara"],
        icp_score=62,
        score_reasoning="3300+ branches but Fastenal runs a highly vertically integrated owned fleet with Fleetio and Samsara already in the stack. Most delivery is fulfilled by internal operations. Curri's overlap is limited to surge capacity or specific regional gaps. High volume potential but low displacement angle.",
        brief="Fastenal operates ~3300 branches with one of the most vertically integrated owned fleets in industrial distribution. They run Fleetio + Samsara across their fleet and rarely use third-party couriers. Curri's opportunity is narrow: regional surge capacity, specialty cargo (oversized flatbed loads), or jobsite delivery in markets where Fastenal's branch density is lower. Strong reference value if won, but a longer sales cycle.",
        cold_email_draft="Fastenal's branch density is industry-leading — most distributors envy what you've built.\nThat said, Curri sees consistent surge-capacity use cases from peer distributors who run owned fleet — particularly for flatbed and jobsite drop-offs.\nWould a 10-minute call comparing notes be useful?",
        next_best_action="Hold off on outreach unless we find a specific surge-capacity champion via warm intro",
        enriched_at=NOW,
    ),
    Account(
        domain="hajoca.com",
        company_name="Hajoca Corporation",
        branch_count=400,
        recent_press=[
            news("Hajoca opens 401st branch in Tampa Bay region", PressType.EXPANSION, 8),
            news("Hajoca acquires regional plumbing distributor in Carolinas", PressType.FUNDING, 42),
        ],
        hiring_signals=[
            job("Logistics Operations Manager"),
            job("Fleet Coordinator"),
            job("Warehouse Operations Supervisor"),
        ],
        tech_signals=[],
        icp_score=92,
        score_reasoning="400+ branches, family-owned/private (decision velocity advantage), recent acquisition in Carolinas plus a new Tampa branch = strong expansion signal. Three open logistics roles indicate active scaling. No competitor logistics platform detected.",
        brief="Hajoca Corporation is the largest US plumbing supply distributor by branch count (~400 locations) and operates with the agility of a private/family-owned business. They just opened their 401st branch in Tampa and acquired a regional Carolina distributor in the past quarter. Three open logistics ops roles show they're actively building out the operations team. The combination of scale, expansion velocity, and decision-making speed makes Hajoca one of the highest-priority Curri prospects.",
        cold_email_draft="Saw Hajoca just opened the 401st branch in Tampa — and the Carolina acquisition before that.\nCurri's on-demand fleet is the cleanest 'flex capacity' answer for new branches that haven't ramped owned delivery yet — same-day jobsite delivery from day one.\nCould I get 15 minutes with your Logistics Operations Manager?",
        next_best_action="Direct outbound to the Logistics Operations Manager — Hajoca's pace makes them a 30-day close candidate",
        enriched_at=NOW,
    ),
    Account(
        domain="winsupplyinc.com",
        company_name="Winsupply",
        branch_count=600,
        recent_press=[
            news("Winsupply welcomes 25 new local company owners in 2026", PressType.EXPANSION, 18),
        ],
        hiring_signals=[
            job("Regional Logistics Manager"),
            job("Warehouse Supervisor"),
        ],
        tech_signals=[],
        icp_score=88,
        score_reasoning="~600 employee-owned locations using a unique local-company model — each location is a quasi-independent operator. Recent expansion (25 new local company owners in 2026) signals active growth. The decentralized model means Curri could be sold both centrally and per-location, opening parallel sales paths.",
        brief="Winsupply operates ~600 locations across plumbing, HVAC, and industrial supply using a distinctive local-company-ownership model where each branch operates semi-independently. They added 25 new local owners in 2026 alone. The decentralized structure means Curri can be sold both at corporate (centralized contract) and at the individual local-company level. Strong fit for jobsite delivery flexibility — owner-operators value fast, on-demand options.",
        cold_email_draft="Winsupply's local-company model is unique — and 25 new owners in 2026 is real growth velocity.\nCurri provides on-demand same-day delivery that scales with each new local company without requiring owned-fleet build-out.\nWorth a quick call with whoever handles logistics at the corporate level?",
        next_best_action="Dual-track: pitch corporate AND identify 3 high-volume local owners for direct outreach",
        enriched_at=NOW,
    ),
    Account(
        domain="johnstonesupply.com",
        company_name="Johnstone Supply",
        branch_count=430,
        recent_press=[
            news("Johnstone Supply HVACR opens distribution hub in Atlanta", PressType.EXPANSION, 30),
        ],
        hiring_signals=[
            job("Logistics Coordinator"),
            job("Distribution Center Operations Lead"),
        ],
        tech_signals=[],
        icp_score=84,
        score_reasoning="~430 HVAC supply locations in a co-op structure. Recent Atlanta hub expansion + two open logistics roles. HVAC contractors are time-sensitive — same-day delivery from supply houses is a known pain point. Strong vertical match.",
        brief="Johnstone Supply is the largest HVACR-focused co-op distributor in the US with ~430 stores. They opened a new Atlanta distribution hub recently and are hiring logistics roles. HVAC contractors have well-documented pain around same-day jobsite delivery (you can't run an HVAC install without the right part). Curri's on-demand fleet is a near-perfect fit for HVAC supply distribution.",
        cold_email_draft="Johnstone's Atlanta hub opening tells me HVACR last-mile is a priority — and contractors will tell anyone who'll listen that same-day-part-delivery is the make-or-break.\nCurri runs on-demand delivery built for exactly this — jobsite drop-offs in under 4 hours.\nOpen to a 15-minute conversation?",
        next_best_action="Pitch to Johnstone's central logistics + identify 2 lead HVACR co-op locations",
        enriched_at=NOW,
    ),
    Account(
        domain="uslbm.com",
        company_name="US LBM",
        branch_count=450,
        recent_press=[
            news("US LBM completes 5 strategic acquisitions in past quarter", PressType.FUNDING, 25),
            news("US LBM expands footprint in Pacific Northwest", PressType.EXPANSION, 55),
        ],
        hiring_signals=[
            job("Director of Transportation"),
            job("Logistics Manager"),
        ],
        tech_signals=[],
        icp_score=89,
        score_reasoning="~450 locations with aggressive M&A pace (5 acquisitions last quarter). Acquisitions create logistics integration pain — exactly Curri's sweet spot. Director of Transportation hire is a senior decision-maker signal. No incumbent logistics platform detected.",
        brief="US LBM is a top-3 US building products distributor that grows primarily through M&A — 5 acquisitions last quarter alone. Each acquisition creates logistics integration challenges where Curri's on-demand fleet shines: it gives newly acquired branches immediate delivery capability without forcing them onto the parent's owned fleet schedule. Director of Transportation is hiring, suggesting active centralization of logistics decisions.",
        cold_email_draft="5 acquisitions last quarter is a heroic integration challenge — and most logistics integrations take longer than the deal itself.\nCurri gives newly acquired branches same-day delivery from day one, without forcing them onto your owned-fleet schedule.\nCould I send a 1-page brief on how a peer building-products company handled this?",
        next_best_action="Direct LinkedIn outreach to the new Director of Transportation",
        enriched_at=NOW,
    ),
    Account(
        domain="bldr.com",
        company_name="Builders FirstSource",
        branch_count=570,
        recent_press=[
            news("Builders FirstSource Q1 results show resilience", PressType.PRODUCT, 18),
        ],
        hiring_signals=[
            job("Distribution Operations Manager"),
            job("Last Mile Delivery Coordinator"),
        ],
        tech_signals=[],
        icp_score=82,
        score_reasoning="~570 locations across 42 states, NYSE:BLDR. 'Last Mile Delivery Coordinator' job listing is a strong direct signal. No competitor logistics platform detected.",
        brief="Builders FirstSource is the largest US lumber and building materials distributor (~570 locations, 42 states, NYSE:BLDR). The 'Last Mile Delivery Coordinator' open role is an explicit indicator that they're investing in delivery operations. Lumber and building materials require flatbed-capable on-demand delivery — Curri's national fleet is one of the few that handles flatbed loads at scale.",
        cold_email_draft="Saw your Last Mile Delivery Coordinator opening — flatbed jobsite delivery is harder than retail last-mile.\nCurri runs a national fleet with flatbed capability specifically for building-materials distributors at your scale.\nOpen to a 15-min walkthrough of how a peer lumber distributor uses our flatbed network?",
        next_best_action="Reach out to the hiring manager for Last Mile Delivery Coordinator — they're literally the buyer",
        enriched_at=NOW,
    ),
    Account(
        domain="whitecap.com",
        company_name="White Cap",
        branch_count=500,
        recent_press=[
            news("White Cap expands jobsite supply network", PressType.EXPANSION, 35),
        ],
        hiring_signals=[
            job("Operations Manager"),
            job("Logistics Lead"),
        ],
        tech_signals=[],
        icp_score=85,
        score_reasoning="~500 branches, PE-backed (so capex discipline favors variable-cost solutions like Curri over owned fleet). Recent jobsite supply network expansion plus active logistics hiring. Strong vertical fit.",
        brief="White Cap is a major construction & industrial supply distributor with ~500 branches, PE-backed (which typically favors variable-cost logistics solutions over owned-fleet capex). Recent expansion of their jobsite supply network and active logistics-role hiring. Curri's pay-per-delivery pricing aligns perfectly with PE financial discipline.",
        cold_email_draft="White Cap's jobsite supply network expansion caught my eye — variable-cost delivery is exactly what PE-backed distributors prefer over owned-fleet capex.\nCurri runs on-demand same-day delivery you pay only when you use it.\nWorth a 15-min conversation?",
        next_best_action="Pitch the financial story — variable cost vs fleet capex — to CFO or VP Ops",
        enriched_at=NOW,
    ),
    Account(
        domain="foundationbm.com",
        company_name="Foundation Building Materials",
        branch_count=350,
        recent_press=[
            news("FBM completes acquisition of regional drywall distributor", PressType.FUNDING, 28),
        ],
        hiring_signals=[
            job("Regional Logistics Manager"),
        ],
        tech_signals=[],
        icp_score=80,
        score_reasoning="~350 branches in drywall/wallboard distribution. Recent acquisition adds integration complexity. Logistics manager hire signals active scaling. Direct ICP vertical match.",
        brief="Foundation Building Materials operates ~350 branches focused on drywall and interior building products. They recently completed a regional acquisition and are hiring a Regional Logistics Manager. Drywall delivery requires specialized handling (flatbed, lift gates) — Curri's flatbed-capable fleet is well-positioned. Acquisition integration creates the urgency window for a new logistics vendor.",
        cold_email_draft="Saw FBM's recent drywall distributor acquisition — integration is the hard part.\nCurri provides on-demand flatbed delivery for drywall and interior building materials — perfect for newly acquired locations that need delivery capability before owned fleet catches up.\nQuick 15-min call?",
        next_best_action="Email Regional Logistics Manager candidate / posting referencing the acquisition",
        enriched_at=NOW,
    ),
    Account(
        domain="siteone.com",
        company_name="SiteOne Landscape Supply",
        branch_count=700,
        recent_press=[
            news("SiteOne opens 700th branch milestone", PressType.EXPANSION, 12),
        ],
        hiring_signals=[
            job("Distribution Operations Manager"),
            job("Logistics Analyst"),
        ],
        tech_signals=[],
        icp_score=78,
        score_reasoning="~700 branches in landscape & irrigation supply, NYSE:SITE, recent milestone signals continued expansion. Adjacent ICP (landscape vs construction) — slight discount but still strong.",
        brief="SiteOne Landscape Supply operates ~700 branches and recently hit a milestone with their 700th opening. They serve landscape contractors who, like construction contractors, are jobsite-driven and time-sensitive. Adjacent to Curri's core ICP but still a solid fit — irrigation parts and bulk landscape materials need same-day delivery during peak season.",
        cold_email_draft="Congrats on the 700th branch milestone — landscape contractors are as time-sensitive as construction crews during peak season.\nCurri's on-demand same-day delivery already serves landscape supply distributors for jobsite drop-offs.\nWorth a 15-minute call to explore the peak-season use case?",
        next_best_action="Pitch peak-season overflow capacity (May-September is landscape peak)",
        enriched_at=NOW,
    ),
    Account(
        domain="84lumber.com",
        company_name="84 Lumber",
        branch_count=310,
        recent_press=[],
        hiring_signals=[
            job("Delivery Driver"),
            job("Yard Supervisor"),
        ],
        tech_signals=[],
        icp_score=72,
        score_reasoning="~310 stores in lumber/building materials. Private company. Hiring drivers/yard supervisors but no senior logistics roles signal. Solid mid-tier prospect.",
        brief="84 Lumber operates ~310 stores nationwide focused on lumber and building materials for professional contractors. Privately held. Currently hiring delivery drivers and yard supervisors — operationally active. Curri's flatbed network is a natural fit for lumber distribution. Mid-tier prospect: solid potential, less urgency than expanding peers.",
        cold_email_draft="84 Lumber's pro-contractor focus is exactly the kind of business where same-day jobsite delivery wins repeat orders.\nCurri runs a flatbed-capable national fleet built for lumber and building-materials distributors.\nQuick 15-min walkthrough?",
        next_best_action="Email regional operations director — pitch jobsite delivery for pro-contractor accounts",
        enriched_at=NOW,
    ),
    Account(
        domain="mccoys.com",
        company_name="McCoy's Building Supply",
        branch_count=85,
        recent_press=[],
        hiring_signals=[
            job("Operations Manager"),
        ],
        tech_signals=[],
        icp_score=70,
        score_reasoning="~85 stores in TX/NM/OK/MS — strong regional player, multi-location. Lumber/building materials vertical match. Smaller than national peers but the regional density makes Curri's regional model effective.",
        brief="McCoy's is a strong regional building supply distributor with ~85 stores concentrated in Texas, New Mexico, Oklahoma, and Mississippi. Family-owned/private with high regional density — meaning Curri's fleet can serve them effectively without national overhead. Smaller TAM but quicker close cycle than the publicly traded peers.",
        cold_email_draft="McCoy's regional density in TX/NM/OK/MS is a real moat — and same-day jobsite delivery is what local contractors expect.\nCurri's regional fleet matches your geography precisely.\nWorth a 15-min conversation?",
        next_best_action="Direct outbound to McCoy's VP Operations — regional decision-making is fast",
        enriched_at=NOW,
    ),
    Account(
        domain="carterlumber.com",
        company_name="Carter Lumber",
        branch_count=170,
        recent_press=[],
        hiring_signals=[
            job("Yard Operations Supervisor"),
        ],
        tech_signals=[],
        icp_score=68,
        score_reasoning="~170 stores in OH/PA/MI/IN/KY/WV/IL — solid regional player. Less expansion velocity but stable multi-location operator.",
        brief="Carter Lumber operates ~170 stores across the Midwest. Stable, family-owned regional player with consistent delivery operations. Yard supervisor hires suggest operations turnover but no aggressive expansion. Curri's value here is steady same-day overflow rather than scaling support.",
        cold_email_draft="Carter Lumber's Midwest footprint is exactly the kind of regional density where on-demand delivery wins.\nCurri provides same-day flatbed delivery as overflow capacity for peer regional lumber distributors.\nWorth a 15-min chat?",
        next_best_action="Cold email VP of Operations — modest priority, mid-cycle close",
        enriched_at=NOW,
    ),
    Account(
        domain="mrcglobal.com",
        company_name="MRC Global",
        branch_count=180,
        recent_press=[
            news("MRC Global Q1 industrial activity strong", PressType.PRODUCT, 20),
        ],
        hiring_signals=[],
        tech_signals=[],
        icp_score=66,
        score_reasoning="~180 branches in PVF (pipe, valve, fittings) for energy/industrial. NYSE:MRC. Adjacent to Curri's core ICP. Heavy/oversized cargo focus aligns with flatbed need.",
        brief="MRC Global is the largest US PVF distributor with ~180 branches serving energy and industrial markets. Adjacent to Curri's core ICP — heavy industrial cargo, less retail/contractor-facing. Their cargo profile (pipe, oversized fittings) requires flatbed and specialized handling, which is a Curri strength.",
        cold_email_draft="PVF distribution requires flatbed and specialized handling — Curri's national fleet handles both.\nWorth a quick conversation about overflow capacity during energy capex cycles?",
        next_best_action="Light-touch outreach — energy capex timing dictates urgency",
        enriched_at=NOW,
    ),
    Account(
        domain="remichel.com",
        company_name="R.E. Michel Company",
        branch_count=325,
        recent_press=[],
        hiring_signals=[
            job("Logistics Manager"),
            job("Branch Operations Lead"),
        ],
        tech_signals=[],
        icp_score=83,
        score_reasoning="~325 HVAC supply branches, family-owned. HVAC contractors are extremely time-sensitive on parts. Two open logistics roles signal active ops investment. Direct ICP match.",
        brief="R.E. Michel is one of the largest US HVAC distributors with ~325 branches, family-owned. Two open logistics roles indicate operational investment. HVAC same-day parts delivery is a known pain point — Curri's on-demand fleet directly addresses this. Decision velocity is fast (family-owned).",
        cold_email_draft="HVAC contractors live or die on same-day parts — and R.E. Michel's network is one of the few that can promise it everywhere.\nCurri runs the on-demand fleet that makes that promise enforceable on the marginal job.\nQuick 15-min call?",
        next_best_action="Direct outbound to Logistics Manager — family-owned + open role = fast decision",
        enriched_at=NOW,
    ),
    Account(
        domain="crawfordsupply.com",
        company_name="Crawford Supply",
        branch_count=20,
        recent_press=[],
        hiring_signals=[
            job("Warehouse Supervisor"),
        ],
        tech_signals=[],
        icp_score=58,
        score_reasoning="~20 branches concentrated in Chicago region. Smaller scale = lower TAM, but a Chicago regional play is geographically compact and Curri's Chicago coverage is dense. Worth medium priority.",
        brief="Crawford Supply is a Chicago-area plumbing and HVAC distributor with ~20 branches. Smaller scale but geographically compact, which aligns well with Curri's regional fleet density in Chicago. Quick-close potential because of the smaller decision-making body.",
        cold_email_draft="Curri's Chicago fleet density is one of our strongest — same-day jobsite delivery within the metro is reliable enough that distributors use it for time-critical orders.\nWorth a 15-min chat about how Chicago plumbing distributors use us today?",
        next_best_action="Direct cold email to owner/president — small-mid market quick close",
        enriched_at=NOW,
    ),
    Account(
        domain="acehardware.com",
        company_name="Ace Hardware",
        branch_count=5500,
        recent_press=[],
        hiring_signals=[
            job("Distribution Operations Director"),
        ],
        tech_signals=["blue yonder"],
        icp_score=58,
        score_reasoning="~5500 stores via co-op model. Blue Yonder detected (sophisticated supply chain stack). Each Ace location is an independent operator — sales motion is hybrid (corporate + per-store). Lower priority for centralized contract; per-store opportunity exists.",
        brief="Ace Hardware operates a ~5500-store retailer co-op. Each location is an independent operator. Blue Yonder is detected in their stack, indicating sophisticated supply-chain operations at corporate. The high-value play is per-store outreach to high-volume Ace operators rather than centralized contract. Massive long-tail of potential.",
        cold_email_draft="Ace's co-op model means each store owner makes their own delivery decisions — and Curri serves Ace operators today in several metros.\nWorth a quick chat about how local Ace operators use on-demand delivery for the long tail of orders?",
        next_best_action="Pivot — identify 10 highest-volume Ace operators (multi-store franchisees) for direct outreach",
        enriched_at=NOW,
    ),
    Account(
        domain="doitbest.com",
        company_name="Do It Best",
        branch_count=3800,
        recent_press=[],
        hiring_signals=[],
        tech_signals=[],
        icp_score=52,
        score_reasoning="~3800 stores in hardware co-op model. Same per-store dynamic as Ace. No incumbent logistics platform detected at corporate level. Lower urgency, long-tail opportunity.",
        brief="Do It Best is a hardware retailer co-op with ~3800 stores. Same per-store decentralized dynamic as Ace Hardware. Curri's opportunity is per-store rather than corporate. Lower priority than expanding multi-location distributors but worth a long-tail outreach program.",
        cold_email_draft="Do It Best's co-op model means each store handles delivery individually — and Curri serves several Do It Best locations today.\nWorth a 15-min conversation about a corporate-level partnership for the long tail of store-level delivery needs?",
        next_best_action="Low priority — defer until corporate or large multi-store operators identified",
        enriched_at=NOW,
    ),
    Account(
        domain="truevalue.com",
        company_name="True Value",
        branch_count=4500,
        recent_press=[],
        hiring_signals=[],
        tech_signals=[],
        icp_score=48,
        score_reasoning="~4500 hardware co-op stores. Same dynamic as Ace and Do It Best — independent operators. Plus True Value's parent company emerged from bankruptcy in 2025, financial uncertainty adds risk.",
        brief="True Value is a hardware co-op with ~4500 stores. Decentralized model + recent financial turbulence (parent emerged from bankruptcy in 2025) makes centralized partnership uncertain. Per-store opportunity remains but lower priority than co-op peers.",
        cold_email_draft="True Value stores operate independently, and Curri already serves several in the field.\nIf there's a corporate-level conversation to be had about coordinated delivery infrastructure, I'd love to compare notes.\nQuick 10-min call?",
        next_best_action="Defer — wait for parent-company stability before serious pursuit",
        enriched_at=NOW,
    ),
    Account(
        domain="orgill.com",
        company_name="Orgill",
        branch_count=8,
        recent_press=[
            news("Orgill announces expansion of distribution capacity", PressType.EXPANSION, 25),
        ],
        hiring_signals=[
            job("Logistics Operations Manager"),
            job("Distribution Center Supervisor"),
        ],
        tech_signals=[],
        icp_score=64,
        score_reasoning="8 mega-DCs (vs. small-branch model). Independent hardware distributor — sells INTO hardware retailers. Acts more like wholesale logistics than retail distribution. Curri's value is different here: middle-mile between DCs and hardware retail customers.",
        brief="Orgill is the largest independent hardware distributor in the US, operating ~8 mega-DCs that serve hardware retailers (a B2B2B model). Their logistics challenge is middle-mile from DC to retailer rather than last-mile to consumer. Curri's flatbed-capable fleet handles this differently than typical last-mile — could be a strong fit for surge or specialty cargo between DCs and key retail accounts.",
        cold_email_draft="Orgill's DC-to-retailer middle-mile is a different beast than typical last-mile — and Curri handles flatbed and time-sensitive runs that complement owned-fleet middle-mile programs.\nWorth a 20-min call to compare notes?",
        next_best_action="Email VP of Distribution — middle-mile pitch, not last-mile",
        enriched_at=NOW,
    ),
    Account(
        domain="mscdirect.com",
        company_name="MSC Industrial Direct",
        branch_count=70,
        recent_press=[],
        hiring_signals=[
            job("Logistics Operations Manager"),
        ],
        tech_signals=["sap"],
        icp_score=64,
        score_reasoning="~70 service centers in metalworking + MRO. NYSE:MSM. SAP backbone (sophisticated). Adjacent ICP. Curri's flatbed/oversized capability is useful for metalworking inputs.",
        brief="MSC Industrial Direct operates ~70 service centers in metalworking and MRO. Public NYSE:MSM. SAP backbone indicates sophisticated existing operations. Adjacent to Curri's core ICP — metalworking customers receive heavy, oversized inputs that benefit from flatbed delivery.",
        cold_email_draft="MSC's metalworking customers receive heavy, oversized inputs — and Curri's flatbed network handles exactly that cargo profile at the same-day cadence.\nWorth a 15-minute conversation?",
        next_best_action="Light-touch — wait for clearer signal of logistics modernization initiative",
        enriched_at=NOW,
    ),
    Account(
        domain="parts-town.com",
        company_name="Parts Town",
        branch_count=15,
        recent_press=[
            news("Parts Town expands same-day delivery network", PressType.EXPANSION, 22),
        ],
        hiring_signals=[
            job("Last Mile Operations Lead"),
            job("Logistics Manager"),
        ],
        tech_signals=[],
        icp_score=87,
        score_reasoning="Foodservice equipment parts — niche but high-margin. Recent press explicitly about same-day delivery network expansion. 'Last Mile Operations Lead' job listing is a direct buying signal. Strong fit.",
        brief="Parts Town distributes OEM parts for foodservice equipment (restaurants, kitchens). They recently announced expansion of their same-day delivery network and are hiring a Last Mile Operations Lead. Restaurant equipment is a high-urgency vertical — a fryer down on Friday night is a real emergency. Curri's on-demand fleet directly addresses the SLA mismatch.",
        cold_email_draft="Saw Parts Town's same-day delivery expansion and the Last Mile Operations Lead opening — restaurants with broken equipment are the perfect SLA emergency for on-demand fleet.\nCurri's network is purpose-built for exactly this.\nQuick 15-min call this week?",
        next_best_action="Email the hiring manager for Last Mile Operations Lead — they're the buyer",
        enriched_at=NOW,
    ),
    Account(
        domain="hdsupply.com",
        company_name="HD Supply",
        branch_count=240,
        recent_press=[],
        hiring_signals=[
            job("Operations Manager"),
        ],
        tech_signals=["manhattan associates"],
        icp_score=55,
        score_reasoning="~240 branches in MRO/facilities. Owned by Home Depot — strategic decisions filter up to a public parent. Manhattan WMS in stack. Slower decision cycle, but big opportunity if won.",
        brief="HD Supply operates ~240 branches in MRO and facilities maintenance. Owned by Home Depot, which adds bureaucratic decision cycle on top of Manhattan Associates WMS. Curri's last-mile angle remains viable but the close cycle is longer than independent peers.",
        cold_email_draft="HD Supply's MRO model has consistent last-mile needs.\nCurri provides on-demand same-day delivery as a flexible layer on top of Manhattan WMS.\nWorth a 15-min conversation?",
        next_best_action="Light-touch outreach — long close cycle, low urgency",
        enriched_at=NOW,
    ),
    Account(
        domain="core-mark.com",
        company_name="Core-Mark",
        branch_count=30,
        recent_press=[
            news("Core-Mark consolidates regional distribution centers", PressType.EXPANSION, 40),
        ],
        hiring_signals=[],
        tech_signals=["descartes"],
        icp_score=48,
        score_reasoning="~30 DCs in convenience/food broadline. Subsidiary of NYSE:PFGC. Descartes detected (incumbent logistics platform). Stricter food/temp-controlled requirements limit Curri fit.",
        brief="Core-Mark is a convenience and broadline food distributor (~30 DCs), part of NYSE:PFGC. Descartes is detected in their stack, indicating mature TMS/routing already in place. Temperature-controlled requirements for food limit Curri's fit. Lower priority.",
        cold_email_draft="Core-Mark's existing logistics stack is strong — Curri's value here is narrower (surge capacity for non-temp-controlled cargo).\nWorth a brief conversation to confirm fit?",
        next_best_action="Deprioritize — temp-control mismatch and incumbent platform",
        enriched_at=NOW,
    ),
    Account(
        domain="unitedrentals.com",
        company_name="United Rentals",
        branch_count=1500,
        recent_press=[
            news("United Rentals reports strong Q1 across regions", PressType.PRODUCT, 30),
        ],
        hiring_signals=[
            job("Fleet Operations Manager"),
            job("Equipment Delivery Coordinator"),
        ],
        tech_signals=["samsara"],
        icp_score=78,
        score_reasoning="~1500 equipment rental locations, NYSE:URI. Equipment rental is adjacent to construction supply — equipment goes to jobsites. Samsara in stack but again, telematics complements rather than competes with on-demand fleet. Fleet Operations Manager opening is a direct signal.",
        brief="United Rentals operates ~1500 equipment rental locations and is the largest equipment rental company in the US. Equipment delivery to jobsites is core to their business — Curri's on-demand fleet can serve as overflow for owned-fleet or specialty deliveries. Adjacent ICP but strong fit.",
        cold_email_draft="United Rentals' equipment-to-jobsite delivery is the cousin of construction supply delivery — Curri serves both.\nCurri's on-demand network handles the marginal job when owned fleet is at capacity.\nQuick 15-min call?",
        next_best_action="Direct outreach to Fleet Operations Manager",
        enriched_at=NOW,
    ),
    Account(
        domain="hertzequip.com",
        company_name="Herc Rentals",
        branch_count=400,
        recent_press=[],
        hiring_signals=[
            job("Logistics Coordinator"),
        ],
        tech_signals=[],
        icp_score=72,
        score_reasoning="~400 equipment rental branches, NYSE:HRI. Smaller than United Rentals but with similar jobsite delivery dynamics. No incumbent platform detected.",
        brief="Herc Rentals is the second-largest US equipment rental company with ~400 branches. Similar dynamics to United Rentals — jobsite equipment delivery is central. Smaller scale = faster decision cycle. Strong adjacent fit.",
        cold_email_draft="Herc Rentals' jobsite equipment delivery is exactly where Curri's on-demand fleet adds the most value as overflow capacity.\nWorth a 15-min conversation?",
        next_best_action="Direct outreach to VP Operations or Logistics Coordinator",
        enriched_at=NOW,
    ),
    Account(
        domain="sunbeltrentals.com",
        company_name="Sunbelt Rentals",
        branch_count=1100,
        recent_press=[
            news("Sunbelt Rentals expands across Sun Belt region", PressType.EXPANSION, 18),
        ],
        hiring_signals=[
            job("Operations Manager"),
            job("Logistics Lead"),
        ],
        tech_signals=[],
        icp_score=86,
        score_reasoning="~1100 equipment rental branches, subsidiary of Ashtead. Active expansion in the Sun Belt region. Two open senior operations roles. No incumbent platform detected. Strong adjacent fit.",
        brief="Sunbelt Rentals operates ~1100 equipment rental locations and is actively expanding in the Sun Belt region. Subsidiary of Ashtead (LON:AHT). Two open senior operations/logistics roles indicate active scaling. Equipment-to-jobsite delivery is core to their business — Curri's on-demand fleet is well-positioned as overflow capacity during the expansion.",
        cold_email_draft="Saw Sunbelt's Sun Belt expansion announcement — new branches typically lag on owned-fleet capacity for 6-12 months.\nCurri's on-demand fleet bridges that gap — same-day equipment delivery from day one of a new branch.\nOpen to 15 minutes?",
        next_best_action="Direct LinkedIn outreach to the Sunbelt Operations Manager hiring lead",
        enriched_at=NOW,
    ),
]


def main():
    fixtures_dir = Path("data/fixtures")
    fixtures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Save the Pydantic JSON fixtures file
    fixtures_path = fixtures_dir / "accounts.json"
    fixtures_path.write_text(
        json.dumps([a.model_dump(mode="json") for a in FIXTURES], indent=2, default=str)
    )
    print(f"wrote {fixtures_path}  ({len(FIXTURES)} accounts)")

    # 2. Note: SQLite is built by `make demo` on the user's machine via
    #    `python -m curri_icp.cli load-fixtures`. We skip it here to keep
    #    the build script side-effect-free for sandbox runs.

    # 3. Export CSV
    csv_path = Path("data/accounts.csv")
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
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
        for a in sorted(FIXTURES, key=lambda x: x.icp_score, reverse=True):
            w.writerow(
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
    print(f"wrote {csv_path}")

    # 4. Export Next.js JSON
    nextjs_path = Path("nextjs/public/accounts.json")
    nextjs_path.parent.mkdir(parents=True, exist_ok=True)
    nextjs_payload = [
        {
            "domain": a.domain,
            "company_name": a.company_name,
            "branch_count": a.branch_count,
            "icp_score": a.icp_score,
            "score_reasoning": a.score_reasoning,
            "brief": a.brief,
            "cold_email_draft": a.cold_email_draft,
            "next_best_action": a.next_best_action,
            "press_count": len(a.recent_press),
            "hiring_count": len(a.hiring_signals),
            "tech_signals": a.tech_signals,
        }
        for a in FIXTURES
    ]
    nextjs_path.write_text(json.dumps(nextjs_payload, indent=2))
    print(f"wrote {nextjs_path}")

    # 5. Quick summary
    sorted_accts = sorted(FIXTURES, key=lambda x: x.icp_score, reverse=True)
    print("\nTop 5 by score:")
    for a in sorted_accts[:5]:
        print(f"  {a.icp_score:5.1f}  {a.company_name}")
    print(f"\nHigh-fit (≥70):  {sum(1 for a in FIXTURES if a.icp_score >= 70)}")
    print(f"Mid-fit (40-70): {sum(1 for a in FIXTURES if 40 <= a.icp_score < 70)}")
    print(f"Low-fit (<40):   {sum(1 for a in FIXTURES if a.icp_score < 40)}")


if __name__ == "__main__":
    main()
