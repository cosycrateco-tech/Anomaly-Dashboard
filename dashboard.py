"""
Anomaly Detection Dashboard — Interactive HTML Dashboard
=========================================================
Author : Ayabonga | Trishield Analytics & Security
File   : dashboard.py
Desc   : Generates a fully interactive HTML dashboard with Plotly charts
         showing time-series metrics, anomaly scores, and a summary report.
         Opens automatically in your browser.

Usage  : python dashboard.py
         python dashboard.py --no-open   (generate without opening browser)
"""

import argparse
import webbrowser
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from rich.console import Console
from pathlib import Path

from config import DATA_DIR, REPORTS_DIR, FEATURE_COLUMNS, REPORT_FILE
from detector import MODEL_FILE, SCALER_FILE

console = Console()


def load_scored_data() -> pd.DataFrame:
    scored = DATA_DIR / "server_metrics_scored.csv"
    if not scored.exists():
        console.print("[yellow]Scored data not found. Running detector first...[/yellow]")
        from detector import train
        return train()
    return pd.read_csv(scored, parse_dates=["timestamp"])


def build_dashboard(df: pd.DataFrame) -> str:
    anomalies = df[df["predicted"] == 1]
    normal    = df[df["predicted"] == 0]

    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=(
            "CPU Usage (%)", "Memory Usage (%)",
            "Network In (MB/s)", "Network Out (MB/s)",
            "Disk I/O (MB/s)", "Response Time (ms)",
            "Anomaly Score Over Time", "Anomaly Distribution",
        ),
        vertical_spacing=0.08,
        horizontal_spacing=0.08,
    )

    metric_positions = [
        ("cpu_usage",     1, 1),
        ("memory_usage",  1, 2),
        ("network_in",    2, 1),
        ("network_out",   2, 2),
        ("disk_io",       3, 1),
        ("response_time", 3, 2),
    ]

    for col, row, col_pos in metric_positions:
        # Normal points
        fig.add_trace(go.Scatter(
            x=normal["timestamp"], y=normal[col],
            mode="lines", name="Normal",
            line=dict(color="#1D9E75", width=1),
            showlegend=(col == "cpu_usage"),
        ), row=row, col=col_pos)

        # Anomaly points
        fig.add_trace(go.Scatter(
            x=anomalies["timestamp"], y=anomalies[col],
            mode="markers", name="Anomaly",
            marker=dict(color="#D85A30", size=6, symbol="x"),
            showlegend=(col == "cpu_usage"),
        ), row=row, col=col_pos)

    # Anomaly score line
    fig.add_trace(go.Scatter(
        x=df["timestamp"], y=df["anomaly_score"],
        mode="lines", name="Anomaly Score",
        line=dict(color="#378ADD", width=1.5),
        showlegend=False,
    ), row=4, col=1)
    fig.add_hline(y=0, line_dash="dash", line_color="#D85A30", row=4, col=1)

    # Anomaly distribution histogram
    fig.add_trace(go.Histogram(
        x=df["anomaly_score"], nbinsx=50,
        marker_color="#7F77DD", showlegend=False,
        name="Score Distribution",
    ), row=4, col=2)

    n_anomalies  = int(df["predicted"].sum())
    anomaly_rate = n_anomalies / len(df) * 100

    fig.update_layout(
        title=dict(
            text=f"<b>Trishield Anomaly Detection Dashboard</b>"
                 f"<br><sup>Built by Ayabonga | {len(df):,} data points · "
                 f"{n_anomalies} anomalies detected ({anomaly_rate:.1f}%)</sup>",
            font=dict(size=20),
        ),
        height=1200,
        template="plotly_white",
        font=dict(family="system-ui, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        paper_bgcolor="#fafaf8",
        plot_bgcolor="#ffffff",
    )

    html = fig.to_html(full_html=True, include_plotlyjs="cdn")

    # Inject summary banner
    summary = f"""
    <div style="font-family:system-ui;max-width:1200px;margin:0 auto;padding:16px 24px;
         background:#E1F5EE;border-left:4px solid #1D9E75;margin-bottom:-10px">
      <b style="color:#0F6E56">Trishield Analytics &amp; Security</b> &nbsp;·&nbsp;
      Built by <b>Ayabonga</b> &nbsp;|&nbsp;
      <span style="color:#D85A30">⚠ {n_anomalies} anomalies</span> detected
      out of {len(df):,} data points &nbsp;·&nbsp;
      Anomaly rate: <b>{anomaly_rate:.1f}%</b>
    </div>
    """
    html = html.replace("<body>", f"<body>{summary}")
    return html


def run(open_browser: bool = True):
    console.rule("[bold green]Trishield — Anomaly Dashboard[/bold green]")
    df = load_scored_data()
    console.print(f"📊 Loaded [bold]{len(df):,}[/bold] data points")

    html = build_dashboard(df)
    REPORT_FILE.parent.mkdir(exist_ok=True)
    REPORT_FILE.write_text(html, encoding="utf-8")
    console.print(f"✅ Dashboard saved → [cyan]{REPORT_FILE}[/cyan]")

    if open_browser:
        webbrowser.open(f"file://{REPORT_FILE.resolve()}")
        console.print("🌐 Opened in browser\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trishield Anomaly Dashboard")
    parser.add_argument("--no-open", action="store_true", help="Don't open browser automatically")
    args = parser.parse_args()
    run(open_browser=not args.no_open)
