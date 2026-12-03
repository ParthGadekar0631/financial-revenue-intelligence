"""Generate fictional retailer records. All monetary amounts are integer cents."""
import calendar
import random
from datetime import date, timedelta

START = date(2024, 1, 1)
END = date(2025, 12, 31)
SEASONS = (84, 83, 93, 95, 101, 98, 95, 99, 97, 103, 136, 148)
REGIONS = ("North", "South", "East", "West")
CHANNELS = ("Store", "Web", "Partner")
SCHEMA = {
    "dim_product": "product_id category standard_cost",
    "dim_region": "region_id name",
    "dim_channel": "channel_id name",
    "calendar": "date month_start quarter year",
    "budget_month": "month region_id channel_id budget_net_revenue budget_gross_profit",
    "invoice_line": "invoice_line_id invoice_date product_id region_id channel_id qty list_price discount_amount unit_cost",
    "refund_line": "refund_id invoice_line_id refund_date returned_qty refund_amount resalable_qty",
}


def dates():
    for offset in range((END - START).days + 1):
        yield START + timedelta(days=offset)


def generate(seed: int) -> dict[str, list[tuple]]:
    rng = random.Random(seed)
    rows = {name: [] for name in SCHEMA}
    products = [(p, ("Home", "Outdoor", "Office")[p % 3], 600 + p * 91) for p in range(1, 61)]
    rows["dim_product"] = products
    rows["dim_region"] = list(enumerate(REGIONS, 1))
    rows["dim_channel"] = list(enumerate(CHANNELS, 1))
    months = []
    for day in dates():
        rows["calendar"].append((day, day.replace(day=1), (day.month - 1) // 3 + 1, day.year))
        if day.day == 1:
            months.append(day)
            for region in range(1, 5):
                for channel, weight in enumerate((45, 35, 20), 1):
                    budget = 340 * SEASONS[day.month - 1] * weight * (100 + 4 * (day.year - 2024)) // 100
                    rows["budget_month"].append((day, region, channel, budget, budget * 32 // 100))

    for key, month in enumerate(rng.choices(months, weights=SEASONS * 2, k=20_000), 1):
        day = month.replace(day=rng.randint(1, calendar.monthrange(month.year, month.month)[1]))
        sku = rng.randint(1, 57) if day.year == 2024 else rng.randint(4, 60)
        region = rng.randint(1, 4)
        channel = rng.choices((1, 2, 3), weights=(45, 35, 20))[0]
        qty = rng.randint(1, 4)
        cost = products[sku - 1][2]
        price = cost * (166 + 4 * (day.year - 2024)) // 100
        cost += (cost // 12 if day.year == 2025 and sku % 3 == 0 else 0)
        promo = 12 if region == 4 and channel == 2 and day >= date(2025, 7, 1) else 0
        discount = (qty * price * (promo + rng.choice((0, 5, 10, 15))) + 50) // 100
        rows["invoice_line"].append((key, day, sku, region, channel, qty, price, discount, cost))
        if rng.random() < (0.13 if channel == 2 else 0.045):
            posted = day + timedelta(days=rng.randint(1, 45))
            if posted <= END:
                units = rng.randint(1, qty)
                amount = ((qty * price - discount) * units * 2 + qty) // (2 * qty)
                resalable = units - int(rng.random() < 0.27)
                rows["refund_line"].append((len(rows["refund_line"]) + 1, key, posted, units, amount, resalable))
    return rows
