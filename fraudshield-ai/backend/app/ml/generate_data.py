"""
generate_data.py
-----------------
Ye script FraudShield AI ke liye ek SYNTHETIC (fake but realistic) transaction
dataset banata hai — kyunki real bank data private hota hai, hum khud data
simulate karte hain jisme genuine + fraud dono tarah ke transactions honge.
"""

import numpy as np
import pandas as pd
from faker import Faker
import os
import random

fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

N_SAMPLES = 15000
FRAUD_RATIO = 0.06  # ~6% fraud, realistic imbalance

MERCHANT_CATEGORIES = [
    "grocery", "electronics", "travel", "fuel", "restaurant",
    "online_shopping", "utility_bill", "jewellery", "entertainment", "medical"
]
COUNTRIES = ["IN", "US", "UK", "AE", "SG", "NG", "RU"]
HIGH_RISK_COUNTRIES = {"NG", "RU"}
PAYMENT_TYPES = ["card", "upi", "netbanking", "wallet"]


def generate_customer_pool(n_customers=2000):
    """Har customer ka ek 'normal' baseline spending profile banate hain."""
    customers = []
    for cid in range(1, n_customers + 1):
        customers.append({
            "customer_id": f"CUST{cid:05d}",
            "avg_amount": np.random.gamma(shape=2.0, scale=1500),
            "home_country": random.choice(["IN", "IN", "IN", "US", "UK"]),
            "usual_hour_start": random.randint(7, 11),
            "usual_hour_end": random.randint(18, 23),
            "device_id": f"DEV{fake.uuid4()[:8]}",
        })
    return pd.DataFrame(customers)


def generate_transactions():
    customers = generate_customer_pool()
    rows = []
    n_fraud = int(N_SAMPLES * FRAUD_RATIO)
    n_genuine = N_SAMPLES - n_fraud

    # ---------- GENUINE TRANSACTIONS ----------
    for _ in range(n_genuine):
        cust = customers.sample(1).iloc[0]
        hour = random.randint(cust["usual_hour_start"], cust["usual_hour_end"])
        amount = max(50, np.random.normal(cust["avg_amount"], cust["avg_amount"] * 0.3))
        rows.append({
            "customer_id": cust["customer_id"],
            "amount": round(amount, 2),
            "currency": "INR",
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "country": cust["home_country"],
            "payment_type": random.choice(PAYMENT_TYPES),
            "txn_hour": hour,
            "device_id": cust["device_id"],
            "is_new_device": 0,
            "time_since_last_txn_min": np.random.exponential(scale=600),
            "txn_count_last_1hr": np.random.poisson(0.3),
            "distance_from_home_km": abs(np.random.normal(5, 8)),
            "is_fraud": 0,
        })

    # ---------- FRAUD TRANSACTIONS ----------
    for _ in range(n_fraud):
        cust = customers.sample(1).iloc[0]
        fraud_type = random.choice(["odd_hour_high_amount", "account_takeover",
                                     "velocity_fraud", "cross_border_anomaly"])

        if fraud_type == "odd_hour_high_amount":
            hour = random.randint(0, 4)
            amount = cust["avg_amount"] * random.uniform(4, 12)
            new_device, distance, velocity, country = 0, np.random.normal(3, 5), np.random.poisson(0.5), cust["home_country"]

        elif fraud_type == "account_takeover":
            hour = random.randint(0, 23)
            amount = cust["avg_amount"] * random.uniform(2, 8)
            new_device, distance, velocity = 1, abs(np.random.normal(800, 400)), np.random.poisson(1)
            country = random.choice(COUNTRIES)

        elif fraud_type == "velocity_fraud":
            hour = random.randint(0, 23)
            amount = cust["avg_amount"] * random.uniform(1, 3)
            new_device, distance = random.choice([0, 1]), abs(np.random.normal(50, 30))
            velocity = np.random.poisson(8) + 4
            country = cust["home_country"]

        else:  # cross_border_anomaly
            hour = random.randint(0, 23)
            amount = cust["avg_amount"] * random.uniform(3, 10)
            new_device, distance = 1, abs(np.random.normal(3000, 1000))
            velocity = np.random.poisson(1)
            country = random.choice(list(HIGH_RISK_COUNTRIES))

        rows.append({
            "customer_id": cust["customer_id"],
            "amount": round(max(amount, 100), 2),
            "currency": "INR",
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "country": country,
            "payment_type": random.choice(PAYMENT_TYPES),
            "txn_hour": hour,
            "device_id": cust["device_id"] if not new_device else f"DEV{fake.uuid4()[:8]}",
            "is_new_device": new_device,
            "time_since_last_txn_min": max(0.5, np.random.exponential(scale=15)),
            "txn_count_last_1hr": velocity,
            "distance_from_home_km": round(distance, 1),
            "is_fraud": 1,
        })

    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
    df.insert(0, "transaction_id", [f"TXN{i:07d}" for i in range(1, len(df) + 1)])

    # Real-world noise: thoda overlap dalte hain taaki patterns 100% clean-separable
    # na ho (jaise real fraud detection mein hota hai).
    noise_idx = df.sample(frac=0.25, random_state=7).index
    for idx in noise_idx:
        df.loc[idx, "amount"] *= np.random.uniform(0.5, 2.2)
        df.loc[idx, "distance_from_home_km"] = abs(df.loc[idx, "distance_from_home_km"] + np.random.normal(0, 150))
        df.loc[idx, "txn_count_last_1hr"] = max(0, df.loc[idx, "txn_count_last_1hr"] + np.random.randint(-2, 4))
        df.loc[idx, "txn_hour"] = np.random.randint(0, 24)
        if np.random.rand() < 0.5:
            df.loc[idx, "is_new_device"] = 1 - df.loc[idx, "is_new_device"]

    # Small label noise: ~2% labels flip
    flip_idx = df.sample(frac=0.02, random_state=11).index
    df.loc[flip_idx, "is_fraud"] = 1 - df.loc[flip_idx, "is_fraud"]

    return df


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(out_dir, exist_ok=True)
    df = generate_transactions()
    out_path = os.path.join(out_dir, "transactions.csv")
    df.to_csv(out_path, index=False)
    print(f"✅ {len(df)} transactions generated -> {out_path}")
    print(f"   Fraud count: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.2f}%)")