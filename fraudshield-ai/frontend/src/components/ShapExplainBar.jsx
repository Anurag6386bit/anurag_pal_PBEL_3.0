/**
 * ShapExplainBar — is dashboard ka "signature" visual.
 * Har feature ek horizontal bar hai jo dikhata hai ki wo transaction ko
 * FRAUD ki taraf push kar raha hai (right, red) ya GENUINE ki taraf
 * (left, green) — bilkul waise jaise SHAP force-plot kaam karta hai.
 */
export default function ShapExplainBar({ reasons }) {
  if (!reasons || reasons.length === 0) return null;
  const maxAbs = Math.max(...reasons.map((r) => Math.abs(r.impact)), 0.01);

  return (
    <div className="flex flex-col gap-3">
      {reasons.map((r, i) => {
        const pct = (Math.abs(r.impact) / maxAbs) * 100;
        const isFraudPush = r.impact > 0;
        return (
          <div key={i}>
            <div className="flex items-center justify-between text-[12px] mb-1">
              <span className="text-[var(--text-primary)]">{r.feature}</span>
              <span className="font-mono text-[var(--text-muted)]">{String(r.value)}</span>
            </div>
            <div className="relative h-2 rounded-full overflow-hidden" style={{ background: "#1a212c" }}>
              <div className="absolute left-1/2 top-0 bottom-0 w-px" style={{ background: "#2c3644" }} />
              <div
                className="absolute top-0 bottom-0 rounded-full transition-all"
                style={{
                  background: isFraudPush ? "var(--risk-critical)" : "var(--risk-low)",
                  width: `${pct / 2}%`,
                  left: isFraudPush ? "50%" : `${50 - pct / 2}%`,
                }}
              />
            </div>
          </div>
        );
      })}
      <div className="flex items-center justify-between text-[10px] font-mono text-[var(--text-muted)] mt-1 pt-2 border-t" style={{ borderColor: "var(--border-hairline)" }}>
        <span>← PUSHES GENUINE</span>
        <span>PUSHES FRAUD →</span>
      </div>
    </div>
  );
}