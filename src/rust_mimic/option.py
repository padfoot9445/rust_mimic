from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, Never, Self, TypeIs

from rust_mimic import NullableCell
from rust_mimic.composable import Composable
from rust_mimic.functor import MutFunctor


def is_some[T](x: Option[T]) -> TypeIs[Some[T]]:
    return x.is_some()


def is_null[T](x: Option[T]) -> TypeIs[Null]:
    return x.is_null()


type Option[T] = Some[T] | Null


@dataclass
class _Option[T](MutFunctor[T], Composable):
    @abstractmethod
    def map[V](self, fn: Callable[[T], V]) -> Option[V]: ...
    @abstractmethod
    def is_some(self) -> bool: ...
    @abstractmethod
    def is_null(self) -> bool: ...
    @abstractmethod
    def unwrap(self, message: str = "") -> T: ...
    def expect(self, message: str) -> T:
        return self.unwrap(message)

    @abstractmethod
    def unwrap_or_else(self, fn: Callable[[], T]) -> T: ...

    @abstractmethod
    def match[TSome, TNull](
        self, some: Callable[[T], TSome], null: Callable[[], TNull]
    ) -> TSome | TNull: ...

    def map_or_else[V](self, some: Callable[[T], V], null: Callable[[], V]) -> V:
        return self.match(some, null)

    @abstractmethod
    def and_then[V](self, fn: Callable[[T], Option[V]]) -> Option[V]: ...
    @abstractmethod
    def or_else(self, fn: Callable[[], Option[T]]) -> Option[T]: ...


@dataclass
class Some[T](_Option[T]):
    value: T

    def map[V](self, fn: Callable[[T], V]) -> Some[V]:
        return Some(fn(self.value))

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self.value = fn(self.value)

    def is_some(self) -> Literal[True]:
        return True

    def is_null(self) -> Literal[False]:
        return False

    def unwrap(self, message: str = "") -> T:
        return self.value

    def unwrap_or_else(self, fn: Callable[[], T]) -> T:
        return self.value

    def match[TSome, TNull](
        self, some: Callable[[T], TSome], null: Callable[[], TNull]
    ) -> TSome:
        return some(self.value)

    def and_then[V](self, fn: Callable[[T], Option[V]]) -> Option[V]:
        return fn(self.value)

    def or_else(self, fn: Callable[[], Option[T]]) -> Option[T]:
        return self


@dataclass
class Null(_Option[Any]):
    _singleton_instance = NullableCell[Self]()

    def __new__(cls: type[Self]) -> Self:
        return cls._singleton_instance.get_or_init(
            lambda: super(Null, cls).__new__(cls)
        )

    def _null(self) -> Null:  # pyright: ignore[reportInvalidTypeVarUse]
        return self

    def map[V](self, fn: Callable[[Any], V]) -> Null:
        return self._null()

    def map_mut(self, fn: Callable[[Any], Any]) -> None:
        return None

    def is_some(self) -> Literal[False]:
        return False

    def is_null(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> Never:
        raise ValueError(message)

    def unwrap_or_else[T](self, fn: Callable[[], T]) -> T:
        return fn()

    def match[TSome, TNull](
        self, some: Callable[[Any], TSome], null: Callable[[], TNull]
    ) -> TNull:
        return null()

    def and_then[V](self, fn: Callable[[Any], Option[V]]) -> Null:
        return self._null()

    def or_else[T](self, fn: Callable[[], Option[T]]) -> Option[T]:
        return fn()
