from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import timedelta
from typing import ClassVar

from ts_gen.base.time_unit import RATE_UNITS, STEP_UNITS, TimeUnit, UnitType
from ts_gen.errors import ValidationError

_TIMEDELTA_KWARG_BY_UNIT = {
    TimeUnit.DAY: "days",
    TimeUnit.SECOND: "seconds",
    TimeUnit.MICROSECOND: "microseconds",
    TimeUnit.MILLISECOND: "milliseconds",
    TimeUnit.MINUTE: "minutes",
    TimeUnit.HOUR: "hours",
    TimeUnit.WEEK: "weeks",
}

assert set(_TIMEDELTA_KWARG_BY_UNIT) == set(TimeUnit), "_TIMEDELTA_KWARG_BY_UNIT must cover all TimeUnit values"


def _unit_magnitude(unit: TimeUnit) -> timedelta:
    return timedelta(**{_TIMEDELTA_KWARG_BY_UNIT[unit]: 1})


@dataclass(frozen=True)
class Duration:
    """A positive integer multiple of a fixed elapsed unit, written like ``"15min"``."""

    value: int
    unit: TimeUnit

    _DURATION_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(?P<value>[0-9]+)\s*(?P<unit>[a-zA-Z]+)\s*$")

    def __post_init__(self) -> None:
        if not isinstance(self.value, int) or isinstance(self.value, bool) or self.value <= 0:
            raise ValidationError("Duration value must be a positive integer")

    @classmethod
    def parse(cls, text: str, *, unit_type: UnitType, label: str = "step") -> Duration:

        if not isinstance(text, str):
            raise ValidationError(f"{label} must be a string, got {type(text).__name__}")

        match = cls._DURATION_PATTERN.match(text)
        if match is None:
            raise ValidationError(f"{label} {text!r} must be a positive integer followed by a unit, e.g. '15m'")

        value = int(match["value"])
        if value == 0:
            raise ValidationError(f"{label} {text!r} must be greater than zero")

        unit = TimeUnit.from_alias(match["unit"])
        allowed = cls._get_allowed_units(unit_type)
        if unit is None or unit not in allowed:
            supported_units = ", ".join(sorted(allowed, key=_unit_magnitude))
            raise ValidationError(
                f"{label} {text!r} has an invalid {unit_type.value} unit, allowed units are: {supported_units}"
            )

        return cls(value=value, unit=unit)

    def to_timedelta(self) -> timedelta:
        return timedelta(**{_TIMEDELTA_KWARG_BY_UNIT[self.unit]: self.value})

    @classmethod
    def _get_allowed_units(cls, unit_type: UnitType) -> frozenset[TimeUnit]:
        if unit_type == UnitType.STEP:
            return STEP_UNITS
        elif unit_type == UnitType.RATE:
            return RATE_UNITS
        else:
            raise ValidationError(f"Unsupported unit type: {unit_type}")
