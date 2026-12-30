lazy from collections.abc import Callable
lazy from dataclasses import dataclass, field

lazy from rust_mimic import Some
lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import Functor
lazy from rust_mimic.option import Null, Option
lazy from rust_mimic.result import Ok, Result

MISSING = sentinel("MISSING")


@dataclass(slots=True)
class OnceCell[T](Functor[T], Composable):
    _value: T | MISSING = field(default=MISSING)

    def set(self, value: T):
        if self._value is not MISSING:
            raise ValueError(
                f"attempted to set to a OnceCell that had already been initialized: {self=}, {value=}"
            )
        self._value = value

    def get(self) -> Option[T]:
        if self._value is MISSING:
            return Null()
        return Some(self._value)

    def get_or_init(self, init_fn: Callable[[], T]) -> T:
        if self._value is MISSING:
            tmp = init_fn()
            assert (
                self._value is MISSING
            )  # guard against pathological init_fns which also call OnceCell.set or similar
            self._value = tmp
        return self._value

    def map[V](self, fn: Callable[[T], V]):
        return OnceCell(fn(self._value) if self._value is not MISSING else MISSING)

    def get_or_insert(self, value: T) -> T:
        if self._value is MISSING:
            self._value = value
        return self._value

    def get_or_try_init[E](self, fn: Callable[[], Result[T, E]]) -> Result[T, E]:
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

    def take(self) -> Option[T]:
        tmp = self.get()
        self._value = MISSING
        return tmp

    def take_if(self, predicate: Callable[[T], bool]) -> Option[T]:
        if self._value is not MISSING and predicate(self._value):
            tmp = self._value
            self._value = MISSING
            return Some(tmp)
        return Null()
