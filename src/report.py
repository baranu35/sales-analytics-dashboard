"""
PDF Report Generator
=====================
Creates a professional PDF report from analysis results.
Uses reportlab for layout and matplotlib for charts.
"""

import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ReportGenerator:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def build(self, report, filename=None) -> str:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
            )
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        except ImportError:
            logger.error("reportlab not installed. Run: pip install reportlab")
            return ""

        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.output_dir, f"report_{ts}.pdf")

        doc = SimpleDocTemplate(filename, pagesize=A4,
                              topMargin=20*mm, bottomMargin=20*mm,
                              leftMargin=18*mm, rightMargin=18*mm)
        styles = getSampleStyleSheet()
        elements = []

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle', parent=styles['Heading1'],
            fontSize=22, textColor=colors.HexColor("#2F5496"),
            spaceAfter=4, fontName="Helvetica-Bold",
        )
        subtitle_style = ParagraphStyle(
            'Subtitle', parent=styles['Normal'],
            fontSize=10, textColor=colors.HexColor("#718096"),
            spaceAfter=14,
        )
        h2_style = ParagraphStyle(
            'H2', parent=styles['Heading2'],
            fontSize=14, textColor=colors.HexColor("#2F5496"),
            spaceBefore=14, spaceAfter=8, fontName="Helvetica-Bold",
        )
        body_style = ParagraphStyle(
            'Body', parent=styles['Normal'],
            fontSize=10, leading=14,
        )

        # Header
        elements.append(Paragraph("Sales Analytics Report", title_style))
        elements.append(Paragraph(
            f"Period: {report.date_range[0]} to {report.date_range[1]}<br/>"
            f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}",
            subtitle_style
        ))

        # KPI summary table
        elements.append(Paragraph("Executive Summary", h2_style))

        growth_str = f"{report.growth_rate:+.1f}%" if report.growth_rate else "N/A"
        trend_str = report.trend or "Stable"

        kpi_data = [
            ["Metric", "Value"],
            ["Total Revenue", f"EUR {report.total_revenue:,.2f}"],
            ["Total Orders", f"{report.total_orders:,}"],
            ["Total Customers", f"{report.total_customers:,}"],
            ["Total Products", f"{report.total_products:,}"],
            ["Average Order Value", f"EUR {report.avg_order_value:,.2f}"],
            ["Growth Rate (30d)", growth_str],
            ["Trend", trend_str],
        ]
        kpi_table = Table(kpi_data, colWidths=[80*mm, 90*mm])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2F5496")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(kpi_table)

        # Insights
        if report.insights:
            elements.append(Paragraph("Key Insights", h2_style))
            for ins in report.insights:
                elements.append(Paragraph(f"• {ins}", body_style))
                elements.append(Spacer(1, 4))

        # Top Products
        elements.append(PageBreak())
        elements.append(Paragraph("Top 10 Products by Revenue", h2_style))
        prod_data = [["Product", "Units Sold", "Orders", "Revenue (EUR)"]]
        for p in report.revenue_by_product[:10]:
            prod_data.append([
                p['product'][:40],
                f"{int(p.get('units', 0)):,}",
                f"{int(p.get('orders', 0)):,}",
                f"{p['revenue']:,.2f}",
            ])
        prod_table = Table(prod_data, colWidths=[80*mm, 25*mm, 25*mm, 40*mm])
        prod_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2F5496")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(prod_table)

        # Top Customers
        elements.append(Spacer(1, 16))
        elements.append(Paragraph("Top 10 Customers by Revenue", h2_style))
        cust_data = [["Customer", "Orders", "Revenue (EUR)", "Last Order"]]
        for c in report.top_customers[:10]:
            cust_data.append([
                c.get('customer_name', 'Unknown')[:35],
                f"{c.get('orders', 0):,}",
                f"{c.get('revenue', 0):,.2f}",
                c.get('last_order', ''),
            ])
        cust_table = Table(cust_data, colWidths=[70*mm, 25*mm, 40*mm, 35*mm])
        cust_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2F5496")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(cust_table)

        # Customer Segments
        if report.customer_segments:
            elements.append(Spacer(1, 16))
            elements.append(Paragraph("Customer Segmentation (RFM Analysis)", h2_style))
            seg_data = [["Segment", "Customers", "Percentage"]]
            total = sum(report.customer_segments.values())
            for seg, count in sorted(report.customer_segments.items(), key=lambda x: -x[1]):
                pct = count / total * 100
                seg_data.append([seg, f"{count:,}", f"{pct:.1f}%"])
            seg_table = Table(seg_data, colWidths=[80*mm, 40*mm, 40*mm])
            seg_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2F5496")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            elements.append(seg_table)

        # Anomalies
        if report.anomalies:
            elements.append(PageBreak())
            elements.append(Paragraph("Revenue Anomalies", h2_style))
            elements.append(Paragraph(
                "Days with revenue more than 2 standard deviations from the average. "
                "These represent unusual spikes or drops worth investigating.",
                body_style
            ))
            elements.append(Spacer(1, 8))
            anom_data = [["Date", "Revenue (EUR)", "Type", "Deviation"]]
            for a in report.anomalies:
                anom_data.append([
                    a['date'], f"{a['revenue']:,.2f}", a['type'], f"{a['deviation']:+.2f} σ",
                ])
            anom_table = Table(anom_data, colWidths=[40*mm, 50*mm, 35*mm, 40*mm])
            anom_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2F5496")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            elements.append(anom_table)

        # Footer
        elements.append(Spacer(1, 24))
        footer_style = ParagraphStyle('Footer', parent=styles['Normal'],
                                       fontSize=8, textColor=colors.HexColor("#718096"),
                                       alignment=1)  # centered
        elements.append(Paragraph(
            "This report was generated automatically. For interactive exploration, see the HTML dashboard.",
            footer_style
        ))

        doc.build(elements)
        logger.info(f"PDF report: {filename}")
        return filename
