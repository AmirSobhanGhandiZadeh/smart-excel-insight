from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Headless-safe for servers and CI

import matplotlib.pyplot as plt
import pandas as pd


REQUIRED_COLUMNS = {
    "shipment_id",
    "date",
    "origin",
    "destination",
    "weight_kg",
    "cost",
    "status",
}


@dataclass
class ReportPaths:
    text_report: str
    status_chart: str
    monthly_trend_chart: str
    origin_chart: str


class ShipmentAnalyzer:
    """
    Analyze shipment Excel files and generate metrics, charts, and reports.
    """

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.df = self._load_and_validate()

    def _load_and_validate(self) -> pd.DataFrame:
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"File not found: {self.file_path}")

        df = pd.read_excel(self.file_path)

        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["weight_kg"] = pd.to_numeric(df["weight_kg"], errors="coerce")
        df["cost"] = pd.to_numeric(df["cost"], errors="coerce")
        df["status"] = df["status"].astype(str).str.lower().str.strip()
        df["origin"] = df["origin"].astype(str).str.strip()
        df["destination"] = df["destination"].astype(str).str.strip()

        df = df.dropna(subset=["date", "weight_kg", "cost", "status", "origin", "destination"])
        df = df[df["shipment_id"].notna()]

        return df

    def summary_metrics(self) -> dict[str, Any]:
        total_shipments = int(len(self.df))
        total_cost = float(self.df["cost"].sum())
        avg_cost = float(self.df["cost"].mean()) if total_shipments else 0.0
        total_weight = float(self.df["weight_kg"].sum()) if total_shipments else 0.0
        delivered_count = int((self.df["status"] == "delivered").sum())
        pending_count = int((self.df["status"] == "pending").sum())
        canceled_count = int((self.df["status"] == "canceled").sum())
        returned_count = int((self.df["status"] == "returned").sum())
        delivery_rate = round((delivered_count / total_shipments) * 100, 2) if total_shipments else 0.0

        return {
            "total_shipments": total_shipments,
            "total_cost": round(total_cost, 2),
            "avg_cost": round(avg_cost, 2),
            "total_weight": round(total_weight, 2),
            "delivered_count": delivered_count,
            "pending_count": pending_count,
            "canceled_count": canceled_count,
            "returned_count": returned_count,
            "delivery_rate": delivery_rate,
        }

    def status_distribution(self) -> pd.DataFrame:
        counts = self.df["status"].value_counts().reset_index()
        counts.columns = ["status", "count"]
        return counts

    def top_routes(self, limit: int = 5) -> pd.DataFrame:
        routes = (
            self.df.groupby(["origin", "destination"])
            .size()
            .reset_index(name="count")
            .sort_values(by=["count", "origin", "destination"], ascending=[False, True, True])
            .head(limit)
            .reset_index(drop=True)
        )
        return routes

    def monthly_trend(self) -> pd.DataFrame:
        monthly = (
            self.df.assign(month=self.df["date"].dt.to_period("M").dt.to_timestamp())
            .groupby("month")
            .size()
            .reset_index(name="count")
            .sort_values("month")
            .reset_index(drop=True)
        )
        return monthly

    def cost_by_origin(self) -> pd.DataFrame:
        origin_cost = (
            self.df.groupby("origin")["cost"]
            .sum()
            .reset_index()
            .sort_values("cost", ascending=False)
            .reset_index(drop=True)
        )
        origin_cost["cost"] = origin_cost["cost"].round(2)
        return origin_cost

    def generate_charts(self, output_dir: str) -> dict[str, str]:
        os.makedirs(output_dir, exist_ok=True)

        status_chart = os.path.join(output_dir, "status_chart.png")
        monthly_chart = os.path.join(output_dir, "monthly_trend_chart.png")
        origin_chart = os.path.join(output_dir, "origin_cost_chart.png")

        self._plot_status_distribution(status_chart)
        self._plot_monthly_trend(monthly_chart)
        self._plot_origin_cost(origin_chart)

        return {
            "status_chart": status_chart,
            "monthly_trend_chart": monthly_chart,
            "origin_chart": origin_chart,
        }

    def export_text_report(self, output_path: str) -> str:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        metrics = self.summary_metrics()
        status_df = self.status_distribution()
        routes_df = self.top_routes()
        monthly_df = self.monthly_trend()

        lines = []
        lines.append("SMART EXCEL INSIGHT REPORT")
        lines.append("=" * 32)
        lines.append("")
        lines.append("Summary")
        lines.append("-" * 10)
        lines.append(f"Total shipments: {metrics['total_shipments']}")
        lines.append(f"Total cost: {metrics['total_cost']}")
        lines.append(f"Average cost: {metrics['avg_cost']}")
        lines.append(f"Total weight: {metrics['total_weight']}")
        lines.append(f"Delivery rate: {metrics['delivery_rate']}%")
        lines.append("")
        lines.append("Status distribution")
        lines.append("-" * 20)
        for _, row in status_df.iterrows():
            lines.append(f"{row['status']}: {int(row['count'])}")
        lines.append("")
        lines.append("Top routes")
        lines.append("-" * 10)
        for _, row in routes_df.iterrows():
            lines.append(f"{row['origin']} -> {row['destination']}: {int(row['count'])}")
        lines.append("")
        lines.append("Monthly trend")
        lines.append("-" * 13)
        for _, row in monthly_df.iterrows():
            lines.append(f"{row['month'].strftime('%Y-%m')}: {int(row['count'])}")

        with open(output_path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines))

        return output_path

    def generate_html_report(self, output_path: str, chart_paths: dict[str, str]) -> str:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        metrics = self.summary_metrics()
        status_df = self.status_distribution()
        routes_df = self.top_routes()
        monthly_df = self.monthly_trend()
        origin_df = self.cost_by_origin()

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Smart Excel Insight Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 40px; color: #111827; }}
    h1, h2 {{ color: #111827; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }}
    .card {{ border: 1px solid #e5e7eb; border-radius: 14px; padding: 16px; background: #fff; }}
    .metric {{ font-size: 28px; font-weight: 700; margin-top: 8px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
    th, td {{ border: 1px solid #e5e7eb; padding: 10px; text-align: left; }}
    th {{ background: #f9fafb; }}
    img {{ max-width: 100%; border: 1px solid #e5e7eb; border-radius: 12px; margin-top: 12px; }}
    .section {{ margin-top: 32px; }}
  </style>
</head>
<body>
  <h1>Smart Excel Insight Report</h1>

  <div class="grid">
    <div class="card"><div>Total Shipments</div><div class="metric">{metrics["total_shipments"]}</div></div>
    <div class="card"><div>Total Cost</div><div class="metric">{metrics["total_cost"]}</div></div>
    <div class="card"><div>Average Cost</div><div class="metric">{metrics["avg_cost"]}</div></div>
    <div class="card"><div>Delivery Rate</div><div class="metric">{metrics["delivery_rate"]}%</div></div>
  </div>

  <div class="section">
    <h2>Status Distribution</h2>
    <table>
      <thead><tr><th>Status</th><th>Count</th></tr></thead>
      <tbody>
        {"".join(f"<tr><td>{row['status']}</td><td>{int(row['count'])}</td></tr>" for _, row in status_df.iterrows())}
      </tbody>
    </table>
    <img src="{chart_paths['status_chart']}" alt="Status chart" />
  </div>

  <div class="section">
    <h2>Top Routes</h2>
    <table>
      <thead><tr><th>Origin</th><th>Destination</th><th>Count</th></tr></thead>
      <tbody>
        {"".join(f"<tr><td>{row['origin']}</td><td>{row['destination']}</td><td>{int(row['count'])}</td></tr>" for _, row in routes_df.iterrows())}
      </tbody>
    </table>
  </div>

  <div class="section">
    <h2>Monthly Trend</h2>
    <table>
      <thead><tr><th>Month</th><th>Count</th></tr></thead>
      <tbody>
        {"".join(f"<tr><td>{row['month'].strftime('%Y-%m')}</td><td>{int(row['count'])}</td></tr>" for _, row in monthly_df.iterrows())}
      </tbody>
    </table>
    <img src="{chart_paths['monthly_trend_chart']}" alt="Monthly trend chart" />
  </div>

  <div class="section">
    <h2>Cost by Origin</h2>
    <table>
      <thead><tr><th>Origin</th><th>Total Cost</th></tr></thead>
      <tbody>
        {"".join(f"<tr><td>{row['origin']}</td><td>{row['cost']}</td></tr>" for _, row in origin_df.iterrows())}
      </tbody>
    </table>
    <img src="{chart_paths['origin_chart']}" alt="Origin cost chart" />
  </div>
</body>
</html>
"""
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(html)

        return output_path

    def _plot_status_distribution(self, output_path: str) -> None:
        counts = self.df["status"].value_counts()

        plt.figure(figsize=(7, 7))
        counts.plot(kind="pie", autopct="%1.1f%%", startangle=90, ylabel="")
        plt.title("Shipment Status Distribution")
        plt.tight_layout()
        plt.savefig(output_path, dpi=160)
        plt.close()

    def _plot_monthly_trend(self, output_path: str) -> None:
        monthly = self.monthly_trend()

        plt.figure(figsize=(10, 5))
        plt.plot(monthly["month"], monthly["count"], marker="o")
        plt.title("Monthly Shipment Trend")
        plt.xlabel("Month")
        plt.ylabel("Shipments")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path, dpi=160)
        plt.close()

    def _plot_origin_cost(self, output_path: str) -> None:
        origin_cost = self.cost_by_origin()

        plt.figure(figsize=(9, 5))
        plt.bar(origin_cost["origin"], origin_cost["cost"])
        plt.title("Total Cost by Origin")
        plt.xlabel("Origin")
        plt.ylabel("Cost")
        plt.xticks(rotation=20)
        plt.tight_layout()
        plt.savefig(output_path, dpi=160)
        plt.close()

    def build_full_report(self, output_dir: str) -> ReportPaths:
        os.makedirs(output_dir, exist_ok=True)

        chart_paths = self.generate_charts(output_dir)
        text_report = self.export_text_report(os.path.join(output_dir, "shipment_report.txt"))

        return ReportPaths(
            text_report=text_report,
            status_chart=chart_paths["status_chart"],
            monthly_trend_chart=chart_paths["monthly_trend_chart"],
            origin_chart=chart_paths["origin_chart"],
        )