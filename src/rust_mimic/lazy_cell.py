lazy from collections.abc import Callable
lazy from dataclasses import dataclass, field

lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import MutFunctor

MISSING = sentinel("MISSING")


@dataclass(slots=True)
class NullableCell[T](MutFunctor[T], Composable):
    _value: T | MISSING = field(default=MISSING)

    def set(self, value: T):
        self._value = value

    def get(self) -> T:
        assert self._value is not MISSING
        return self._value

    def get_or_init(self, init_fn: Callable[[], T]) -> T:
        if self._value is MISSING:
            self._value = init_fn()
        return self._value

    def map[V](self, fn: Callable[[T], V]):
        return NullableCell(fn(self._value) if self._value is not MISSING else MISSING)

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self._value = fn(self._value) if self._value is not MISSING else MISSING
