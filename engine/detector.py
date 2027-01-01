import os
import json
import random
import csv
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)

stations = [
    {"station_id": "BLR-DC-01", "region": "Bengaluru Central", "tier": "DC Fast", "ocpp": "2.0.1"},
    {"station_id": "BLR-DC-02", "region": "Whitefield", "tier": "DC Fast", "ocpp": "1.6J"},
    {"station_id": "BLR-AC-03", "region": "Indiranagar", "tier": "AC Standard", "ocpp": "1.6J"},
    {"station_id": "HYD-DC-04", "region": "HITEC City", "tier": "DC Fast", "ocpp": "2.0.1"},
    {"station_id": "HYD-AC-05", "region": "Gachibowli", "tier": "AC Standard", "ocpp": "1.6J"},
]

sessions = []
base_time = datetime.now() - timedelta(days=7)

for i in range(1, 201):
    st = random.choice(stations)
    start = base_time + timedelta(hours=random.randint(0, 165), minutes=random.randint(0, 59))
    duration_min = random.randint(1, 95)
    roll = random.random()

    # Simulate real-world EV network flaws
    if roll < 0.08:
        # Ghost session: energy drawn, missing StopTransaction timestamp
        stop = ""
        kwh = round(random.uniform(8.5, 42.0), 2)
        expected_rev = round(kwh * (18 if st["tier"] == "DC Fast" else 12), 2)
        actual_billed = 0.0
        heartbeat_gap = random.randint(300, 900)
        error_code = "MissingStopTransaction"
        flag = "Ghost Session Risk"
    elif roll < 0.16:
        # Zero-energy failed handshake
        stop = (start + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
        kwh = 0.0
        expected_rev = 0.0
        actual_billed = 0.0
        heartbeat_gap = random.randint(15, 60)
        error_code = "ConnectorLockFailure"
        flag = "Zero-Energy Failure"
    else:
        # Healthy session
        stop = (start + timedelta(minutes=duration_min)).strftime("%Y-%m-%d %H:%M:%S")
        kwh = round(random.uniform(4.0, 55.0), 2)
        rate = 18 if st["tier"] == "DC Fast" else 12
        expected_rev = round(kwh * rate, 2)
        actual_billed = expected_rev
        heartbeat_gap = random.randint(10, 45)
        error_code = "None"
        flag = "Healthy"

    sessions.append({
        "session_id": f"SES-{1000 + i}",
        "station_id": st["station_id"],
        "region": st["region"],
        "tier": st["tier"],
        "ocpp_version": st["ocpp"],
        "timestamp_start": start.strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp_stop": stop,
        "meter_kwh_delivered": kwh,
        "expected_revenue_inr": expected_rev,
        "actual_billed_inr": actual_billed,
        "revenue_leakage_inr": round(expected_rev - actual_billed, 2),
        "heartbeat_gap_sec": heartbeat_gap,
        "error_code": error_code,
        "health_flag": flag
    })

csv_path = "data/processed_sessions.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=sessions[0].keys())
    writer.writeheader()
    writer.writerows(sessions)

json_path = "data/processed_sessions.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(sessions, f, indent=2)

print(f"Generated {len(sessions)} sessions -> {csv_path} & {json_path}")