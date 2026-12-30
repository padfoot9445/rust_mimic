from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, Never, Self, TypeIs

from rust_mimic.composable import Composable
from rust_mimic.functor import MutFunctor
from rust_mimic.option import Null, Option, Some


def is_ok[T, E](x: Result[T, E]) -> TypeIs[Ok[T]]:
    return x.is_ok()


def is_err[T, E](x: Result[T, E]) -> TypeIs[Err[E]]:
    return x.is_err()


def flatten[TInner, E](res: Result[Result[TInner, E], E]) -> Result[TInner, E]:
    if is_err(res):
        return res
    return res.into_ok()


type Result[T, E] = Ok[T] | Err[E]


@dataclass
class _Result[T, E](MutFunctor[T], Composable):
    @abstractmethod
    def map_mut_err(self, fn: Callable[[E], E]) -> None: ...
    @abstractmethod
    def and_[V](self, other: Result[V, E]) -> Result[V, E]: ...
    @abstractmethod
    def err(self) -> Option[E]: ...
    @abstractmethod
    def inspect(self, fn: Callable[[T], None]) -> Result[T, E]: ...
    @abstractmethod
    def inspect_err(self, fn: Callable[[E], None]) -> Result[T, E]: ...
    @abstractmethod
    def map[V](self, fn: Callable[[T], V]) -> Result[V, E]: ...
    @abstractmethod
    def map_err[V](self, fn: Callable[[E], V]) -> Result[T, V]: ...
    @abstractmethod
    def is_ok(self) -> bool: ...
    @abstractmethod
    def is_ok_and(self, predicate: Callable[[T], bool]) -> bool: ...
    @abstractmethod
    def is_err(self) -> bool: ...
    @abstractmethod
    def is_err_and(self, predicate: Callable[[E], bool]) -> bool: ...
    @abstractmethod
    def or_[F](self, other: Result[T, F]) -> Result[T, F]: ...
    @abstractmethod
    def unwrap(self, message: str = "") -> T: ...
    @abstractmethod
    def unwrap_err(self, message: str = "") -> E: ...
    def expect(self, message: str) -> T:
        return self.unwrap(message)

    def expect_err(self, message: str) -> E:
        return self.unwrap_err(message)

    @abstractmethod
    def unwrap_or_else(self, fn: Callable[[E], T]) -> T: ...

    @abstractmethod
    def match[TOk, TErr](
        self, ok: Callable[[T], TOk], err: Callable[[E], TErr]
    ) -> TOk | TErr: ...

    def map_or_else[V](self, err: Callable[[E], V], ok: Callable[[T], V]) -> V:
        return self.match(ok, err)

    @abstractmethod
    def and_then[V](self, fn: Callable[[T], Result[V, E]]) -> Result[V, E]: ...
    @abstractmethod
    def or_else[F](self, fn: Callable[[E], Result[T, F]]) -> Result[T, F]: ...


@dataclass
class Ok[T](_Result[T, Any]):
    value: T

    def map[V](self, fn: Callable[[T], V]) -> Ok[V]:
        return Ok(fn(self.value))

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self.value = fn(self.value)

    def is_ok(self) -> Literal[True]:
        return True

    def is_err(self) -> Literal[False]:
        return False

    def unwrap(self, message: str = "") -> T:
        return self.value

    def unwrap_or_else[E](self, fn: Callable[[E], T]) -> T:
        return self.value

    def match[TOk, TErr, E](
        self, ok: Callable[[T], TOk], err: Callable[[E], TErr]
    ) -> TOk:
        return ok(self.value)

    def and_then[V, E](self, fn: Callable[[T], Result[V, E]]) -> Result[V, E]:
        return fn(self.value)

    def or_else(self, fn: Callable[[Any], Result[T, Any]]) -> Self:
        return self

    def and_[V, E](self, other: Result[V, E]) -> Result[V, E]:
        return other

    def err(self) -> Null:
        return Null()

    def inspect[E](self, fn: Callable[[T], None]) -> Result[T, E]:
        fn(self.value)
        return self

    def inspect_err[E](self, fn: Callable[[E], None]) -> Result[T, E]:
        return self

    def map_err[V, E](self, fn: Callable[[E], V]) -> Result[T, V]:
        return self

    def is_ok_and(self, predicate: Callable[[T], bool]) -> bool:
        return predicate(self.value)

    def is_err_and[E](self, predicate: Callable[[E], bool]) -> Literal[False]:
        return False

    def or_[F](self, other: Result[T, F]) -> Self:
        return self

    def unwrap_err(self, message: str = "") -> Never:
        raise ValueError(f"Attempted unwrap_err on {self}, message: {message}")

    def map_mut_err(self, fn: Callable[[Any], Any]) -> None:
        return None

    def into_ok(self) -> T:
        return self.value


@dataclass
class Err[E](_Result[Any, E]):
    value: E

    def map[V](self, fn: Callable[[Any], V]) -> Err[E]:
        return self

    def map_mut(self, fn: Callable[[Any], Any]) -> None:
        return None

    def is_ok(self) -> Literal[False]:
        return False

    def is_err(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> Never:
        raise ValueError(f"attempted unwrap on {self}, message={message}")

    def unwrap_or_else[T](self, fn: Callable[[E], T]) -> T:
        return fn(self.value)

    def match[TOk, TErr, T](
        self, ok: Callable[[T], TOk], err: Callable[[E], TErr]
    ) -> TErr:
        return err(self.value)

    def and_then[T](self, fn: Callable[[T], Result[Any, E]]) -> Self:
        return self

    def or_else[T, F](self, fn: Callable[[E], Result[T, F]]) -> Result[T, F]:
        return fn(self.value)

    def map_mut_err(self, fn: Callable[[E], E]) -> None:
        self.value = fn(self.value)

    def and_(self, other: Result[Any, E]) -> Self:
        return self

    def err(self) -> Some[E]:
        return Some(self.value)

    def inspect(self, fn: Callable[[Any], None]) -> Self:
        return self

    def inspect_err(self, fn: Callable[[E], None]) -> Self:
        fn(self.value)
        return self

    def map_err[V](self, fn: Callable[[E], V]) -> Err[V]:
        return Err(fn(self.value))

    def is_ok_and(self, predicate: Callable[[Any], bool]) -> Literal[False]:
        return False

    def is_err_and(self, predicate: Callable[[E], bool]) -> bool:
        return predicate(self.value)

    def or_[T, F](self, other: Result[T, F]) -> Result[T, F]:
        return other

    def unwrap_err(self, message: str = "") -> E:
        return self.value

    def into_err(self) -> E:
        return self.value
