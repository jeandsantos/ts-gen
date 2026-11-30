from __future__ import annotations

from dataclasses import dataclass

from ts_gen.operations.operation import Operation


@dataclass(frozen=True)
class Recipe:
    """An immutable, ordered composition of named operations that starts from zero.

    Build recipes by chaining ``add``. Each call returns a new recipe. Generate with ``generate``, which never
    mutates the recipe, so one recipe can be reused across ranges, steps, and seeds.
    """

    operations: tuple[tuple[str, Operation], ...] = ()

    def add(self, operation: Operation, name: str) -> Recipe:
        """Return a new recipe with the given operation added."""
        return Recipe((*self.operations, (name, operation)))
