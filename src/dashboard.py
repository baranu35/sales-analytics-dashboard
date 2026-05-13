"""
HTML Dashboard Generator
=========================
Creates a self-contained, interactive HTML dashboard from analysis results.
Uses Plotly.js (loaded via CDN) for charts. Output is a single HTML file
that opens in any browser, no server needed.
"""

import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DashboardBuilder:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def build(self, report, df_summary=None, filename=None) -> str:
        """Generate an interactive HTML dashboard."""
        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.output_dir, f"dashboard_{ts}.html")

        html = self._render_html(report)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)

        logger.info(f"Dashboard: {filename}")
        return filename

    def _chart_data(self, report):
        """Prepare chart data as JSON for embedding."""
        return {
            "revenue_by_month": {
                "x": list(report.revenue_by_month.keys()),
                "y": list(report.revenue_by_month.values()),
            },
            "revenue_by_dow": {
                "x": list(report.revenue_by_day_of_week.keys()),
                "y": list(report.revenue_by_day_of_week.values()),
            },
            "top_products": {
                "x": [p["product"] for p in report.revenue_by_product[:10]],
                "y": [p["revenue"] for p in report.revenue_by_product[:10]],
            },
            "by_category": {
                "labels": [c["category"] for c in report.revenue_by_category],
                "values": [c["revenue"] for c in report.revenue_by_category],
            },
            "by_region": {
                "x": [r["region"] for r in report.revenue_by_region],
                "y": [r["revenue"] for r in report.revenue_by_region],
            },
            "segments": {
                "labels": list(report.customer_segments.keys()),
                "values": list(report.customer_segments.values()),
            },
            "forecast": {
                "x": list(report.forecast.keys()),
                "y": list(report.forecast.values()),
            },
        }

    def _render_html(self, report) -> str:
        data = self._chart_data(report)
        data_json = json.dumps(data)

        # Build customer table rows
        customer_rows = ""
        for c in report.top_customers[:10]:
            customer_rows += f"""
                <tr>
                    <td>{c.get('customer_name', 'Unknown')}</td>
                    <td>{c.get('orders', 0)}</td>
                    <td class="num">EUR {c.get('revenue', 0):,.2f}</td>
                    <td>{c.get('last_order', '')}</td>
                </tr>"""

        # Build product table rows
        product_rows = ""
        for p in report.revenue_by_product[:10]:
            product_rows += f"""
                <tr>
                    <td>{p['product']}</td>
                    <td class="num">{int(p.get('units', 0))}</td>
                    <td class="num">{int(p.get('orders', 0))}</td>
                    <td class="num">EUR {p['revenue']:,.2f}</td>
                </tr>"""

        # Build insights list
        insights_html = ""
        for ins in report.insights:
            insights_html += f'<li>{ins}</li>'

        # Build anomalies list
        anomalies_html = ""
        for a in report.anomalies[:5]:
            badge_class = "badge-high" if a['type'] == 'High' else "badge-low"
            anomalies_html += f"""
                <div class="anomaly">
                    <span class="badge {badge_class}">{a['type']}</span>
                    <strong>{a['date']}</strong>
                    <span>EUR {a['revenue']:,.2f}</span>
                    <span class="muted">({a['deviation']:+.1f} std dev)</span>
                </div>"""
        if not anomalies_html:
            anomalies_html = '<p class="muted">No significant anomalies detected.</p>'

        # Growth indicator
        growth = report.growth_rate
        growth_class = "growth-pos" if growth > 0 else "growth-neg" if growth < 0 else "growth-flat"
        growth_arrow = "▲" if growth > 0 else "▼" if growth < 0 else "→"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Sales Analytics Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        background: #f5f7fa;
        color: #1a202c;
        line-height: 1.5;
    }}
    .header {{
        background: linear-gradient(135deg, #2F5496 0%, #1e3a6f 100%);
        color: white;
        padding: 32px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }}
    .header h1 {{ font-size: 28px; font-weight: 700; }}
    .header .subtitle {{ opacity: 0.85; margin-top: 4px; font-size: 14px; }}

    .container {{ max-width: 1400px; margin: 0 auto; padding: 24px; }}

    .kpi-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }}
    .kpi {{
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        border-left: 4px solid #2F5496;
    }}
    .kpi .label {{ font-size: 12px; color: #718096; text-transform: uppercase; letter-spacing: 0.5px; }}
    .kpi .value {{ font-size: 24px; font-weight: 700; margin-top: 6px; color: #1a202c; }}
    .kpi .sub {{ font-size: 12px; color: #718096; margin-top: 4px; }}

    .growth-pos {{ color: #38a169; }}
    .growth-neg {{ color: #e53e3e; }}
    .growth-flat {{ color: #718096; }}

    .grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
        gap: 20px;
        margin-bottom: 24px;
    }}
    .card {{
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }}
    .card h2 {{ font-size: 16px; margin-bottom: 16px; color: #2d3748; }}
    .card .chart {{ height: 320px; }}

    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th {{
        text-align: left; padding: 10px 8px; background: #f7fafc;
        font-weight: 600; color: #4a5568; border-bottom: 2px solid #e2e8f0; font-size: 12px;
        text-transform: uppercase; letter-spacing: 0.3px;
    }}
    td {{ padding: 10px 8px; border-bottom: 1px solid #edf2f7; }}
    td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    tr:hover td {{ background: #f7fafc; }}

    .insights {{
        background: linear-gradient(135deg, #fff7ed 0%, #fef3c7 100%);
        border-left: 4px solid #f59e0b;
    }}
    .insights ul {{ list-style: none; }}
    .insights li {{
        padding: 8px 0; border-bottom: 1px solid #fde68a;
        position: relative; padding-left: 24px;
    }}
    .insights li:before {{
        content: "→"; position: absolute; left: 0;
        color: #f59e0b; font-weight: bold;
    }}
    .insights li:last-child {{ border-bottom: none; }}

    .anomaly {{
        display: flex; align-items: center; gap: 12px;
        padding: 10px; border-radius: 6px; background: #f7fafc; margin-bottom: 6px;
    }}
    .badge {{
        padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 700;
        text-transform: uppercase;
    }}
    .badge-high {{ background: #c6f6d5; color: #22543d; }}
    .badge-low {{ background: #fed7d7; color: #742a2a; }}
    .muted {{ color: #718096; font-size: 12px; }}

    .footer {{
        text-align: center; padding: 24px; color: #718096; font-size: 12px;
        border-top: 1px solid #e2e8f0; background: white; margin-top: 24px;
    }}
</style>
</head>
<body>

<div class="header">
    <h1>Sales Analytics Dashboard</h1>
    <div class="subtitle">Period: {report.date_range[0]} → {report.date_range[1]}</div>
</div>

<div class="container">

    <div class="kpi-grid">
        <div class="kpi">
            <div class="label">Total Revenue</div>
            <div class="value">EUR {report.total_revenue:,.0f}</div>
            <div class="sub {growth_class}">{growth_arrow} {abs(growth):.1f}% vs prior period</div>
        </div>
        <div class="kpi">
            <div class="label">Total Orders</div>
            <div class="value">{report.total_orders:,}</div>
            <div class="sub">Avg: EUR {report.avg_order_value:,.2f}</div>
        </div>
        <div class="kpi">
            <div class="label">Customers</div>
            <div class="value">{report.total_customers:,}</div>
            <div class="sub">Unique buyers</div>
        </div>
        <div class="kpi">
            <div class="label">Products</div>
            <div class="value">{report.total_products:,}</div>
            <div class="sub">Active SKUs</div>
        </div>
        <div class="kpi">
            <div class="label">Trend</div>
            <div class="value" style="font-size: 18px;">{report.trend or "Stable"}</div>
            <div class="sub">Last 30 days</div>
        </div>
    </div>

    <div class="card insights">
        <h2>Key Insights</h2>
        <ul>{insights_html}</ul>
    </div>

    <div class="grid">
        <div class="card">
            <h2>Revenue Trend (Monthly)</h2>
            <div id="chart_monthly" class="chart"></div>
        </div>
        <div class="card">
            <h2>30-Day Forecast</h2>
            <div id="chart_forecast" class="chart"></div>
        </div>
    </div>

    <div class="grid">
        <div class="card">
            <h2>Top 10 Products by Revenue</h2>
            <div id="chart_products" class="chart"></div>
        </div>
        <div class="card">
            <h2>Revenue by Category</h2>
            <div id="chart_category" class="chart"></div>
        </div>
    </div>

    <div class="grid">
        <div class="card">
            <h2>Revenue by Region</h2>
            <div id="chart_region" class="chart"></div>
        </div>
        <div class="card">
            <h2>Customer Segmentation (RFM)</h2>
            <div id="chart_segments" class="chart"></div>
        </div>
    </div>

    <div class="card">
        <h2>Revenue by Day of Week</h2>
        <div id="chart_dow" class="chart"></div>
    </div>

    <div class="grid">
        <div class="card">
            <h2>Top 10 Customers</h2>
            <table>
                <thead><tr>
                    <th>Customer</th><th>Orders</th><th>Revenue</th><th>Last Order</th>
                </tr></thead>
                <tbody>{customer_rows}</tbody>
            </table>
        </div>
        <div class="card">
            <h2>Top 10 Products</h2>
            <table>
                <thead><tr>
                    <th>Product</th><th>Units</th><th>Orders</th><th>Revenue</th>
                </tr></thead>
                <tbody>{product_rows}</tbody>
            </table>
        </div>
    </div>

    <div class="card">
        <h2>Revenue Anomalies</h2>
        {anomalies_html}
    </div>

</div>

<div class="footer">
    Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")} · Sales Analytics Dashboard
</div>

<script>
const data = {data_json};
const palette = ['#2F5496', '#38a169', '#f59e0b', '#e53e3e', '#805ad5', '#319795', '#dd6b20', '#3182ce'];
const baseLayout = {{
    margin: {{l: 50, r: 20, t: 20, b: 50}},
    paper_bgcolor: 'white', plot_bgcolor: 'white',
    font: {{family: '-apple-system, sans-serif', size: 12, color: '#4a5568'}},
}};
const config = {{ responsive: true, displayModeBar: false }};

// Monthly revenue
Plotly.newPlot('chart_monthly', [{{
    x: data.revenue_by_month.x, y: data.revenue_by_month.y,
    type: 'scatter', mode: 'lines+markers', fill: 'tozeroy',
    line: {{color: '#2F5496', width: 3}}, marker: {{size: 8}},
    fillcolor: 'rgba(47, 84, 150, 0.1)',
}}], {{...baseLayout, xaxis: {{title: ''}}, yaxis: {{title: 'Revenue (EUR)'}}}}, config);

// Forecast
Plotly.newPlot('chart_forecast', [{{
    x: data.forecast.x, y: data.forecast.y,
    type: 'scatter', mode: 'lines', line: {{color: '#f59e0b', width: 2, dash: 'dash'}},
    fill: 'tozeroy', fillcolor: 'rgba(245, 158, 11, 0.1)',
}}], {{...baseLayout, xaxis: {{title: ''}}, yaxis: {{title: 'Forecasted Revenue (EUR)'}}}}, config);

// Top products
Plotly.newPlot('chart_products', [{{
    y: data.top_products.x.slice().reverse(),
    x: data.top_products.y.slice().reverse(),
    type: 'bar', orientation: 'h', marker: {{color: '#2F5496'}},
}}], {{...baseLayout, margin: {{l: 150, r: 20, t: 20, b: 50}}, xaxis: {{title: 'Revenue (EUR)'}}}}, config);

// Categories
Plotly.newPlot('chart_category', [{{
    labels: data.by_category.labels, values: data.by_category.values,
    type: 'pie', hole: 0.5, marker: {{colors: palette}},
}}], {{...baseLayout, showlegend: true}}, config);

// Region
Plotly.newPlot('chart_region', [{{
    x: data.by_region.x, y: data.by_region.y, type: 'bar',
    marker: {{color: palette}},
}}], {{...baseLayout, yaxis: {{title: 'Revenue (EUR)'}}}}, config);

// Segments
Plotly.newPlot('chart_segments', [{{
    labels: data.segments.labels, values: data.segments.values,
    type: 'pie', marker: {{colors: ['#38a169', '#2F5496', '#3182ce', '#f59e0b', '#e53e3e']}},
}}], {{...baseLayout, showlegend: true}}, config);

// DOW
Plotly.newPlot('chart_dow', [{{
    x: data.revenue_by_dow.x, y: data.revenue_by_dow.y, type: 'bar',
    marker: {{color: '#2F5496'}},
}}], {{...baseLayout, yaxis: {{title: 'Revenue (EUR)'}}}}, config);
</script>

</body>
</html>"""
        return html
