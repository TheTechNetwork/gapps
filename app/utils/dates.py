"""
Dates are stored in the database as UTC without a time zone. Everything here takes
a datetime, a date or an ISO 8601 string and works in that form.
"""

from calendar import monthrange
from datetime import date, datetime, timedelta, timezone


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def parse(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value.strip())
    elif isinstance(value, date) and not isinstance(value, datetime):
        value = datetime(value.year, value.month, value.day)
    if value.tzinfo:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def iso_day(value):
    return parse(value).strftime("%Y-%m-%d")


def us_day(value):
    return parse(value).strftime("%m/%d/%Y")


def add_months(value, months):
    """The same day in another month, or the last day of that month if it is shorter"""
    value = parse(value)
    years, month = divmod(value.month - 1 + months, 12)
    year, month = value.year + years, month + 1
    return value.replace(
        year=year, month=month, day=min(value.day, monthrange(year, month)[1])
    )


def days_until(value):
    return (parse(value).date() - utcnow().date()).days


def last_days(value, count):
    """The dates of the last `count` days, ending with the day of `value`"""
    last = parse(value).date()
    return [last - timedelta(days=n) for n in reversed(range(count))]


def _relative(text, delta):
    return f"in {text}" if delta >= 0 else f"{text} ago"


def humanize(value):
    """e.g. "just now", "2 hours ago" or "in 3 weeks" """
    value, now = parse(value), utcnow()
    delta = round((value - now).total_seconds())
    diff = abs(delta)
    if diff < 10:
        return "just now"

    months = abs((now.year - value.year) * 12 + now.month - value.month)
    for limit, text in (
        (45, f"{diff} seconds"),
        (90, "a minute"),
        (2700, f"{max(diff // 60, 2)} minutes"),
        (5400, "an hour"),
        (79200, f"{max(diff // 3600, 2)} hours"),
        (172800, "a day"),
        (554400, f"{max(diff // 86400, 2)} days"),
        (907200, "a week"),
        (2419200, f"{max(diff // 604800, 2)} weeks"),
        (3888000, "a month"),
        (29808000, f"{max(months, 2)} months"),
        (47260800, "a year"),
    ):
        if diff < limit:
            return _relative(text, delta)
    return _relative(f"{max(diff // 31536000, 2)} years", delta)


def humanize_days(value):
    """The distance in whole days, e.g. "in 30 days" """
    delta = round((parse(value) - utcnow()).total_seconds())
    days = abs(delta) // 86400
    return _relative("a day" if days == 1 else f"{days} days", delta)
