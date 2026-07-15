import { Doughnut } from "react-chartjs-2";
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from "chart.js";

ChartJS.register(ArcElement, Tooltip, Legend);

const COLORS = {
  Low: "#2fd48d",
  Medium: "#f5b942",
  High: "#ff8a4a",
  Critical: "#ff4d6a",
};

export default function RiskBreakdownChart({ breakdown }) {
  const labels = Object.keys(breakdown || {});
  const values = Object.values(breakdown || {});
  const total = values.reduce((a, b) => a + b, 0);

  const data = {
    labels,
    datasets: [
      {
        data: values,
        backgroundColor: labels.map((l) => COLORS[l]),
        borderColor: "#10151d",
        borderWidth: 3,
        hoverOffset: 6,
      },
    ],
  };

  const options = {
    cutout: "72%",
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: "#151b25",
        borderColor: "#232b38",
        borderWidth: 1,
        titleFont: { family: "Inter" },
        bodyFont: { family: "JetBrains Mono" },
      },
    },
  };

  return (
    <div className="rounded-xl p-5 border" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
      <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase mb-4">
        Risk Level Distribution
      </div>
      <div className="flex items-center gap-6">
        <div className="relative shrink-0" style={{ width: "144px", height: "144px" }}>
         <Doughnut data={data} options={{ ...options, maintainAspectRatio: false }} />
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="font-display text-xl font-semibold">{total}</span>
            <span className="text-[10px] text-[var(--text-muted)] font-mono">TOTAL</span>
          </div>
        </div>
        <div className="flex-1 flex flex-col gap-2.5">
          {labels.map((l) => (
            <div key={l} className="flex items-center justify-between text-[13px]">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full" style={{ background: COLORS[l] }} />
                <span className="text-[var(--text-muted)]">{l}</span>
              </div>
              <span className="font-mono font-medium">{breakdown[l]}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}