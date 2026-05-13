# Sales Analytics Dashboard

Transform raw sales data into actionable business intelligence. Generates an **interactive HTML dashboard** and a **professional PDF report** from any CSV or Excel sales dataset.

## What It Does

Drop in a sales CSV/Excel file and instantly get:

- **Executive KPI cards** — Revenue, orders, customers, AOV, growth trend
- **Time-series analysis** — Monthly revenue trends with seasonality detection
- **30-day forecast** — Linear trend projection
- **Product analytics** — Top performers by revenue and units sold
- **Customer segmentation** — RFM analysis (Recency, Frequency, Monetary)
- **Regional breakdown** — Revenue heatmap by region
- **Anomaly detection** — Automatic flagging of unusual sales days
- **AI-generated insights** — Plain-English summary of key findings
- **Interactive charts** — Powered by Plotly.js, fully responsive
- **PDF report** — Print-ready professional document

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/sales-analytics-dashboard.git
cd sales-analytics-dashboard
pip install -r requirements.txt
python main.py --demo
```

The `--demo` mode generates 180 days of realistic sample sales data, analyzes it, and produces both an HTML dashboard and PDF report.

## Usage

```bash
# Use your own data
python main.py your_sales_data.csv

# Excel file
python main.py your_sales_data.xlsx

# HTML dashboard only (no PDF)
python main.py data.csv --no-pdf

# Generate larger demo dataset
python main.py --demo --days 365
```

## Required Data Format

Your CSV/Excel file needs these columns (column order doesn't matter):

| Column | Required | Example |
|--------|----------|---------|
| `order_date` | Yes | 2024-01-15 14:30 |
| `order_id` | Yes | ORD-12345 |
| `customer_id` | Yes | CUST-789 |
| `customer_name` | No | Jane Smith |
| `product` | Yes | Wireless Headphones |
| `category` | No | Electronics |
| `region` | No | Netherlands |
| `quantity` | Yes | 2 |
| `unit_price` | Yes | 89.99 |
| `revenue` | No (auto-computed) | 179.98 |

## Output

Two files are generated in `output/`:

**HTML Dashboard** (`dashboard_*.html`)
- Open in any browser, no server needed
- Fully interactive Plotly charts (hover, zoom, pan)
- Self-contained single file (~50KB)
- Mobile-responsive layout

**PDF Report** (`report_*.pdf`)
- Print-ready professional document
- Executive summary + detailed tables
- Top products, customers, segments, anomalies
- ~3-4 pages

## Project Structure

```
sales-analytics-dashboard/
├── main.py
├── requirements.txt
├── README.md
├── src/
│   ├── analyzer.py        # Core analytics (pandas-based)
│   ├── dashboard.py       # Interactive HTML generator
│   ├── report.py          # PDF report generator
│   └── generate_data.py   # Sample data generator
├── sample_data/           # Generated demo data
└── output/                # Dashboards & reports
```

## Tech Stack

- **Python 3.10+**
- **pandas + numpy** — Data manipulation and analysis
- **Plotly.js** — Interactive visualizations (via CDN)
- **reportlab** — PDF generation
- **openpyxl** — Excel file support

## License

MIT
