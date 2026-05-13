#!/usr/bin/env python3
"""
Sales Analytics Dashboard — Main Entry Point
=============================================
Usage:
    python main.py data.csv                    # Analyze CSV file
    python main.py data.xlsx                   # Analyze Excel file
    python main.py --demo                      # Generate sample data & analyze
    python main.py data.csv --no-pdf           # Skip PDF report (HTML only)
    python main.py data.csv --no-html          # Skip HTML dashboard
"""

import argparse
import sys
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%H:%M:%S")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from src.analyzer import SalesAnalyzer
from src.dashboard import DashboardBuilder
from src.report import ReportGenerator
from src.generate_data import generate_sample_data


def load_data(filepath: str) -> pd.DataFrame:
    """Load data from CSV or Excel file."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".csv":
        return pd.read_csv(filepath)
    elif ext in (".xlsx", ".xls"):
        return pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Use .csv or .xlsx")


def main():
    parser = argparse.ArgumentParser(description="Sales Analytics Dashboard Generator.")
    parser.add_argument("file", nargs="?", help="Path to sales data CSV or Excel file")
    parser.add_argument("--demo", action="store_true", help="Generate sample data and analyze it")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument("--no-html", action="store_true", help="Skip HTML dashboard")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF report")
    parser.add_argument("--days", type=int, default=180, help="Days of sample data (with --demo)")
    args = parser.parse_args()

    if not args.file and not args.demo:
        parser.print_help()
        print("\nQuick start: python main.py --demo")
        sys.exit(0)

    if args.demo:
        print(f"\nGenerating {args.days} days of sample sales data...")
        filepath = generate_sample_data("sample_data/sales_data.csv", days=args.days)
    else:
        filepath = args.file
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            sys.exit(1)

    print(f"\nLoading data from: {filepath}")
    df = load_data(filepath)
    print(f"Loaded {len(df):,} rows with columns: {list(df.columns)}")

    print(f"\nAnalyzing...")
    analyzer = SalesAnalyzer(df)
    report = analyzer.analyze()

    outputs = []

    if not args.no_html:
        builder = DashboardBuilder(output_dir=args.output)
        html_path = builder.build(report)
        outputs.append(("HTML Dashboard", html_path))

    if not args.no_pdf:
        reporter = ReportGenerator(output_dir=args.output)
        pdf_path = reporter.build(report)
        if pdf_path:
            outputs.append(("PDF Report", pdf_path))

    # Console summary
    print(f"\n{'='*60}")
    print(f"  ANALYSIS COMPLETE")
    print(f"{'='*60}")
    print(f"  Period          : {report.date_range[0]} to {report.date_range[1]}")
    print(f"  Total Revenue   : EUR {report.total_revenue:,.2f}")
    print(f"  Total Orders    : {report.total_orders:,}")
    print(f"  Total Customers : {report.total_customers:,}")
    print(f"  Avg Order Value : EUR {report.avg_order_value:,.2f}")
    print(f"  Growth (30d)    : {report.growth_rate:+.1f}% ({report.trend})")
    print(f"  Anomalies Found : {len(report.anomalies)}")

    if report.insights:
        print(f"\nKey Insights:")
        for ins in report.insights:
            print(f"  • {ins}")

    print(f"\nGenerated files:")
    for label, path in outputs:
        print(f"  {label:>18}: {path}")
    print(f"\nDone! Open the HTML file in your browser for interactive dashboard.\n")


if __name__ == "__main__":
    main()
