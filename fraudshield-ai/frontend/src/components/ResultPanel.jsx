import ShapExplainBar from "./ShapExplainBar";

const RISK_COLOR = {
  Low: "var(--risk-low)",
  Medium: "var(--risk-medium)",
  High: "var(--risk-high)",
  Critical: "var(--risk-critical)",
};

const STATUS_COPY = {
  Approved: "Transaction approved automatically",
  Review: "Routed to fraud analyst for manual review",
  Blocked: "Transaction blocked — high fraud probability",
};

export default function ResultPanel({ result }) {
  if (!result) {
    return (
      <div className="rounded-xl p-8 border h-full flex items-center justify-center text-center relative overflow-hidden scan-line" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
        <div>
          <div className="text-3xl mb-2 opacity-40">◈</div>
          <div className="text-[13px] text-[var(--text-muted)]">Run a transaction to see the risk analysis</div>
        </div>
      </div>
    );
  }

  const color = RISK_COLOR[result.risk_level];

  return (
    <div className="rounded-xl p-5 border flex flex-col gap-5" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
      <div className="flex items-center justify-between">
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase">
          Risk Assessment
        </div>
        <span className="font-mono text-[11px] text-[var(--text-muted)]">{result.transaction_id}</span>
      </div>

      <div className="flex items-center gap-5">
        <div
          className="relative w-24 h-24 rounded-full flex items-center justify-center shrink-0"
          style={{ background: `conic-gradient(${color} ${result.risk_score}%, #1a212c 0)` }}
        >
          <div className="absolute inset-1.5 rounded-full flex flex-col items-center justify-center" style={{ background: "var(--bg-panel)" }}>
            <span className="font-display text-xl font-semibold">{result.risk_score}</span>
            <span className="text-[9px] text-[var(--text-muted)] font-mono">SCORE</span>
          </div>
        </div>

        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1.5">
            <span className="px-2 py-0.5 rounded-md text-[11px] font-semibold" style={{ background: `${color}22`, color }}>
              {result.risk_level} risk
            </span>
            <span className="text-[12px] text-[var(--text-muted)]">· {result.prediction}</span>
          </div>
          <div className="text-[13.5px] font-medium">{STATUS_COPY[result.status]}</div>
          <div className="text-[11.5px] text-[var(--text-muted)] mt-1">Model confidence: {result.confidence}%</div>
        </div>
      </div>

      <div>
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase mb-3">
          Why this decision — SHAP explanation
        </div>
        <ShapExplainBar reasons={result.top_reasons} />
      </div>

      <div className="text-[12.5px] text-[var(--text-muted)] italic border-t pt-3" style={{ borderColor: "var(--border-hairline)" }}>
        {result.explanation}
      </div>
    </div>
  );
}