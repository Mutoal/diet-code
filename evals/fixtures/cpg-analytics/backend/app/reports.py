"""Summary reports built from weekly sales rows."""
from collections import defaultdict

from app.metrics import net_revenue, sell_through_rate
from app.pricing import round_invoice_amount


def build_weekly_report(rows: list[dict]) -> list[dict]:
    """One line per week: units sold and net revenue."""
    totals = defaultdict(lambda: {"units_sold": 0, "net_revenue": 0.0})
    for row in rows:
        bucket = totals[row["week_start"].isoformat()]
        bucket["units_sold"] += row["units_sold"]
        bucket["net_revenue"] += net_revenue(row["gross"], row["trade_spend"], row["returns"])
    return [{"week_start": week, "units_sold": bucket["units_sold"],
             "net_revenue": round_invoice_amount(bucket["net_revenue"])}
            for week, bucket in sorted(totals.items())]


def build_monthly_report(rows: list[dict]) -> list[dict]:
    """One line per month: units, net revenue and sell-through across the month."""
    totals = defaultdict(lambda: {"units_sold": 0, "units_shipped": 0, "net_revenue": 0.0})
    for row in rows:
        bucket = totals[row["week_start"].strftime("%Y-%m")]
        bucket["units_sold"] += row["units_sold"]
        bucket["units_shipped"] += row["units_shipped"]
        bucket["net_revenue"] += net_revenue(row["gross"], row["trade_spend"], row["returns"])
    return [{"month": month, "units_sold": bucket["units_sold"],
             "net_revenue": round_invoice_amount(bucket["net_revenue"]),
             "sell_through_rate": sell_through_rate(bucket["units_sold"], bucket["units_shipped"])}
            for month, bucket in sorted(totals.items())]
