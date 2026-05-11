import accounts from "../../public/accounts.json";

type Account = {
  domain: string;
  company_name: string;
  branch_count: number | null;
  icp_score: number;
  score_reasoning: string;
  brief: string;
  cold_email_draft: string;
  next_best_action: string;
  press_count: number;
  hiring_count: number;
  tech_signals: string[];
};

export const metadata = {
  title: "Curri ICP Engine · live demo",
  description:
    "AI-native account scoring + outreach for Curri's GTM team — built by Michael Blasche.",
};

function ScoreBadge({ score }: { score: number }) {
  const tier =
    score >= 80 ? "high" : score >= 60 ? "mid" : score >= 40 ? "low" : "noise";
  const colors = {
    high: { bg: "#dcfce7", fg: "#166534", border: "#86efac" },
    mid: { bg: "#fef9c3", fg: "#854d0e", border: "#fde047" },
    low: { bg: "#ffedd5", fg: "#9a3412", border: "#fdba74" },
    noise: { bg: "#fee2e2", fg: "#991b1b", border: "#fca5a5" },
  }[tier];
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        padding: "2px 10px",
        background: colors.bg,
        color: colors.fg,
        border: `1px solid ${colors.border}`,
        borderRadius: 999,
        fontWeight: 600,
        fontSize: 13,
      }}
    >
      {Math.round(score)}
    </span>
  );
}

export default function CurriDemo() {
  const data = (accounts as Account[]).sort((a, b) => b.icp_score - a.icp_score);
  const high = data.filter((a) => a.icp_score >= 70).length;
  const avg = data.reduce((s, a) => s + a.icp_score, 0) / Math.max(1, data.length);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", maxWidth: 1080, margin: "0 auto", padding: 32 }}>
      <header style={{ marginBottom: 24 }}>
        <p style={{ color: "#6b7280", fontSize: 13, margin: 0 }}>Built for Curri · 2026</p>
        <h1 style={{ fontSize: 32, fontWeight: 600, margin: "4px 0 0 0" }}>Curri ICP Engine</h1>
        <p style={{ color: "#374151", marginTop: 8 }}>
          Public-web scraping + Claude agent → ranked construction-supply prospects with
          briefs, drafted outreach, and next-best actions. Built by{" "}
          <a href="https://bullspot.app" style={{ color: "#2563eb" }}>Michael Blasche</a>{" "}
          for the GTM Engineer interview.
        </p>
      </header>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
        {[
          { label: "Accounts scored", value: data.length },
          { label: "Average score", value: avg.toFixed(1) },
          { label: "High-fit (≥70)", value: high },
          { label: "Stack", value: "Python · Claude · n8n" },
        ].map((kpi) => (
          <div key={kpi.label} style={{ border: "1px solid #e5e7eb", borderRadius: 10, padding: 16 }}>
            <div style={{ color: "#6b7280", fontSize: 12 }}>{kpi.label}</div>
            <div style={{ fontSize: 22, fontWeight: 600, marginTop: 4 }}>{kpi.value}</div>
          </div>
        ))}
      </section>

      <section>
        <h2 style={{ fontSize: 20, fontWeight: 600, marginBottom: 12 }}>Ranked accounts</h2>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {data.map((a) => (
            <article
              key={a.domain}
              style={{
                border: "1px solid #e5e7eb",
                borderRadius: 12,
                padding: 16,
                display: "grid",
                gridTemplateColumns: "auto 1fr",
                gap: 16,
                alignItems: "start",
              }}
            >
              <ScoreBadge score={a.icp_score} />
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                  <h3 style={{ fontSize: 16, fontWeight: 600, margin: 0 }}>{a.company_name}</h3>
                  <span style={{ fontSize: 12, color: "#6b7280" }}>{a.domain}</span>
                </div>
                <p style={{ margin: "8px 0", color: "#374151", lineHeight: 1.55 }}>{a.brief}</p>
                <div style={{ display: "flex", gap: 16, fontSize: 12, color: "#6b7280", marginBottom: 12 }}>
                  <span><strong>{a.branch_count ?? "—"}</strong> branches</span>
                  <span><strong>{a.press_count}</strong> press hits</span>
                  <span><strong>{a.hiring_count}</strong> logistics hires</span>
                  {a.tech_signals.length > 0 && (
                    <span><strong>tech:</strong> {a.tech_signals.join(", ")}</span>
                  )}
                </div>
                <details style={{ fontSize: 14 }}>
                  <summary style={{ cursor: "pointer", color: "#2563eb" }}>
                    Cold email draft + next action
                  </summary>
                  <pre
                    style={{
                      background: "#f9fafb",
                      padding: 12,
                      borderRadius: 8,
                      whiteSpace: "pre-wrap",
                      marginTop: 8,
                      fontFamily: "ui-monospace, Menlo, monospace",
                      fontSize: 13,
                    }}
                  >
                    {a.cold_email_draft}
                  </pre>
                  <p style={{ margin: "8px 0 0 0" }}>
                    <strong>Next:</strong> {a.next_best_action}
                  </p>
                  <p style={{ marginTop: 8, color: "#6b7280", fontSize: 12 }}>
                    <em>Why this score:</em> {a.score_reasoning}
                  </p>
                </details>
              </div>
            </article>
          ))}
        </div>
      </section>

      <footer style={{ marginTop: 48, color: "#6b7280", fontSize: 12, textAlign: "center" }}>
        Source: <a href="https://github.com/" style={{ color: "#2563eb" }}>github.com/curri-icp-engine</a>{" · "}
        Stack: Python · Claude Sonnet 4.6 · n8n · Next.js · Vercel
      </footer>
    </main>
  );
}
