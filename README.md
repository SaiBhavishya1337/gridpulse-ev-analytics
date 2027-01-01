# GridPulse EV Analytics

Interactive EV charging analytics dashboard & anomaly detector tackling **ghost sessions, zero-energy failures, revenue leakage, and connectivity drops**.

## Live Demo
- **Website:** https://<SaiBhavishya1337>.github.io/gridpulse-ev-analytics/

## Industry Flaws Solved
- **Ghost Sessions:** Detects charging sessions where power was delivered (`meter_kwh_delivered > 0`) without a `StopTransaction` timestamp.
- **Zero-Energy Transactions:** Flags short, failed handshakes that skew station utilization metrics.
- **Connectivity Risk:** Tracks OCPP heartbeat gaps to flag sites needing offline safe-load limits.

## Tech Stack
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **Data & Anomaly Engine:** Python (`engine/detector.py`)
- **Deployment:** GitHub Actions & GitHub Pages