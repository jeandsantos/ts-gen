from datetime import timedelta

import pytest

from ts_gen.base.duration import Duration
from ts_gen.base.time_unit import RATE_UNITS, STEP_UNITS, TimeUnit, UnitType
from ts_gen.errors import ValidationError


class TestDuration:
    def test_construction_valid(self):
        duration = Duration(value=15, unit=TimeUnit.MINUTE)
        assert duration.value == 15
        assert duration.unit == TimeUnit.MINUTE

    @pytest.mark.parametrize("value", [0, -1, 1.5, "15", True])
    def test_construction_invalid_value(self, value):
        with pytest.raises(ValidationError, match="positive integer"):
            Duration(value=value, unit=TimeUnit.MINUTE)

    def test_parse_valid(self):
        assert Duration.parse("15m", label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS) == Duration(
            value=15, unit=TimeUnit.MINUTE
        )

    def test_parse_whitespace_and_separator(self):
        assert Duration.parse(" 15 m ", label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS) == Duration(
            value=15, unit=TimeUnit.MINUTE
        )

    def test_parse_not_a_string(self):
        with pytest.raises(ValidationError, match="must be a string, got int"):
            Duration.parse(15, label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS)  # ty: ignore[invalid-argument-type]

    @pytest.mark.parametrize("text", ["", "m", "15", "m15", "1.5m", "-15m"])
    def test_parse_malformed(self, text):
        with pytest.raises(ValidationError, match="must be a positive integer followed by a unit"):
            Duration.parse(text, label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS)

    def test_parse_zero_value(self):
        with pytest.raises(ValidationError, match="must be greater than zero"):
            Duration.parse("0m", label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS)

    @pytest.mark.parametrize("text", ["15x", "15d"])
    def test_parse_disallowed_unit(self, text):
        with pytest.raises(ValidationError, match="invalid step unit, allowed units are: s, m, h"):
            Duration.parse(text, label="step", unit_type=UnitType.STEP, allowed=STEP_UNITS)

    def test_parse_allowed_units_sorted_by_magnitude(self):
        with pytest.raises(ValidationError, match="allowed units are: us, ms, s, m, h, d, w"):
            Duration.parse("15x", label="rate", unit_type=UnitType.RATE, allowed=RATE_UNITS)

    @pytest.mark.parametrize(
        ("unit", "expected"),
        [
            (TimeUnit.MICROSECOND, timedelta(microseconds=15)),
            (TimeUnit.MILLISECOND, timedelta(milliseconds=15)),
            (TimeUnit.SECOND, timedelta(seconds=15)),
            (TimeUnit.MINUTE, timedelta(minutes=15)),
            (TimeUnit.HOUR, timedelta(hours=15)),
            (TimeUnit.DAY, timedelta(days=15)),
            (TimeUnit.WEEK, timedelta(weeks=15)),
        ],
    )
    def test_to_timedelta_all_units(self, unit, expected):
        assert Duration(value=15, unit=unit).to_timedelta() == expected
