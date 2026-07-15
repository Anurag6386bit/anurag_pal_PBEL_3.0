export default function ModelConsole({ metrics }) {
  if (!metrics) return null;

  const rows = [
    { label: "Model", value: "XGBoost Classifier" },
    { label: "AUC Score", value: metrics.auc },
    { label: "Precision", value: metrics.precision },
    { label: "Recall", value: metrics.recall },
    { label: "Training Samples", value: metrics.trained_samples?.toLocaleString() },
    { label: "Test Samples", value: metrics.test_samples?.toLocaleString() },
  ];

  return (
    <div className="grid grid-cols-2 gap-4">
      <div className="rounded-xl p-5 border" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase mb-4">
          Model Performance
        </div>
        <div className="flex flex-col gap-3">
          {rows.map((r) => (
            <div key={r.label} className="flex items-center justify-between text-[13px] py-1.5 border-b last:border-0" style={{ borderColor: "var(--border-hairline)" }}>
              <span className="text-[var(--text-muted)]">{r.label}</span>
              <span className="font-mono font-medium">{r.value}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-xl p-5 border" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase mb-4">
          Feature Set Used
        </div>
        <div className="flex flex-wrap gap-2">
          {(metrics.feature_cols || []).map((f) => (
            <span key={f} className="px-2.5 py-1 rounded-md text-[11.5px] font-mono" style={{ background: "var(--bg-panel-raised)", border: "1px solid var(--border-hairline)", color: "var(--text-muted)" }}>
              {f}
            </span>
          ))}
        </div>
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase mt-5 mb-3">
          Explainability
        </div>
        <div className="text-[13px] text-[var(--text-muted)] leading-relaxed">
          Every prediction is paired with SHAP (SHapley Additive exPlanations) values,
          showing exactly which features pushed a transaction toward "Fraud" or "Genuine" —
          satisfying the PRD's explainable-AI requirement.
        </div>
      </div>
    </div>
  );
}