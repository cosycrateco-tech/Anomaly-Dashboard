# Anomaly Detection Dashboard 📊
**Built by Ayabonga — Trishield Analytics & Security**

An end-to-end anomaly detection system for server/infrastructure metrics. Uses Isolation Forest to detect unusual patterns in time-series data and generates a fully interactive HTML dashboard — no API key, no cloud, runs locally on your Mac.

---

## How It Works

```
Synthetic Server Metrics → Isolation Forest → Anomaly Scores
                                                    ↓
                              Interactive Plotly HTML Dashboard
```

---

## Project Structure

```
anomaly-dashboard/
├── config.py           ← Paths, model settings, feature columns
├── generate_data.py    ← Synthetic time-series generator with injected anomalies
├── detector.py         ← Train Isolation Forest, score data, save model
├── dashboard.py        ← Generate & open interactive HTML dashboard
├── requirements.txt
├── data/               ← Generated CSVs go here
├── models/             ← Saved model & scaler
├── reports/            ← Generated HTML dashboard
├── tests/
│   └── test_detector.py
└── README.md
```

---

## Setup & Usage (Mac)

```bash
# Install dependencies
pip install -r requirements.txt

# Generate synthetic server data
python generate_data.py

# Train the Isolation Forest model
python detector.py

# Launch the interactive dashboard (opens in browser)
python dashboard.py
```

---

## Dashboard Features

- **6 metric charts** — CPU, memory, network in/out, disk I/O, response time
- **Anomaly overlay** — red markers on every chart where anomalies were detected
- **Anomaly score timeline** — see exactly when the model flagged unusual activity
- **Score distribution** — histogram of all anomaly scores
- **Summary banner** — total anomalies, detection rate, built-by credit

---

## Running Tests

```bash
python -m pytest tests/ -v
```

---

## Tech Stack

| Component   | Technology                    |
|-------------|-------------------------------|
| ML Model    | Isolation Forest (scikit-learn)|
| Data        | pandas, numpy                 |
| Dashboard   | Plotly (interactive HTML)     |
| CLI         | Rich                          |
| Persistence | joblib                        |
| Language    | Python 3.10+                  |

---

## GitHub Description

> Interactive anomaly detection dashboard for server metrics — Isolation Forest + Plotly. Detects spikes and outliers in time-series data. No API key needed.

---

*Built with Python · Trishield Analytics & Security*
