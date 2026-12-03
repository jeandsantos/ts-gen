from __future__ import annotations

import datetime
from dataclasses import dataclass
from hashlib import blake2b

import numpy as np
import polars as pl

from ts_gen.base.result import GenerationResult
from ts_gen.base.time_grid import TimeGrid
from ts_gen.errors import ValidationError
from ts_gen.operations.operation import Operation


class RecipeError(Exception):
    """Custom exception for Recipe errors."""


@dataclass(frozen=True)
class Recipe:
    """An immutable, ordered composition of named operations that starts from zero.

    Build recipes by chaining ``add``. Each call returns a new recipe. Generate with ``generate``, which never
    mutates the recipe, so one recipe can be reused across ranges, steps, and seeds.
    """

    operations: tuple[tuple[str, Operation], ...] = ()

    def __post_init__(self):
        operations = tuple((name, operation) for name, operation in self.operations)
        names: set[str] = set()
        for name, operation in operations:
            if not isinstance(operation, Operation):
                raise RecipeError(
                    f"Invalid operation for name '{name}'. Must be an instance of Operation, got {operation!r}"
                )
            if not isinstance(name, str) or not name.strip():
                raise RecipeError(f"name must be a non-empty string. Got {name!r}")
            if name in names:
                raise RecipeError(f"Operation with name '{name}' already exists. Operation names must be unique.")

            names.add(name)

        object.__setattr__(self, "operations", operations)

    def add(self, operation: Operation, name: str) -> Recipe:
        """Return a new recipe with the given operation added."""
        return Recipe((*self.operations, (name, operation)))

    def generate(
        self,
        start: str | datetime.datetime,
        end: str | datetime.datetime,
        step: str,
        seed: int | None = None,
    ):
        """Generate the time series based on the recipe."""
        seed = _resolve_seed(seed)

        grid = TimeGrid.build(start, end, step)
        values = pl.Series(values=[0] * len(grid.timestamps), dtype=pl.Float64)

        for name, operation in self.operations:
            rng = _operation_rng(seed, name)
            values = operation.apply(values, grid, rng)

        return GenerationResult(observed=values, seed=seed)


def _resolve_seed(seed: int | None) -> int:
    if seed is None:
        entropy = np.random.SeedSequence().entropy
        assert isinstance(entropy, int)
        return entropy

    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValidationError(f"seed must be a non-negative integer or None, got {seed!r}")

    return seed


def _operation_rng(seed: int, name: str) -> np.random.Generator:
    digest = blake2b(name.encode("utf-8"), digest_size=16).digest()
    spawn_key = tuple(int.from_bytes(digest[i : i + 4], "little") for i in range(0, len(digest), 4))
    return np.random.default_rng(np.random.SeedSequence(seed, spawn_key=spawn_key))
