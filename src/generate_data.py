"""
Sample Sales Data Generator
============================
Creates realistic sample sales data for testing/demoing the dashboard.
Includes seasonality, trends, anomalies, and customer segments.
"""

import csv
import os
import random
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


PRODUCTS = [
    ("Wireless Headphones Pro", "Electronics", 89.99),
    ("Smart Watch Series X", "Electronics", 249.99),
    ("Bluetooth Speaker", "Electronics", 59.99),
    ("USB-C Hub", "Electronics", 34.99),
    ("Laptop Stand", "Office", 49.99),
    ("Ergonomic Mouse", "Office", 29.99),
    ("Mechanical Keyboard", "Office", 119.99),
    ("Standing Desk Mat", "Office", 39.99),
    ("Organic Coffee Beans", "Food & Drink", 18.99),
    ("Premium Tea Set", "Food & Drink", 24.99),
    ("Cotton T-Shirt", "Apparel", 22.99),
    ("Wool Sweater", "Apparel", 79.99),
    ("Running Shoes", "Apparel", 109.99),
    ("Yoga Mat", "Fitness", 39.99),
    ("Resistance Bands", "Fitness", 19.99),
    ("Water Bottle (1L)", "Fitness", 14.99),
    ("Cookbook: Modern Italian", "Books", 27.99),
    ("Notebook Set (3-pack)", "Office", 15.99),
    ("Desk Lamp LED", "Office", 44.99),
    ("Phone Stand", "Electronics", 12.99),
]

REGIONS = ["Netherlands", "Germany", "France", "UK", "Belgium", "Spain"]

FIRST_NAMES = ["Emma", "Noah", "Liam", "Olivia", "Ava", "Lucas", "Mia", "Sophia",
               "Daan", "Sem", "Anna", "Julia", "Maximilian", "Marie", "Pierre",
               "Sofia", "Hugo", "Lena", "Felix", "Hannah"]
LAST_NAMES = ["van Dijk", "de Jong", "Bakker", "Smith", "Jones", "Müller",
              "Schmidt", "Martin", "Bernard", "García", "López", "Rossi"]


def generate_sample_data(output_path="sample_data/sales_data.csv",
                         days=180, orders_per_day_avg=15, num_customers=80):
    """
    Generate a realistic sample sales dataset.

    Includes:
    - Weekly seasonality (busier on weekends)
    - Monthly trend (gradual growth)
    - Random anomalies (high/low spike days)
    - Customer repeat purchases
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    # Generate customer pool
    customers = []
    for i in range(num_customers):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        customers.append({
            "id": f"CUST-{i+1:04d}",
            "name": name,
            "region": random.choice(REGIONS),
            "activity": random.choices(["high", "medium", "low"], weights=[15, 35, 50])[0],
        })

    start_date = datetime.now() - timedelta(days=days)
    end_date = datetime.now()

    rows = []
    order_id_counter = 1
    current = start_date
    day_idx = 0

    while current <= end_date:
        # Calculate orders for this day
        base = orders_per_day_avg

        # Weekly seasonality (weekends busier)
        if current.weekday() in (5, 6):
            base *= 1.4

        # Monthly trend (gradual growth)
        trend_factor = 1 + (day_idx / days) * 0.3
        base *= trend_factor

        # Random anomalies (5% chance of spike/drop)
        if random.random() < 0.03:
            base *= random.choice([0.2, 2.5])  # Big drop or big spike

        # Daily randomness
        n_orders = max(0, int(random.gauss(base, base * 0.25)))

        for _ in range(n_orders):
            customer = random.choices(
                customers,
                weights=[3 if c["activity"] == "high" else 1.5 if c["activity"] == "medium" else 1
                        for c in customers]
            )[0]

            # 1-3 line items per order
            n_items = random.choices([1, 2, 3, 4], weights=[55, 30, 12, 3])[0]
            products_in_order = random.sample(PRODUCTS, min(n_items, len(PRODUCTS)))

            order_id = f"ORD-{order_id_counter:06d}"
            order_id_counter += 1

            # Random time during the day
            order_time = current + timedelta(
                hours=random.randint(8, 22),
                minutes=random.randint(0, 59)
            )

            for product_name, category, base_price in products_in_order:
                qty = random.choices([1, 2, 3, 5], weights=[70, 20, 7, 3])[0]
                # Small price variation
                price = round(base_price * random.uniform(0.95, 1.05), 2)

                rows.append({
                    "order_date": order_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "order_id": order_id,
                    "customer_id": customer["id"],
                    "customer_name": customer["name"],
                    "product": product_name,
                    "category": category,
                    "region": customer["region"],
                    "quantity": qty,
                    "unit_price": price,
                    "revenue": round(qty * price, 2),
                })

        current += timedelta(days=1)
        day_idx += 1

    # Write CSV
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    total_rev = sum(r["revenue"] for r in rows)
    logger.info(f"Generated: {output_path}")
    logger.info(f"  Rows: {len(rows):,}")
    logger.info(f"  Orders: {order_id_counter-1:,}")
    logger.info(f"  Total revenue: EUR {total_rev:,.2f}")
    logger.info(f"  Date range: {start_date.date()} to {end_date.date()}")

    return output_path


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    generate_sample_data()
