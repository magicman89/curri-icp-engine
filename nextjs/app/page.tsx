import accountsData from "../public/accounts.json";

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

function ScoreBadge({ score }: { score: number }) {
  const tier =
    score >= 80 ? "high" : score >= 60 ? "mid" : score >= 40 ? "low" : "noise";
  const colors = {
    high: { bg: "#052e1a", fg: "#86efac", border: "#166534" },
    mid: { bg: "#3f2d05", fg: "#fde047", border: "#854d0e" },
    low: { bg: "#3f1d05", fg: "#fdba74", border: "#9a3412" },
    noise: { bg: "#3f0a0a", fg: "#fca5a5", border: "#991b1b" },
  }[tier];
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        width: 48,
        height: 48,
        background: colors.bg,
        color: colors.fg,
        border: `1px solid ${colors.border}`,
        borderRadius: 12,
        fontWeight: 600,
        fontSize: 18,
        flexShrink: 0,
      }}
    >
      {Math.round(score)}
    </span>
  );
}

export default function CurriDemo() {
  const data = (accountsData as Account[]).slice().sort((a, b) => b.icp_score - a.icp_score);
  const high = data.filter((a) => a.icp_score >= 70).length;
  const avg = data.reduce((s, a) => s + a.icp_score, 0) / Math.max(1, data.length);

  return (
    <main style={{ maxWidth: 1080, margin: "0 auto", padding: "40px 24px" }}>
      <header style={{ marginBottom: 32 }}>
        <p style={{ color: "#9ca3af", fontSize: 13, margin: 0, letterSpacing: 0.5 }}>
          BUILT FOR CURRI · MAY 2026
        </p>
        <h1 style={{ fontSize: 36, fontWeight: 600, margin: "8px 0 0 0", color: "#fff" }}>
          Curri ICP Engine
        </h1>
        <p style={{ color: "#d1d5db", marginTop: 12, lineHeight: 1.6, fontSize: 16 }}>
          Public-web scraping + Claude agent → ranked construction-supply prospects with briefs,
          drafted outreach, and next-best actions. Built by{" "}
          <a href="https://bullspot.app" style={{ color: "#60a5fa" }}>
            Michael Blasche
          </a>{" "}
          for the Curri GTM Engineer interview.
        </p>
      </header>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: 12,
          marginBottom: 32,
        }}
      >
        {[
          { label: "Accounts scored", value: data.length },
          { label: "Average ICP score", value: avg.toFixed(1) },
          { label: "High-fit (≥70)", value: high },
          { label: "Stack", value: "Python · Claude · n8n" },
        ].map((kpi) => (
          <div
            key={kpi.label}
            style={{
              border: "1px solid #27272a",
              background: "#111113",
              borderRadius: 12,
              padding: 16,
            }}
          >
            <div style={{ color: "#9ca3af", fontSize: 12 }}>{kpi.label}</div>
            <div style={{ fontSize: 22, fontWeight: 600, marginTop: 6, color: "#fff" }}>
              {kpi.value}
            </div>
          </div>
        ))}
      </section>

      <section>
        <h2 style={{ fontSize: 20, fontWeight: 600, marginBottom: 16, color: "#fff" }}>
          Ranked accounts
        </h2>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {data.map((a) => (
            <article
              key={a.domain}
              style={{
                border: "1px solid #27272a",
                background: "#111113",
                borderRadius: 12,
                padding: 20,
                display: "grid",
                gridTemplateColumns: "auto 1fr",
                gap: 16,
                alignItems: "start",
              }}
            >
              <ScoreBadge score={a.icp_score} />
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", flexWrap: "wrap", gap: 8 }}>
                  <h3 style={{ fontSize: 17, fontWeight: 600, margin: 0, color: "#fff" }}>
                    {a.company_name}
                  </h3>
                  <span style={{ fontSize: 12, color: "#9ca3af" }}>{a.domain}</span>
                </div>
                <p style={{ margin: "10px 0", color: "#d1d5db", lineHeight: 1.6 }}>{a.brief}</p>
                <div
                  style={{
                    display: "flex",
                    gap: 16,
                    fontSize: 12,
                    color: "#9ca3af",
                    marginBottom: 14,
                    flexWrap: "wrap",
                  }}
                >
                  <span>
                    <strong style={{ color: "#fff" }}>{a.branch_count ?? "—"}</strong> branches
                  </span>
                  <span>
                    <strong style={{ color: "#fff" }}>{a.press_count}</strong> press hits
                  </span>
                  <span>
                    <strong style={{ color: "#fff" }}>{a.hiring_count}</strong> logistics hires
                  </span>
                  {a.tech_signals.length > 0 && (
                    <span>
                      <strong style={{ color: "#fff" }}>tech:</strong> {a.tech_signals.join(", ")}
                    </span>
                  )}
                </div>
                <details style={{ fontSize: 14 }}>
                  <summary style={{ cursor: "pointer", color: "#60a5fa", userSelect: "none" }}>
                    Cold email draft + next action
                  </summary>
                  <pre
                    style={{
                      background: "#000",
                      padding: 14,
                      borderRadius: 8,
                      whiteSpace: "pre-wrap",
                      marginTop: 10,
                      fontFamily: "ui-monospace, Menlo, monospace",
                      fontSize: 13,
                      color: "#e5e7eb",
                      border: "1px solid #27272a",
                    }}
                  >
                    {a.cold_email_draft}
                  </pre>
                  <p style={{ margin: "10px 0 0 0", color: "#d1d5db" }}>
                    <strong style={{ color: "#fff" }}>Next:</strong> {a.next_best_action}
                  </p>
                  <p style={{ marginTop: 8, color: "#9ca3af", fontSize: 12 }}>
                    <em>Why this score:</em> {a.score_reasoning}
                  </p>
                </details>
              </div>
            </article>
          ))}
        </div>
      </section>

      <footer
        style={{
          marginTop: 48,
          paddingTop: 24,
          borderTop: "1px solid #27272a",
          color: "#9ca3af",
          fontSize: 12,
          textAlign: "center",
        }}
      >
        Source:{" "}
        <a href="https://github.com/magicman89/curri-icp-engine" style={{ color: "#60a5fa" }}>
          github.com/magicman89/curri-icp-engine
        </a>{" "}
        · Stack: Python · Claude Sonnet 4.6 · n8n · Next.js · Vercel
      </footer>
    </main>
  );
}
