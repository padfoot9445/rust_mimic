lazy from collections.abc import Callable
lazy from dataclasses import dataclass

lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import MutFunctor


@dataclass(slots=True)
class Cell[T](MutFunctor[T], Composable):
    _value: T

    def set(self, value: T):
        self._value = value

    def get(self):
        return self._value

    def map[V](self, fn: Callable[[T], V]):
        return Cell(fn(self._value))

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self._value = fn(self._value)
