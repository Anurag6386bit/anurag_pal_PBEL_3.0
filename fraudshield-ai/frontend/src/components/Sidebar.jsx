const NAV_ITEMS = [
  { id: "dashboard", label: "Overview", icon: "◈" },
  { id: "submit", label: "Check Transaction", icon: "◉" },
  { id: "alerts", label: "Alert Queue", icon: "▲" },
  { id: "model", label: "Model Console", icon: "◆" },
];

export default function Sidebar({ active, onChange }) {
  return (
    <aside
      className="w-60 shrink-0 h-screen sticky top-0 flex flex-col border-r"
      style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}
    >
      <div className="px-5 py-6 flex items-center gap-2.5">
        <div
          className="w-8 h-8 rounded-md flex items-center justify-center pulse-live"
          style={{ background: "rgba(61,169,252,0.12)", border: "1px solid rgba(61,169,252,0.4)" }}
        >
          <span style={{ color: "var(--accent-signal)" }} className="text-sm font-bold">FS</span>
        </div>
        <div>
          <div className="font-display font-semibold text-[15px] leading-none">FraudShield</div>
          <div className="font-mono text-[10px] tracking-widest text-[var(--text-muted)] mt-1">AI ENGINE v1.0</div>
        </div>
      </div>

      <nav className="flex-1 px-3 py-2 flex flex-col gap-1">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.id}
            onClick={() => onChange(item.id)}
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-[13.5px] font-medium transition-all text-left"
            style={{
              background: active === item.id ? "rgba(61,169,252,0.10)" : "transparent",
              color: active === item.id ? "var(--accent-signal)" : "var(--text-muted)",
              borderLeft: active === item.id ? "2px solid var(--accent-signal)" : "2px solid transparent",
            }}
          >
            <span className="text-base w-4 text-center">{item.icon}</span>
            {item.label}
          </button>
        ))}
      </nav>

      <div className="px-5 py-4 border-t" style={{ borderColor: "var(--border-hairline)" }}>
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full" style={{ background: "var(--risk-low)" }} />
          <span className="text-[11px] font-mono text-[var(--text-muted)]">SYSTEM ONLINE</span>
        </div>
      </div>
    </aside>
  );
}