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
