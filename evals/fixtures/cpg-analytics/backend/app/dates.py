"""Retail calendar helpers. Weeks start on Sunday unless a retailer says otherwise."""
from datetime import date, timedelta

# Python weekday(): Monday is 0, Sunday is 6.
WEEK_START_DAY = {"default": 6, "valuco": 5}


def fiscal_week_start(day: date, retailer_id: str = "default") -> date:
    """First day of the retail week that contains `day`."""
    start_day = WEEK_START_DAY.get(retailer_id, WEEK_START_DAY["default"])
    return day - timedelta(days=(day.weekday() - start_day) % 7)


def fiscal_week_number(day: date, retailer_id: str = "default") -> int:
    """Week number within the year, counted from the week that contains January 1."""
    first_week = fiscal_week_start(date(day.year, 1, 1), retailer_id)
    return (fiscal_week_start(day, retailer_id) - first_week).days // 7 + 1
