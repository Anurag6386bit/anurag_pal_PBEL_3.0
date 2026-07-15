import { useEffect, useState, useCallback } from "react";
import Sidebar from "./components/Sidebar";
import StatCard from "./components/StatCard";
import RiskBreakdownChart from "./components/RiskBreakdownChart";
import TransactionForm from "./components/TransactionForm";
import ResultPanel from "./components/ResultPanel";
import AlertsTable from "./components/AlertsTable";
import ModelConsole from "./components/ModelConsole";
import { submitTransaction, getAlerts, getDashboardStats, getModelMetrics } from "./api";

const TAB_TITLES = {
  dashboard: ["Overview", "Real-time fraud monitoring summary"],
  submit: ["Check Transaction", "Score a transaction against the fraud model"],
  alerts: ["Alert Queue", "Transactions flagged for review or blocked"],
  model: ["Model Console", "AI engine performance & explainability"],
};

export default function App() {
  const [tab, setTab] = useState("dashboard");
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const refreshAll = useCallback(async () => {
    try {
      const [s, a, m] = await Promise.all([getDashboardStats(), getAlerts(), getModelMetrics()]);
      setStats(s);
      setAlerts(a);
      setMetrics(m);
      setError(null);
    } catch (e) {
      setError("Backend se connect nahi ho pa raha. Kya FastAPI server (port 8000) chal raha hai?");
    }
  }, []);

  useEffect(() => {
    refreshAll();
    const interval = setInterval(refreshAll, 8000);
    return () => clearInterval(interval);
  }, [refreshAll]);

  const handleSubmit = async (formData) => {
    setLoading(true);
    try {
      const res = await submitTransaction(formData);
      setResult(res);
      await refreshAll();
    } catch (e) {
      setError("Transaction submit karte waqt error aaya.");
    } finally {
      setLoading(false);
    }
  };

  const [title, subtitle] = TAB_TITLES[tab];

  return (
    <div className="flex min-h-screen">
      <Sidebar active={tab} onChange={setTab} />

      <main className="flex-1 px-8 py-7 max-w-6xl">
        <div className="mb-7">
          <h1 className="font-display text-2xl font-semibold">{title}</h1>
          <p className="text-[13.5px] text-[var(--text-muted)] mt-1">{subtitle}</p>
        </div>

        {error && (
          <div className="mb-5 px-4 py-3 rounded-lg text-[13px]" style={{ background: "rgba(255,77,106,0.1)", color: "var(--risk-critical)", border: "1px solid rgba(255,77,106,0.25)" }}>
            {error}
          </div>
        )}

        {tab === "dashboard" && stats && (
          <div className="flex flex-col gap-5">
            <div className="grid grid-cols-4 gap-4">
              <StatCard label="Total Transactions" value={stats.total_transactions} />
              <StatCard label="Blocked" value={stats.blocked_transactions} accent="var(--risk-critical)" />
              <StatCard label="Fraud Amount Caught" value={`₹${stats.total_fraud_amount.toLocaleString("en-IN")}`} accent="var(--risk-high)" />
              <StatCard label="Avg Risk Score" value={stats.avg_risk_score} accent="var(--accent-signal)" />
            </div>
            <div className="grid grid-cols-2 gap-5">
              <RiskBreakdownChart breakdown={stats.risk_level_breakdown} />
              <div className="rounded-xl p-5 border flex flex-col justify-center gap-4" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
                <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase">
                  Detection Accuracy
                </div>
                <div className="flex items-end gap-2">
                  <span className="font-display text-4xl font-semibold">{stats.detection_accuracy?.toFixed(1)}%</span>
                  <span className="text-[12px] text-[var(--text-muted)] mb-1.5">precision on holdout set</span>
                </div>
                <div className="h-2 rounded-full overflow-hidden" style={{ background: "#1a212c" }}>
                  <div className="h-full rounded-full" style={{ width: `${stats.detection_accuracy}%`, background: "var(--risk-low)" }} />
                </div>
              </div>
            </div>
          </div>
        )}

        {tab === "submit" && (
          <div className="grid grid-cols-2 gap-5 items-start">
            <TransactionForm onSubmit={handleSubmit} loading={loading} />
            <ResultPanel result={result} />
          </div>
        )}

        {tab === "alerts" && <AlertsTable alerts={alerts} />}

        {tab === "model" && <ModelConsole metrics={metrics} />}
      </main>
    </div>
  );
}