lazy from collections.abc import Callable
lazy from dataclasses import dataclass, field

lazy from rust_mimic import Some
lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import MutFunctor
lazy from rust_mimic.option import Null, Option
lazy from rust_mimic.result import Ok, Result

MISSING = sentinel("MISSING")


@dataclass(slots=True)
class NullableCell[T](MutFunctor[T], Composable):
    _value: T | MISSING = field(default=MISSING)

    def set(self, value: T):
        self._value = value

    def get(self) -> T:
        assert self._value is not MISSING
        return self._value

    def try_get(self) -> Option[T]:
        if self._value is MISSING:
            return Null()
        return Some(self._value)

    def get_or_init(self, init_fn: Callable[[], T]) -> T:
        if self._value is MISSING:
            self._value = init_fn()
        return self._value

    def map[V](self, fn: Callable[[T], V]):
        return NullableCell(fn(self._value) if self._value is not MISSING else MISSING)

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self._value = fn(self._value) if self._value is not MISSING else MISSING

    def get_or_insert(self, value: T) -> T:
        if self._value is MISSING:
            self._value = value
        return self._value

    def get_or_insert_with(self, fn: Callable[[], T]) -> T:
        return self.get_or_init(fn)

    def get_or_try_insert_with[E](self, fn: Callable[[], Result[T, E]]) -> Result[T, E]:
        if self._value is not MISSING:
            return Ok(self._value)

        tmp = fn()
        match tmp:
            case Ok(x) as ok:
                self._value = x
                return ok
            case err:
                return err

    def insert(self, value: T) -> T:
        self.set(value)
        return value

    def replace(self, value: T) -> Option[T]:
        tmp = self.try_get()
        self._value = value
        return tmp

    def take(self) -> Option[T]:
        tmp = self.try_get()
        self._value = MISSING
        return tmp

    def take_if(self, predicate: Callable[[T], bool]) -> Option[T]:
        if self._value is not MISSING and predicate(self._value):
            self._value, tmp = MISSING, self._value
            return Some(tmp)
        return Null()
