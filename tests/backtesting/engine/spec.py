"""The model-spec contract every candidate VAR/BVAR/SVAR/VARX model must satisfy.

Deliberately a validated dataclass rather than an abstract base class to
subclass: metadata (variables, lags, restrictions, ...) is checked strictly at
construction time, but the actual estimation logic is injected as a plain
callable (`fit`) so a teammate's existing statsmodels/hand-rolled code can be
wrapped without forcing a particular class hierarchy on them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Mapping, Protocol

import numpy as np
import pandas as pd


class ModelType(str, Enum):
    VAR = "VAR"
    BVAR = "BVAR"
    SVAR = "SVAR"
    SBVAR = "SBVAR"  # Bayesian estimation + structural identification: takes both `prior` and `ordering`
    VARX = "VARX"


class ModelSpecError(ValueError):
    """Raised when a ModelSpec's fields are internally inconsistent."""


class FittedModel(Protocol):
    """What `ModelSpec.fit(train_df)` must return.

    Structural typing on purpose: a statsmodels results wrapper, a custom
    class, anything qualifies as long as it exposes `.forecast(horizon)`.
    """

    def forecast(self, horizon: int) -> np.ndarray:
        """Return the h=1..horizon forecast path for the target variable."""
        ...


@dataclass(frozen=True)
class ModelSpec:
    """A single candidate model handed to the framework.

    Parameters
    ----------
    model_id:
        Unique identifier for this spec, e.g. "var_cpi_gdp_l4".
    model_type:
        One of ModelType.{VAR, BVAR, SVAR, SBVAR, VARX}. SBVAR accepts both
        the BVAR field (`prior`) and the SVAR fields (`ordering`,
        `sign_restrictions`).
    variables:
        Ordered endogenous variable names. `variables[0]` is always the
        target series (Total CPI in this framework).
    lags:
        Lag order. Must be a positive integer.
    fit:
        `Callable[[pd.DataFrame], FittedModel]` - given a training-window
        DataFrame (columns = variables (+ exogenous), quarterly DatetimeIndex),
        returns a fitted object exposing `.forecast(horizon)`.
    exogenous:
        Exogenous regressor names. Required (non-empty) iff model_type is
        VARX; must be empty otherwise.
    ordering:
        SVAR/SBVAR-only: the Cholesky/recursive identification ordering. Must be a
        permutation of `variables` when provided.
    sign_restrictions:
        SVAR/SBVAR-only: mapping of variable name -> (lower, upper) sign-restricted
        response bounds. Only meaningful (and only allowed) for SVAR specs.
    prior:
        BVAR/SBVAR-only: hyperparameters for the prior (e.g. Minnesota prior
        shrinkage/decay). Only allowed for BVAR specs.
    notes:
        Free-text description; not used by the framework itself.
    """

    model_id: str
    model_type: ModelType
    variables: tuple[str, ...]
    lags: int
    fit: Callable[[pd.DataFrame], FittedModel]
    exogenous: tuple[str, ...] = ()
    ordering: tuple[str, ...] | None = None
    sign_restrictions: Mapping[str, tuple[float, float]] | None = None
    prior: Mapping[str, object] | None = None
    notes: str = field(default="")

    def __post_init__(self) -> None:
        if not self.model_id or not self.model_id.strip():
            raise ModelSpecError("model_id must be a non-empty string")

        if not isinstance(self.model_type, ModelType):
            raise ModelSpecError(
                f"model_type must be a ModelType, got {self.model_type!r}"
            )

        if not self.variables:
            raise ModelSpecError("variables must be non-empty")

        if len(set(self.variables)) != len(self.variables):
            raise ModelSpecError(f"variables contains duplicates: {self.variables}")

        if self.lags <= 0:
            raise ModelSpecError(f"lags must be a positive integer, got {self.lags}")

        if not callable(self.fit):
            raise ModelSpecError("fit must be callable")

        is_varx = self.model_type is ModelType.VARX
        if is_varx and not self.exogenous:
            raise ModelSpecError("VARX specs must declare at least one exogenous variable")
        if not is_varx and self.exogenous:
            raise ModelSpecError(
                f"exogenous is only valid for VARX specs, got model_type={self.model_type}"
            )
        if set(self.exogenous) & set(self.variables):
            raise ModelSpecError("exogenous and variables must not overlap")

        is_svar = self.model_type in (ModelType.SVAR, ModelType.SBVAR)
        if self.ordering is not None:
            if not is_svar:
                raise ModelSpecError("ordering is only valid for SVAR/SBVAR specs")
            if sorted(self.ordering) != sorted(self.variables):
                raise ModelSpecError(
                    "ordering must be a permutation of variables; "
                    f"got ordering={self.ordering}, variables={self.variables}"
                )
        if self.sign_restrictions is not None and not is_svar:
            raise ModelSpecError("sign_restrictions is only valid for SVAR/SBVAR specs")
        if self.sign_restrictions is not None:
            unknown = set(self.sign_restrictions) - set(self.variables)
            if unknown:
                raise ModelSpecError(
                    f"sign_restrictions references unknown variables: {unknown}"
                )

        is_bvar = self.model_type in (ModelType.BVAR, ModelType.SBVAR)
        if self.prior is not None and not is_bvar:
            raise ModelSpecError("prior is only valid for BVAR/SBVAR specs")

    @property
    def target(self) -> str:
        """The forecast target - always the first declared endogenous variable."""
        return self.variables[0]

    @property
    def all_series(self) -> tuple[str, ...]:
        """Every series this spec needs pulled from the data panel."""
        return tuple(self.variables) + tuple(self.exogenous)
