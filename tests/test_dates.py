from datetime import datetime, timedelta

import pytest

from app.utils import dates


@pytest.mark.parametrize(
    "delta, expected",
    [
        (timedelta(seconds=2), "just now"),
        (timedelta(hours=-1), "an hour ago"),
        (timedelta(days=-3), "3 days ago"),
        (timedelta(days=15, hours=1), "in 2 weeks"),
    ],
)
def test_humanize(delta, expected):
    assert dates.humanize(dates.utcnow() + delta) == expected


def test_add_months_keeps_the_last_day():
    assert dates.add_months(datetime(2026, 1, 31), 1) == datetime(2026, 2, 28)
