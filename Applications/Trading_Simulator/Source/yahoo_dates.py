"""Date bounds and month grids shared by the calendar UI and tests."""
import calendar
import datetime as dt

MIN_DATE = dt.date(2010, 1, 1)


def parse_iso(value):
    try:
        parsed = dt.date.fromisoformat(value)
        return parsed if parsed.isoformat() == value else None
    except (TypeError, ValueError):
        return None


def picker_bounds(side, other, today=None):
    if side not in ("start", "end"):
        raise ValueError("Invalid date field")
    today = today or dt.datetime.now(dt.UTC).date()
    low, high = MIN_DATE, today - dt.timedelta(days=1)
    opposite = parse_iso(other)
    if opposite and low <= opposite <= high:
        if side == "start":
            high = opposite
        else:
            low = opposite
    return low, high


def clamp_date(value, low, high):
    date = parse_iso(value)
    return min(high, max(low, date or high))


def month_grid(year, month):
    return calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)


def shift_month(year, month, delta):
    y, m = divmod(year * 12 + month - 1 + delta, 12)
    return y, m + 1
