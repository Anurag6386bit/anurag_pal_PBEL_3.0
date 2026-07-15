const RISK_COLOR = {
  Medium: "var(--risk-medium)",
  High: "var(--risk-high)",
  Critical: "var(--risk-critical)",
};

export default function AlertsTable({ alerts }) {
  if (!alerts || alerts.length === 0) {
    return (
      <div className="rounded-xl p-8 border text-center" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
        <div className="text-[13px] text-[var(--text-muted)]">No alerts yet — run some transactions from "Check Transaction" tab.</div>
      </div>
    );
  }

  return (
    <div className="rounded-xl border overflow-hidden" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
      <table className="w-full text-[13px]">
        <thead>
          <tr className="border-b text-[11px] font-mono uppercase tracking-wider text-[var(--text-muted)]" style={{ borderColor: "var(--border-hairline)" }}>
            <th className="text-left px-4 py-3 font-medium">Transaction</th>
            <th className="text-left px-4 py-3 font-medium">Customer</th>
            <th className="text-right px-4 py-3 font-medium">Amount</th>
            <th className="text-right px-4 py-3 font-medium">Risk Score</th>
            <th className="text-left px-4 py-3 font-medium">Level</th>
            <th className="text-left px-4 py-3 font-medium">Status</th>
          </tr>
        </thead>
        <tbody>
          {alerts.map((a) => (
            <tr key={a.transaction_id} className="border-b last:border-0 hover:bg-white/[0.02]" style={{ borderColor: "var(--border-hairline)" }}>
              <td className="px-4 py-3 font-mono text-[12px] text-[var(--text-muted)]">{a.transaction_id}</td>
              <td className="px-4 py-3">{a.customer_id}</td>
              <td className="px-4 py-3 text-right font-mono">₹{a.amount.toLocaleString("en-IN")}</td>
              <td className="px-4 py-3 text-right font-mono">{a.risk_score}</td>
              <td className="px-4 py-3">
                <span className="px-2 py-0.5 rounded-md text-[11px] font-semibold" style={{ background: `${RISK_COLOR[a.risk_level]}22`, color: RISK_COLOR[a.risk_level] }}>
                  {a.risk_level}
                </span>
              </td>
              <td className="px-4 py-3 text-[var(--text-muted)]">{a.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}