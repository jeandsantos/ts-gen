import pandas as pd
import pytest

from ts_gen.base.recipe import Recipe, RecipeError
from ts_gen.operations.operation import Operation


class DummyOperation(Operation):
    def apply(self, values, grid):
        return values


@pytest.fixture
def dummy_operation():
    return DummyOperation()


class TestRecipe:
    def test_add_operation(self, dummy_operation: Operation):

        recipe = Recipe()
        new_recipe = recipe.add(dummy_operation, "dummy")

        assert new_recipe.operations == (("dummy", dummy_operation),)
        assert recipe.operations == (), "Original recipe should remain unchanged after adding an operation"

    def test_add_operation_with_same_name(self, dummy_operation: Operation):

        recipe = Recipe()
        new_recipe = recipe.add(dummy_operation, "dummy")

        assert new_recipe.operations == (("dummy", dummy_operation),)
        assert recipe.operations == (), "Original recipe should remain unchanged after adding an operation"

        with pytest.raises(
            RecipeError,
            match=r"Operation with name 'dummy' already exists. Operation names must be unique.",
        ):
            new_recipe.add(dummy_operation, "dummy")

    def test_generate(self, dummy_operation: Operation):

        dates = ["2026-01-01", "2026-01-02"]

        recipe = Recipe().add(dummy_operation, "dummy")
        result = recipe.generate(*dates, "1d", seed=42)

        assert result.timestamp is not None
        assert len(result.timestamp) == 2
        pd.testing.assert_series_equal(
            result.timestamp.to_pandas(),
            pd.Series(pd.to_datetime([*dates])),
            check_names=False,
        )

        assert result.observed is not None
        assert len(result.observed) == 2
        pd.testing.assert_series_equal(
            result.observed.to_pandas(),
            pd.Series([0.0, 0.0]),
            check_names=False,
        )

        assert result.seed == 42
