"""Built-in recipe operations."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
import polars as pl

from ts_gen.base.time_grid import TimeGrid


class Operation(ABC):
    """A step in a recipe that maps the current signal to a new signal."""

    @abstractmethod
    def apply(self, values: pl.Series, grid: TimeGrid, rng: np.random.Generator) -> pl.Series: ...
