import random
import time
import urllib.request
import json
from datetime import datetime

API_URL = "http://127.0.0.1:8000/api/ingest"

STATIONS = [
    {"station_id": "BLR-DC-01", "region": "Bengaluru Central", "tier": "DC Fast", "ocpp": "2.0.1"},
    {"station_id": "BLR-DC-02", "region": "Whitefield", "tier": "DC Fast", "ocpp": "1.6J"},
    {"station_id": "BLR-AC-03", "region": "Indiranagar", "tier": "AC Standard", "ocpp": "1.6J"},
    {"station_id": "HYD-DC-04", "region": "HITEC City", "tier": "DC Fast", "ocpp": "2.0.1"},
    {"station_id": "HYD-AC-05", "region": "Gachibowli", "tier": "AC Standard", "ocpp": "1.6J"},
]

counter = 2001
print("Starting GridPulse Live Charger Simulator (Ctrl+C to stop)...")

while True:
    st = random.choice(STATIONS)
    roll = random.random()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if roll < 0.15:
        kwh = round(random.uniform(10.0, 38.0), 2)
        exp = round(kwh * (18 if st["tier"] == "DC Fast" else 12), 2)
        session = {
            "session_id": f"LIVE-{counter}",
            "station_id": st["station_id"],
            "region": st["region"],
            "tier": st["tier"],
            "ocpp_version": st["ocpp"],
            "timestamp_start": now_str,
            "timestamp_stop": "",
            "meter_kwh_delivered": kwh,
            "expected_revenue_inr": exp,
            "actual_billed_inr": 0.0,
            "revenue_leakage_inr": exp,
            "heartbeat_gap_sec": random.randint(320, 800),
            "error_code": "MissingStopTransaction",
            "health_flag": "Ghost Session Risk"
        }
    elif roll < 0.30:
        session = {
            "session_id": f"LIVE-{counter}",
            "station_id": st["station_id"],
            "region": st["region"],
            "tier": st["tier"],
            "ocpp_version": st["ocpp"],
            "timestamp_start": now_str,
            "timestamp_stop": now_str,
            "meter_kwh_delivered": 0.0,
            "expected_revenue_inr": 0.0,
            "actual_billed_inr": 0.0,
            "revenue_leakage_inr": 0.0,
            "heartbeat_gap_sec": random.randint(20, 55),
            "error_code": "ConnectorLockFailure",
            "health_flag": "Zero-Energy Failure"
        }
    else:
        kwh = round(random.uniform(5.0, 48.0), 2)
        exp = round(kwh * (18 if st["tier"] == "DC Fast" else 12), 2)
        session = {
            "session_id": f"LIVE-{counter}",
            "station_id": st["station_id"],
            "region": st["region"],
            "tier": st["tier"],
            "ocpp_version": st["ocpp"],
            "timestamp_start": now_str,
            "timestamp_stop": now_str,
            "meter_kwh_delivered": kwh,
            "expected_revenue_inr": exp,
            "actual_billed_inr": exp,
            "revenue_leakage_inr": 0.0,
            "heartbeat_gap_sec": random.randint(10, 40),
            "error_code": "None",
            "health_flag": "Healthy"
        }

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(session).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"[{now_str}] Sent {session['session_id']} ({session['health_flag']}) -> {resp.status}")
    except Exception as e:
        print(f"Server unreachable: {e}")

    counter += 1
    time.sleep(3)