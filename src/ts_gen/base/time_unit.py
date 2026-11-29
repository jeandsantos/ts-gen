"""Fixed-duration time grids and the duration strings that describe them."""

from __future__ import annotations

from datetime import timedelta
from enum import StrEnum


class TimeUnit(StrEnum):
    """A fixed elapsed unit; a day is always 24 hours and a week 7 x 24 hours."""

    SECOND = "s"
    MINUTE = "m"
    HOUR = "h"
    DAY = "d"
    WEEK = "w"

    @property
    def length(self) -> timedelta:
        return _UNIT_LENGTHS[self]

    @classmethod
    def from_alias(cls, alias: str) -> TimeUnit | None:
        try:
            return cls(alias)
        except ValueError:
            return None


_UNIT_LENGTHS = {
    TimeUnit.SECOND: timedelta(seconds=1),
    TimeUnit.MINUTE: timedelta(minutes=1),
    TimeUnit.HOUR: timedelta(hours=1),
    TimeUnit.DAY: timedelta(hours=24),
    TimeUnit.WEEK: timedelta(days=7),
}


class UnitType(StrEnum):
    """Categories of time units."""

    STEP = "step"
    RATE = "rate"


STEP_UNITS = frozenset({TimeUnit.SECOND, TimeUnit.MINUTE, TimeUnit.HOUR})
"""Units accepted for sampling steps."""

RATE_UNITS = frozenset(TimeUnit)
"""Units accepted for elapsed trend rates."""
