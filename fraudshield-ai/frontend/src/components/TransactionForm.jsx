import { useState } from "react";

const MERCHANT_CATEGORIES = ["grocery", "electronics", "travel", "fuel", "restaurant", "online_shopping", "utility_bill", "jewellery", "entertainment", "medical"];
const COUNTRIES = ["IN", "US", "UK", "AE", "SG", "NG", "RU"];
const PAYMENT_TYPES = ["card", "upi", "netbanking", "wallet"];

const PRESETS = {
  genuine: {
    customer_id: "CUST00123", amount: 1200, merchant_category: "grocery", country: "IN",
    payment_type: "upi", txn_hour: 11, is_new_device: 0, time_since_last_txn_min: 480,
    txn_count_last_1hr: 0, distance_from_home_km: 3,
  },
  suspicious: {
    customer_id: "CUST00456", amount: 78000, merchant_category: "jewellery", country: "NG",
    payment_type: "card", txn_hour: 2, is_new_device: 1, time_since_last_txn_min: 3,
    txn_count_last_1hr: 6, distance_from_home_km: 2600,
  },
};

const fieldClass =
  "w-full bg-[var(--bg-panel-raised)] border rounded-lg px-3 py-2 text-[13.5px] outline-none transition-colors focus:border-[var(--accent-signal)]";

export default function TransactionForm({ onSubmit, loading }) {
  const [form, setForm] = useState(PRESETS.suspicious);

  const set = (key, val) => setForm((f) => ({ ...f, [key]: val }));

  return (
    <div className="rounded-xl p-5 border" style={{ background: "var(--bg-panel)", borderColor: "var(--border-hairline)" }}>
      <div className="flex items-center justify-between mb-4">
        <div className="text-[11px] font-mono tracking-wider text-[var(--text-muted)] uppercase">
          Transaction Input
        </div>
        <div className="flex gap-2">
          <button onClick={() => setForm(PRESETS.genuine)} className="text-[11px] px-2.5 py-1 rounded-md border" style={{ borderColor: "var(--border-hairline)", color: "var(--risk-low)" }}>
            Load genuine sample
          </button>
          <button onClick={() => setForm(PRESETS.suspicious)} className="text-[11px] px-2.5 py-1 rounded-md border" style={{ borderColor: "var(--border-hairline)", color: "var(--risk-critical)" }}>
            Load suspicious sample
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3.5">
        <Field label="Customer ID">
          <input className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.customer_id} onChange={(e) => set("customer_id", e.target.value)} />
        </Field>
        <Field label="Amount (₹)">
          <input type="number" className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.amount} onChange={(e) => set("amount", +e.target.value)} />
        </Field>
        <Field label="Merchant Category">
          <select className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.merchant_category} onChange={(e) => set("merchant_category", e.target.value)}>
            {MERCHANT_CATEGORIES.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
        </Field>
        <Field label="Country">
          <select className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.country} onChange={(e) => set("country", e.target.value)}>
            {COUNTRIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </Field>
        <Field label="Payment Type">
          <select className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.payment_type} onChange={(e) => set("payment_type", e.target.value)}>
            {PAYMENT_TYPES.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </Field>
        <Field label="Hour of Day (0-23)">
          <input type="number" min={0} max={23} className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.txn_hour} onChange={(e) => set("txn_hour", +e.target.value)} />
        </Field>
        <Field label="New Device?">
          <select className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.is_new_device} onChange={(e) => set("is_new_device", +e.target.value)}>
            <option value={0}>No</option>
            <option value={1}>Yes</option>
          </select>
        </Field>
        <Field label="Mins Since Last Txn">
          <input type="number" className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.time_since_last_txn_min} onChange={(e) => set("time_since_last_txn_min", +e.target.value)} />
        </Field>
        <Field label="Txns in Last 1hr">
          <input type="number" className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.txn_count_last_1hr} onChange={(e) => set("txn_count_last_1hr", +e.target.value)} />
        </Field>
        <Field label="Distance from Home (km)">
          <input type="number" className={fieldClass} style={{ borderColor: "var(--border-hairline)" }} value={form.distance_from_home_km} onChange={(e) => set("distance_from_home_km", +e.target.value)} />
        </Field>
      </div>

      <button
        onClick={() => onSubmit(form)}
        disabled={loading}
        className="mt-5 w-full py-2.5 rounded-lg font-medium text-[13.5px] transition-opacity disabled:opacity-50"
        style={{ background: "var(--accent-signal)", color: "#04121f" }}
      >
        {loading ? "Analyzing..." : "Run Fraud Check"}
      </button>
    </div>
  );
}

function Field({ label, children }) {
  return (
    <label className="flex flex-col gap-1.5">
      <span className="text-[11px] text-[var(--text-muted)]">{label}</span>
      {children}
    </label>
  );
}