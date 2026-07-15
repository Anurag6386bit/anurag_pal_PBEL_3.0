export default function StatCard({ label, value, sublabel, accent }) {
  return (
    <div
      className="rounded-xl p-4 border relative overflow-hidden"
      style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}
    >
      <div
        className="absolute top-0 left-0 w-full h-[2px]"
        style={{ background: accent || "var(--accent-signal)", opacity: 0.7 }}
      />
      <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase">
        {label}
      </div>
      <div className="font-display text-[26px] font-semibold mt-1.5 leading-none">{value}</div>
      {sublabel && <div className="text-[11.5px] text-[var(--text-muted)] mt-2">{sublabel}</div>}
    </div>
  );
}