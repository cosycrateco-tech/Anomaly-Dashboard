"""
Anomaly Detection Dashboard — Configuration
=============================================
Author : Ayabonga | Trishield Analytics & Security
File   : config.py
"""

from pathlib import Path

BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
MODELS_DIR  = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

for d in [DATA_DIR, MODELS_DIR, REPORTS_DIR]:
    d.mkdir(exist_ok=True)

# Isolation Forest settings
CONTAMINATION   = 0.05   # expected % of anomalies
RANDOM_STATE    = 42
N_ESTIMATORS    = 150

# Time-series settings
SERIES_LENGTH   = 1000   # data points to generate
ANOMALY_RATE    = 0.05   # 5% injected anomalies

# Feature columns
FEATURE_COLUMNS = [
    "cpu_usage", "memory_usage", "network_in",
    "network_out", "disk_io", "response_time",
]

REPORT_FILE = REPORTS_DIR / "anomaly_report.html"
