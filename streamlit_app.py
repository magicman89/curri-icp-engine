"""Streamlit dashboard — RevOps-facing view."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Ensure the package is importable when run via `streamlit run streamlit_app.py`
sys.path.insert(0, str(Path(__file__).parent / "src"))

from curri_icp import db  # noqa: E402
from curri_icp.agent import score as score_account  # noqa: E402
from curri_icp.models import RawSignals  # noqa: E402

st.set_page_config(
    page_title="Curri ICP Engine",
    page_icon="🏗️",
    layout="wide",
)


@st.cache_data(ttl=30)
def load_accounts():
    accounts = db.list_accounts()
    if not accounts:
        return pd.DataFrame()
    return pd.DataFrame(
        [
            {
                "Domain": a.domain,
                "Company": a.company_name,
                "Score": round(a.icp_score, 1),
                "Branches": a.branch_count or 0,
                "Press": len(a.recent_press),
                "Hires": len(a.hiring_signals),
                "Tech signals": ", ".join(a.tech_signals) if a.tech_signals else "—",
                "Brief": a.brief,
                "Reasoning": a.score_reasoning,
                "Email": a.cold_email_draft,
                "Next action": a.next_best_action,
            }
            for a in accounts
        ]
    )


def main():
    st.title("Curri ICP Engine")
    st.caption("AI-native account scoring + outreach pipeline · prototype by Michael Blasche")

    df = load_accounts()
    if df.empty:
        st.warning(
            "No accounts yet. Run `make demo` (cached) or `make run-live` (live) to populate."
        )
        return

    # KPI strip
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Accounts scored", len(df))
    k2.metric("Avg score", f"{df['Score'].mean():.1f}")
    k3.metric("High-fit (≥70)", int((df["Score"] >= 70).sum()))
    k4.metric("Low-fit (<40)", int((df["Score"] < 40).sum()))

    st.divider()

    # Filters
    col_left, col_right = st.columns([3, 1])
    with col_right:
        st.subheader("Filters")
        min_score = st.slider("Minimum ICP score", 0, 100, 0, 5)
        require_branches = st.checkbox("Require branch count detected", value=False)
        has_press = st.checkbox("Has recent press", value=False)
        has_hiring = st.checkbox("Has logistics hiring", value=False)

    filtered = df[df["Score"] >= min_score]
    if require_branches:
        filtered = filtered[filtered["Branches"] > 0]
    if has_press:
        filtered = filtered[filtered["Press"] > 0]
    if has_hiring:
        filtered = filtered[filtered["Hires"] > 0]

    with col_left:
        st.subheader(f"Ranked accounts ({len(filtered)})")
        st.dataframe(
            filtered[["Score", "Company", "Branches", "Press", "Hires", "Tech signals", "Next action"]]
            .sort_values("Score", ascending=False)
            .reset_index(drop=True),
            use_container_width=True,
            height=420,
        )

    st.divider()

    # Score histogram
    st.subheader("Score distribution")
    fig = px.histogram(
        df,
        x="Score",
        nbins=20,
        color_discrete_sequence=["#2563eb"],
    )
    fig.update_layout(bargap=0.05, height=260, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Account detail
    st.subheader("Account detail")
    selected = st.selectbox(
        "Pick an account",
        options=filtered.sort_values("Score", ascending=False)["Company"].tolist(),
    )
    if selected:
        row = filtered[filtered["Company"] == selected].iloc[0]
        d1, d2 = st.columns([2, 1])
        with d1:
            st.markdown(f"### {row['Company']}  ·  {row['Score']:.0f}")
            st.markdown(f"**Reasoning:** {row['Reasoning']}")
            st.markdown(f"**Brief**\n\n{row['Brief']}")
            st.markdown("**Cold email draft**")
            st.code(row["Email"], language=None)
            st.markdown(f"**Next best action:** {row['Next action']}")
        with d2:
            st.markdown("**Signals**")
            st.metric("Branches", row["Branches"])
            st.metric("Recent press", row["Press"])
            st.metric("Logistics hires", row["Hires"])
            st.markdown(f"**Tech detected:** {row['Tech signals']}")

            if st.button("🔄 Regenerate with Claude"):
                # Pull the full account, run the agent fresh, update SQLite
                accounts = db.list_accounts()
                target = next((a for a in accounts if a.company_name == selected), None)
                if target:
                    raw = RawSignals(
                        domain=target.domain,
                        company_name=target.company_name,
                        branch_count=target.branch_count,
                        recent_press=target.recent_press,
                        hiring_signals=target.hiring_signals,
                        tech_signals=target.tech_signals,
                    )
                    new_score = score_account(raw, use_cache=False)
                    target.icp_score = new_score.icp_score
                    target.score_reasoning = new_score.score_reasoning
                    target.brief = new_score.brief
                    target.cold_email_draft = new_score.cold_email_draft
                    target.next_best_action = new_score.next_best_action
                    db.upsert(target)
                    st.cache_data.clear()
                    st.success("Regenerated. Refresh the page to see the update.")


if __name__ == "__main__":
    main()
