"""Fixed-duration time grids and the duration strings that describe them."""

from __future__ import annotations

from enum import StrEnum


class TimeUnit(StrEnum):
    """A fixed elapsed unit; a day is always 24 hours and a week 7 x 24 hours."""

    SECOND = "s"
    MILLISECOND = "ms"
    MICROSECOND = "us"
    MINUTE = "m"
    HOUR = "h"
    DAY = "d"
    WEEK = "w"

    @classmethod
    def from_alias(cls, alias: str) -> TimeUnit | None:
        try:
            return cls(alias)
        except ValueError:
            return None


class UnitType(StrEnum):
    """Categories of time units."""

    STEP = "step"
    RATE = "rate"


STEP_UNITS = frozenset(
    {
        TimeUnit.MICROSECOND,
        TimeUnit.MILLISECOND,
        TimeUnit.SECOND,
        TimeUnit.MINUTE,
        TimeUnit.HOUR,
        TimeUnit.DAY,
    }
)
"""Units accepted for sampling steps."""

RATE_UNITS = frozenset(TimeUnit)
"""Units accepted for elapsed trend rates."""
