import polars as pl
import pytest

from ts_gen.base.recipe import Recipe, RecipeError
from ts_gen.operations.operation import Operation


class DummyOperation(Operation):
    def apply(self, values, grid, rng):
        return values


class RandomOperation(Operation):
    def apply(self, values, grid, rng):
        return pl.Series(rng.random(len(values)))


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

    def test_seeded_random_stream_is_reproducible_and_name_scoped(self, dummy_operation: Operation):
        operation = RandomOperation()
        recipe = Recipe().add(operation, "noise")
        recipe_with_unrelated_operation = Recipe().add(dummy_operation, "unrelated").add(operation, "noise")

        generated = recipe.generate("2024-01-01", "2024-01-01T02:00:00", "1h", seed=42)
        repeated = recipe.generate("2024-01-01", "2024-01-01T02:00:00", "1h", seed=42)
        with_unrelated_operation = recipe_with_unrelated_operation.generate(
            "2024-01-01", "2024-01-01T02:00:00", "1h", seed=42
        )
        renamed = Recipe().add(operation, "renamed").generate("2024-01-01", "2024-01-01T02:00:00", "1h", seed=42)

        assert generated.observed.equals(repeated.observed)
        assert generated.observed.equals(with_unrelated_operation.observed)
        assert not generated.observed.equals(renamed.observed)
