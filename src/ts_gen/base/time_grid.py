from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import polars as pl

from ts_gen.base.duration import Duration
from ts_gen.base.time_unit import UnitType
from ts_gen.errors import ValidationError


@dataclass
class TimeGrid:
    """An ordered series of timestamps."""

    timestamps: pl.Series

    @classmethod
    def build(cls, start: str | datetime, end: str | datetime, step: str) -> TimeGrid:
        """Build a grid including the start and any aligned end timestamp."""
        start_ts = cls._to_timestamp(start)
        end_ts = cls._to_timestamp(end)

        if (start_ts.utcoffset() is None) != (end_ts.utcoffset() is None):
            raise ValidationError("Start and end timestamps must both be timezone-aware or both timezone-naive.")

        from datetime import UTC

        start_order = start_ts.astimezone(UTC) if start_ts.utcoffset() is not None else start_ts
        end_order = end_ts.astimezone(UTC) if end_ts.utcoffset() is not None else end_ts
        if start_order >= end_order:
            raise ValidationError("Start time must be before end time.")

        step_delta = Duration.parse(step, unit_type=UnitType.STEP).to_timedelta()
        timestamps = cls._create_timestamps(start_ts, end_ts, step_delta)

        return cls(timestamps)

    @staticmethod
    def _create_timestamps(start_ts: datetime, end_ts: datetime, step: timedelta) -> pl.Series:
        return pl.datetime_range(start_ts, end_ts, interval=step, closed="both", eager=True).alias("ts")

    @staticmethod
    def _to_timestamp(value: str | datetime) -> datetime:
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as exc:
                raise ValidationError(f"Invalid timestamp {value!r}; expected an ISO 8601 datetime.") from exc
        if isinstance(value, datetime):
            return value
        raise ValidationError(f"Timestamp must be a string or datetime, got {type(value).__name__}")
