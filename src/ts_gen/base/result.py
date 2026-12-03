from dataclasses import dataclass

import polars as pl


@dataclass(frozen=True)
class GenerationResult:
    """The outcome of generating a recipe.

    ``observed`` is the synthetic series indexed by timestamp.
    ``seed`` is the effective seed, which reproduces the run when passed back to ``Recipe.generate``.
    """

    timestamp: pl.Series
    observed: pl.Series
    seed: int
