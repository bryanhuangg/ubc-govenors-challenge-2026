"""Generic name -> object registry.

This is the framework's extensibility mechanism: benchmarks, metrics, and test
methods are each kept in their own `Registry` instance (see benchmarks.py,
metrics.py, backtesting.py/monte_carlo.py). Adding a new one later means
writing a function/class and decorating it with `@SOME_REGISTRY.register("name")`
- nothing in runner.py has to change.
"""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class RegistryError(KeyError):
    """Raised on duplicate registration or lookup of an unknown name."""


class Registry(Generic[T]):
    """A named collection of interchangeable implementations of one role.

    Example
    -------
        METRIC_REGISTRY: Registry[MetricFn] = Registry("metric")

        @METRIC_REGISTRY.register("RMSE")
        def rmse(errors): ...

        METRIC_REGISTRY.get("RMSE")(errors)
    """

    def __init__(self, kind: str) -> None:
        self._kind = kind
        self._items: dict[str, T] = {}

    def register(self, name: str):
        if name in self._items:
            raise RegistryError(
                f"a {self._kind} named {name!r} is already registered"
            )

        def _decorator(obj: T) -> T:
            self._items[name] = obj
            return obj

        return _decorator

    def get(self, name: str) -> T:
        try:
            return self._items[name]
        except KeyError as exc:
            raise RegistryError(
                f"no {self._kind} named {name!r}; available: {sorted(self._items)}"
            ) from exc

    def names(self) -> list[str]:
        return sorted(self._items)

    def __contains__(self, name: str) -> bool:
        return name in self._items
