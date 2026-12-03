from datetime import UTC, datetime

import pytest

from ts_gen.base.time_grid import TimeGrid
from ts_gen.errors import ValidationError


class TestTimeGrid:
    def test_build_includes_aligned_end_timestamp(self):
        grid = TimeGrid.build("2024-01-01T00:00:00", "2024-01-01T02:00:00", "1h")

        assert grid.timestamps.name == "ts"
        assert grid.timestamps.to_list() == [
            datetime(2024, 1, 1, 0),
            datetime(2024, 1, 1, 1),
            datetime(2024, 1, 1, 2),
        ]

    def test_build_accepts_both_timezone_aware_endpoints(self):
        grid = TimeGrid.build(
            datetime(2024, 1, 1, tzinfo=UTC),
            datetime(2024, 1, 1, 2, tzinfo=UTC),
            "1h",
        )

        assert len(grid.timestamps) == 3

    def test_build_rejects_mixed_timezone_awareness(self):
        with pytest.raises(ValidationError, match="both be timezone-aware or both timezone-naive"):
            TimeGrid.build("2024-01-01T00:00:00+00:00", "2024-01-01T02:00:00", "1h")

    def test_build_rejects_invalid_timestamp(self):
        with pytest.raises(ValidationError, match="Invalid timestamp"):
            TimeGrid.build("not-a-date", "2024-01-01T02:00:00", "1h")

    def test_build_rejects_non_timestamp_input(self):
        with pytest.raises(ValidationError, match="must be a string or datetime, got int"):
            TimeGrid.build(1, "2024-01-01T02:00:00", "1h")  # ty: ignore[invalid-argument-type]
