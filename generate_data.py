"""
Anomaly Detection Dashboard — Data Generator
==============================================
Author : Ayabonga | Trishield Analytics & Security
File   : generate_data.py
Desc   : Generates synthetic server/infrastructure time-series metrics
         with injected anomalies for training and demonstration.

Usage  : python generate_data.py
"""

import numpy as np
import pandas as pd
from rich.console import Console
from config import DATA_DIR, SERIES_LENGTH, ANOMALY_RATE, RANDOM_STATE, FEATURE_COLUMNS

console = Console()
rng = np.random.default_rng(RANDOM_STATE)


def inject_anomalies(df: pd.DataFrame, rate: float) -> pd.DataFrame:
    """Randomly inject anomalous spikes into a subset of rows."""
    df = df.copy()
    n_anomalies = int(len(df) * rate)
    anomaly_idx = rng.choice(df.index, size=n_anomalies, replace=False)

    for idx in anomaly_idx:
        col = rng.choice(FEATURE_COLUMNS)
        # spike to 3-6x normal range
        df.at[idx, col] = df[col].mean() + rng.uniform(3, 6) * df[col].std()

    df["is_anomaly"] = 0
    df.loc[anomaly_idx, "is_anomaly"] = 1
    return df


def generate(n: int = SERIES_LENGTH) -> pd.DataFrame:
    console.rule("[bold green]Trishield — Generating Time-Series Data[/bold green]")

    timestamps = pd.date_range("2025-01-01", periods=n, freq="5min")

    # Simulate realistic server metrics with daily patterns
    t = np.linspace(0, 4 * np.pi, n)
    daily_cycle = np.sin(t) * 0.15

    df = pd.DataFrame({
        "timestamp":     timestamps,
        "cpu_usage":     np.clip(40 + daily_cycle * 100 + rng.normal(0, 5, n), 0, 100),
        "memory_usage":  np.clip(55 + daily_cycle * 60  + rng.normal(0, 4, n), 0, 100),
        "network_in":    np.abs(200 + rng.normal(0, 40, n)),
        "network_out":   np.abs(120 + rng.normal(0, 30, n)),
        "disk_io":       np.abs(30  + rng.normal(0, 8,  n)),
        "response_time": np.abs(120 + daily_cycle * 80 + rng.normal(0, 15, n)),
    })

    df = inject_anomalies(df, ANOMALY_RATE)
    df = df.round(3)

    out = DATA_DIR / "server_metrics.csv"
    df.to_csv(out, index=False)

    n_anom = df["is_anomaly"].sum()
    console.print(f"✅ Generated [bold]{n:,}[/bold] rows with [bold red]{n_anom}[/bold red] injected anomalies")
    console.print(f"   Saved → [cyan]{out}[/cyan]")
    return df


if __name__ == "__main__":
    generate()
