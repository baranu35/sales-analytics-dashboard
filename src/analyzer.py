"""
Sales Analytics Engine
=======================
Core analytics: revenue trends, customer segmentation, product performance,
seasonality detection, anomaly detection, and forecasting.
"""

import pandas as pd
import numpy as np
import logging
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class AnalysisReport:
    """Container for all analysis results."""
    total_revenue: float = 0.0
    total_orders: int = 0
    total_customers: int = 0
    total_products: int = 0
    avg_order_value: float = 0.0
    date_range: tuple = ("", "")

    revenue_by_month: dict = field(default_factory=dict)
    revenue_by_day_of_week: dict = field(default_factory=dict)
    revenue_by_product: list = field(default_factory=list)
    revenue_by_category: list = field(default_factory=list)
    revenue_by_region: list = field(default_factory=list)

    top_customers: list = field(default_factory=list)
    customer_segments: dict = field(default_factory=dict)

    growth_rate: float = 0.0
    trend: str = ""
    seasonality_detected: bool = False
    anomalies: list = field(default_factory=list)
    forecast: dict = field(default_factory=dict)

    insights: list = field(default_factory=list)
    generated_at: str = ""

    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.now().isoformat()


class SalesAnalyzer:
    """
    Analyze sales data and extract business insights.

    Expects a pandas DataFrame with columns:
    - order_date (datetime)
    - order_id (string/int)
    - customer_id (string/int)
    - customer_name (string)
    - product (string)
    - category (string, optional)
    - region (string, optional)
    - quantity (numeric)
    - unit_price (numeric)
    - revenue (numeric, computed if missing)
    """

    REQUIRED_COLUMNS = ["order_date", "order_id", "customer_id", "product", "quantity", "unit_price"]

    def __init__(self, df: pd.DataFrame):
        self.df = self._prepare_data(df.copy())
        self.report = AnalysisReport()

    def _prepare_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and clean input data."""
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        missing = [c for c in self.REQUIRED_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
        df = df.dropna(subset=["order_date"])

        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)

        if "revenue" not in df.columns:
            df["revenue"] = df["quantity"] * df["unit_price"]
        else:
            df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(df["quantity"] * df["unit_price"])

        for optional in ["category", "region", "customer_name"]:
            if optional not in df.columns:
                df[optional] = "Unknown"

        df = df.sort_values("order_date").reset_index(drop=True)
        logger.info(f"Prepared {len(df)} rows spanning {df['order_date'].min().date()} to {df['order_date'].max().date()}")
        return df

    # ── Core Stats ─────────────────────────────────────────────────
    def _compute_overview(self):
        r = self.report
        r.total_revenue = float(self.df["revenue"].sum())
        r.total_orders = int(self.df["order_id"].nunique())
        r.total_customers = int(self.df["customer_id"].nunique())
        r.total_products = int(self.df["product"].nunique())
        r.avg_order_value = round(r.total_revenue / max(r.total_orders, 1), 2)
        r.date_range = (
            self.df["order_date"].min().strftime("%Y-%m-%d"),
            self.df["order_date"].max().strftime("%Y-%m-%d"),
        )

    # ── Time Series ────────────────────────────────────────────────
    def _compute_time_series(self):
        df = self.df.copy()
        df["month"] = df["order_date"].dt.to_period("M").astype(str)
        df["day_of_week"] = df["order_date"].dt.day_name()

        monthly = df.groupby("month")["revenue"].sum().round(2)
        self.report.revenue_by_month = monthly.to_dict()

        dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        dow = df.groupby("day_of_week")["revenue"].sum().reindex(dow_order, fill_value=0).round(2)
        self.report.revenue_by_day_of_week = dow.to_dict()

        # Growth rate (last 30 days vs prior 30 days)
        last_date = df["order_date"].max()
        last_30 = df[df["order_date"] > last_date - timedelta(days=30)]["revenue"].sum()
        prior_30 = df[(df["order_date"] > last_date - timedelta(days=60)) &
                      (df["order_date"] <= last_date - timedelta(days=30))]["revenue"].sum()
        if prior_30 > 0:
            self.report.growth_rate = round((last_30 - prior_30) / prior_30 * 100, 1)
            if self.report.growth_rate > 5:
                self.report.trend = "Strong growth"
            elif self.report.growth_rate > 0:
                self.report.trend = "Modest growth"
            elif self.report.growth_rate > -5:
                self.report.trend = "Stable"
            else:
                self.report.trend = "Declining"

    # ── Product / Category / Region ────────────────────────────────
    def _compute_breakdowns(self):
        prod = (self.df.groupby("product")
                .agg(revenue=("revenue", "sum"), units=("quantity", "sum"), orders=("order_id", "nunique"))
                .round(2).sort_values("revenue", ascending=False).head(20).reset_index())
        self.report.revenue_by_product = prod.to_dict("records")

        cat = (self.df.groupby("category")
               .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
               .round(2).sort_values("revenue", ascending=False).reset_index())
        self.report.revenue_by_category = cat.to_dict("records")

        reg = (self.df.groupby("region")
               .agg(revenue=("revenue", "sum"), customers=("customer_id", "nunique"))
               .round(2).sort_values("revenue", ascending=False).reset_index())
        self.report.revenue_by_region = reg.to_dict("records")

    # ── Customer Analysis ──────────────────────────────────────────
    def _compute_customers(self):
        cust = (self.df.groupby(["customer_id", "customer_name"])
                .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"),
                     first_order=("order_date", "min"), last_order=("order_date", "max"))
                .sort_values("revenue", ascending=False).head(20).reset_index())
        cust["revenue"] = cust["revenue"].round(2)
        cust["first_order"] = cust["first_order"].dt.strftime("%Y-%m-%d")
        cust["last_order"] = cust["last_order"].dt.strftime("%Y-%m-%d")
        self.report.top_customers = cust.to_dict("records")

        # RFM-style segmentation
        last_date = self.df["order_date"].max()
        rfm = self.df.groupby("customer_id").agg(
            recency=("order_date", lambda x: (last_date - x.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
        )

        if len(rfm) >= 4:
            rfm["r_score"] = pd.qcut(rfm["recency"], 4, labels=[4, 3, 2, 1], duplicates="drop").astype(int)
            rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
            rfm["m_score"] = pd.qcut(rfm["monetary"], 4, labels=[1, 2, 3, 4], duplicates="drop").astype(int)
            rfm["rfm_total"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

            def segment(row):
                if row["rfm_total"] >= 10: return "VIP"
                if row["rfm_total"] >= 8: return "Loyal"
                if row["rfm_total"] >= 6: return "Regular"
                if row["r_score"] <= 2: return "At Risk"
                return "New / Occasional"

            rfm["segment"] = rfm.apply(segment, axis=1)
            self.report.customer_segments = rfm["segment"].value_counts().to_dict()

    # ── Anomaly Detection ──────────────────────────────────────────
    def _detect_anomalies(self):
        """Find days with unusual revenue (>2 std deviations from mean)."""
        daily = self.df.groupby(self.df["order_date"].dt.date)["revenue"].sum()
        if len(daily) < 7:
            return

        mean, std = daily.mean(), daily.std()
        if std == 0:
            return

        z_scores = (daily - mean) / std
        anomalies = daily[abs(z_scores) > 2]

        self.report.anomalies = [
            {
                "date": str(d),
                "revenue": round(r, 2),
                "deviation": round(z_scores[d], 2),
                "type": "High" if z_scores[d] > 0 else "Low",
            }
            for d, r in anomalies.items()
        ][:10]

    # ── Forecasting ────────────────────────────────────────────────
    def _forecast(self, days_ahead: int = 30):
        """Simple moving average + trend forecast."""
        daily = self.df.groupby(self.df["order_date"].dt.date)["revenue"].sum()
        if len(daily) < 14:
            return

        recent = daily.tail(min(60, len(daily)))
        x = np.arange(len(recent))
        y = recent.values

        # Linear regression for trend
        slope, intercept = np.polyfit(x, y, 1)
        last_x = len(recent)

        forecast = {}
        last_date = pd.to_datetime(daily.index[-1])
        for i in range(1, days_ahead + 1):
            future_x = last_x + i - 1
            predicted = max(0, slope * future_x + intercept)
            future_date = (last_date + timedelta(days=i)).strftime("%Y-%m-%d")
            forecast[future_date] = round(float(predicted), 2)

        self.report.forecast = forecast

    # ── Insights ───────────────────────────────────────────────────
    def _generate_insights(self):
        r = self.report
        insights = []

        if r.trend:
            insights.append(f"Revenue trend: {r.trend} ({r.growth_rate:+.1f}% vs prior 30 days)")

        if r.revenue_by_product:
            top = r.revenue_by_product[0]
            share = top["revenue"] / r.total_revenue * 100
            insights.append(f"Top product '{top['product']}' generates {share:.1f}% of total revenue")

        if r.revenue_by_region:
            top_reg = r.revenue_by_region[0]
            insights.append(f"Strongest region: {top_reg['region']} (EUR {top_reg['revenue']:,.0f})")

        if r.customer_segments:
            vip = r.customer_segments.get("VIP", 0)
            total_seg = sum(r.customer_segments.values())
            if vip > 0:
                insights.append(f"{vip} VIP customers ({vip/total_seg*100:.1f}% of base) drive disproportionate revenue")

        if r.revenue_by_day_of_week:
            best_day = max(r.revenue_by_day_of_week, key=r.revenue_by_day_of_week.get)
            insights.append(f"Best sales day: {best_day}")

        if r.anomalies:
            high = sum(1 for a in r.anomalies if a["type"] == "High")
            low = sum(1 for a in r.anomalies if a["type"] == "Low")
            insights.append(f"Detected {high} unusually high and {low} unusually low revenue days")

        if r.avg_order_value:
            insights.append(f"Average order value: EUR {r.avg_order_value:,.2f}")

        r.insights = insights

    # ── Main Entry ─────────────────────────────────────────────────
    def analyze(self) -> AnalysisReport:
        logger.info("Running analysis...")
        self._compute_overview()
        self._compute_time_series()
        self._compute_breakdowns()
        self._compute_customers()
        self._detect_anomalies()
        self._forecast()
        self._generate_insights()
        logger.info(f"Analysis complete: {self.report.total_orders} orders, EUR {self.report.total_revenue:,.2f}")
        return self.report
