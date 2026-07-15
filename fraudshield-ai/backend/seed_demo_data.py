"""
seed_demo_data.py
------------------
Backend start karne ke baad ye script chalao — kuch demo transactions
(mix of genuine + fraud-like) API ke through submit karta hai, taaki
dashboard aur alerts tab khali na dikhein jab tu pehli baar demo dikhaye.

Usage:
    cd backend
    python seed_demo_data.py
"""

import requests
import random

API = "http://localhost:8000/api/v1/transactions"

MERCHANTS = ["grocery", "electronics", "travel", "fuel", "restaurant", "online_shopping", "jewellery", "entertainment"]
COUNTRIES_NORMAL = ["IN", "IN", "IN", "US", "UK"]
COUNTRIES_RISKY = ["NG", "RU"]

SAMPLES = []

# 15 genuine-looking transactions
for i in range(15):
    SAMPLES.append({
        "customer_id": f"CUST{random.randint(1, 50):05d}",
        "amount": round(random.uniform(200, 5000), 2),
        "merchant_category": random.choice(MERCHANTS),
        "country": random.choice(COUNTRIES_NORMAL),
        "payment_type": random.choice(["upi", "card", "netbanking"]),
        "txn_hour": random.randint(8, 21),
        "is_new_device": 0,
        "time_since_last_txn_min": random.uniform(60, 900),
        "txn_count_last_1hr": random.choice([0, 0, 1]),
        "distance_from_home_km": random.uniform(0, 20),
    })

# 8 suspicious / fraud-like transactions
for i in range(8):
    SAMPLES.append({
        "customer_id": f"CUST{random.randint(1, 50):05d}",
        "amount": round(random.uniform(30000, 120000), 2),
        "merchant_category": random.choice(["jewellery", "electronics", "online_shopping"]),
        "country": random.choice(COUNTRIES_RISKY + ["IN"]),
        "payment_type": random.choice(["card", "wallet"]),
        "txn_hour": random.choice([0, 1, 2, 3, 23]),
        "is_new_device": 1,
        "time_since_last_txn_min": random.uniform(0.5, 10),
        "txn_count_last_1hr": random.randint(4, 10),
        "distance_from_home_km": random.uniform(500, 3000),
    })

random.shuffle(SAMPLES)

if __name__ == "__main__":
    ok, fail = 0, 0
    for s in SAMPLES:
        try:
            r = requests.post(API, json=s, timeout=5)
            r.raise_for_status()
            data = r.json()
            print(f"  {data['transaction_id']} -> {data['prediction']} ({data['risk_level']}, score={data['risk_score']})")
            ok += 1
        except Exception as e:
            print(f"  ❌ failed: {e}")
            fail += 1
    print(f"\n✅ Seeded {ok} transactions ({fail} failed). Ab dashboard/alerts tab refresh karo.")