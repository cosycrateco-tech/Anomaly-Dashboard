"""
Anomaly Detection Dashboard — Isolation Forest Detector
=========================================================
Author : Ayabonga | Trishield Analytics & Security
File   : detector.py
Desc   : Trains an Isolation Forest model on server metrics,
         scores each data point, and saves the model to disk.

Usage  : python detector.py
"""

import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
from rich.console import Console
from rich.table import Table

from config import (
    DATA_DIR, MODELS_DIR, FEATURE_COLUMNS,
    CONTAMINATION, N_ESTIMATORS, RANDOM_STATE,
)
from generate_data import generate

console = Console()

MODEL_FILE  = MODELS_DIR / "isolation_forest.joblib"
SCALER_FILE = MODELS_DIR / "scaler.joblib"


def load_or_generate() -> pd.DataFrame:
    csv = DATA_DIR / "server_metrics.csv"
    if csv.exists():
        console.print(f"📂 Loading: [cyan]{csv}[/cyan]")
        return pd.read_csv(csv, parse_dates=["timestamp"])
    return generate()


def train():
    console.rule("[bold green]Trishield — Anomaly Detector Training[/bold green]")

    df = load_or_generate()
    X  = df[FEATURE_COLUMNS]
    y_true = df["is_anomaly"].map({1: -1, 0: 1})  # IF uses 1=normal, -1=anomaly

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    console.print(f"🌲 Training Isolation Forest (contamination={CONTAMINATION})...")
    model = IsolationForest(
        n_estimators=N_ESTIMATORS,
        contamination=CONTAMINATION,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(X_scaled)

    preds  = model.predict(X_scaled)
    scores = model.decision_function(X_scaled)
    df["anomaly_score"] = scores
    df["predicted"]     = (preds == -1).astype(int)

    # Evaluation against injected labels
    report = classification_report(
        df["is_anomaly"], df["predicted"],
        target_names=["normal", "anomaly"],
        zero_division=0,
    )
    console.print(f"\n[bold]Detection Report:[/bold]\n{report}")

    # Summary table
    table = Table(title="Anomaly Summary", show_header=True)
    table.add_column("Metric",  style="cyan")
    table.add_column("Value",   style="bold green")
    table.add_row("Total points",      f"{len(df):,}")
    table.add_row("Injected anomalies",f"{df['is_anomaly'].sum():,}")
    table.add_row("Detected anomalies",f"{df['predicted'].sum():,}")
    table.add_row("Avg anomaly score", f"{scores.mean():.4f}")
    console.print(table)

    # Save
    out_csv = DATA_DIR / "server_metrics_scored.csv"
    df.to_csv(out_csv, index=False)
    joblib.dump(model,  MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)

    console.print(f"\n💾 Scored data → [cyan]{out_csv}[/cyan]")
    console.print(f"💾 Model saved → [cyan]{MODEL_FILE}[/cyan]")
    console.print(f"\n[bold green]✅ Done! Now run: python dashboard.py[/bold green]\n")
    return df


if __name__ == "__main__":
    train()
