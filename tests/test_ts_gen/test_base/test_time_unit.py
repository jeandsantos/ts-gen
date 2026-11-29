from ts_gen.base.time_unit import TimeUnit


class TestTimeUnit:
    def test_time_unit_aliases(self):
        assert TimeUnit.from_alias("s") == TimeUnit.SECOND
        assert TimeUnit.from_alias("m") == TimeUnit.MINUTE
        assert TimeUnit.from_alias("h") == TimeUnit.HOUR
        assert TimeUnit.from_alias("d") == TimeUnit.DAY
        assert TimeUnit.from_alias("w") == TimeUnit.WEEK
        assert TimeUnit.from_alias("unknown") is None
