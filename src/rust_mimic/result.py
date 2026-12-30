from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, Literal, Never, Self, TypeIs, TypeVar

from rust_mimic.composable import Composable
from rust_mimic.functor import Functor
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

T_co = TypeVar("T_co", covariant=True)
E_co = TypeVar("E_co", covariant=True)


@dataclass(frozen=True)
class _Result(Functor[T_co], Composable, Generic[T_co, E_co]):  # noqa: UP046
    @abstractmethod
    def and_[V](self, other: Result[V, E_co]) -> Result[V, E_co]: ...
    @abstractmethod
    def err(self) -> Option[E_co]: ...
    @abstractmethod
    def inspect(self, fn: Callable[[T_co], None]) -> Result[T_co, E_co]: ...
    @abstractmethod
    def inspect_err(self, fn: Callable[[E_co], None]) -> Result[T_co, E_co]: ...
    @abstractmethod
    def map[V](self, fn: Callable[[T_co], V]) -> Result[V, E_co]: ...
    @abstractmethod
    def map_err[V](self, fn: Callable[[E_co], V]) -> Result[T_co, V]: ...
    @abstractmethod
    def is_ok(self) -> bool: ...
    @abstractmethod
    def is_ok_and(self, predicate: Callable[[T_co], bool]) -> bool: ...
    @abstractmethod
    def is_err(self) -> bool: ...
    @abstractmethod
    def is_err_and(self, predicate: Callable[[E_co], bool]) -> bool: ...
    @abstractmethod
    def or_[F](self, other: Result[T_co, F]) -> Result[T_co, F]: ...
    @abstractmethod
    def unwrap(self, message: str = "") -> T_co: ...
    @abstractmethod
    def unwrap_err(self, message: str = "") -> E_co: ...
    def expect(self, message: str) -> T_co:
        return self.unwrap(message)

    def expect_err(self, message: str) -> E_co:
        return self.unwrap_err(message)

    @abstractmethod
    def unwrap_or_else(self, fn: Callable[[E_co], T_co]) -> T_co: ...

    @abstractmethod
    def match[TOk, TErr](
        self, ok: Callable[[T_co], TOk], err: Callable[[E_co], TErr]
    ) -> TOk | TErr: ...

    def map_or_else[V](self, err: Callable[[E_co], V], ok: Callable[[T_co], V]) -> V:
        return self.match(ok, err)

    @abstractmethod
    def and_then[V](self, fn: Callable[[T_co], Result[V, E_co]]) -> Result[V, E_co]: ...
    @abstractmethod
    def or_else[F](self, fn: Callable[[E_co], Result[T_co, F]]) -> Result[T_co, F]: ...


@dataclass(frozen=True)
class Ok(_Result[T_co, Never]):
    value: T_co

    def map[V](self, fn: Callable[[T_co], V]) -> Ok[V]:
        return Ok(fn(self.value))

    def is_ok(self) -> Literal[True]:
        return True

    def is_err(self) -> Literal[False]:
        return False

    def unwrap(self, message: str = "") -> T_co:
        return self.value

    def unwrap_or_else[E](self, fn: Callable[[E], T_co]) -> T_co:
        return self.value

    def match[TOk, TErr, E](
        self, ok: Callable[[T_co], TOk], err: Callable[[E], TErr]
    ) -> TOk:
        return ok(self.value)

    def and_then[V, E](self, fn: Callable[[T_co], Result[V, E]]) -> Result[V, E]:
        return fn(self.value)

    def or_else(self, fn: Callable[[Never], Result[T_co, object]]) -> Self:
        return self

    def and_[V, E](self, other: Result[V, E]) -> Result[V, E]:
        return other

    def err(self) -> Null:
        return Null()

    def inspect(self, fn: Callable[[T_co], None]) -> Result[T_co, Never]:
        fn(self.value)
        return self

    def inspect_err[E](self, fn: Callable[[E], None]) -> Result[T_co, E]:
        return self

    def map_err[V, E](self, fn: Callable[[E], V]) -> Result[T_co, V]:
        return self

    def is_ok_and(self, predicate: Callable[[T_co], bool]) -> bool:
        return predicate(self.value)

    def is_err_and[E](self, predicate: Callable[[E], bool]) -> Literal[False]:
        return False

    def or_[F](self, other: Result[T_co, F]) -> Self:
        return self

    def unwrap_err(self, message: str = "") -> Never:
        raise ValueError(f"Attempted unwrap_err on {self}, message: {message}")

    def into_ok(self) -> T_co:
        return self.value


@dataclass(frozen=True)
class Err(_Result[Never, E_co]):
    value: E_co

    def map(self, fn: Callable[[Never], object]) -> Err[E_co]:
        return self

    def is_ok(self) -> Literal[False]:
        return False

    def is_err(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> Never:
        raise ValueError(f"attempted unwrap on {self}, message={message}")

    def unwrap_or_else[T](self, fn: Callable[[E_co], T]) -> T:
        return fn(self.value)

    def match[TOk, TErr, T](
        self, ok: Callable[[T], TOk], err: Callable[[E_co], TErr]
    ) -> TErr:
        return err(self.value)

    def and_then[T](self, fn: Callable[[T], Result[object, E_co]]) -> Self:
        return self

    def or_else[T, F](self, fn: Callable[[E_co], Result[T, F]]) -> Result[T, F]:
        return fn(self.value)

    def and_(self, other: Result[Any, E_co]) -> Self:
        return self

    def err(self) -> Some[E_co]:
        return Some(self.value)

    def inspect(self, fn: Callable[[Never], None]) -> Self:
        return self

    def inspect_err(self, fn: Callable[[E_co], None]) -> Self:
        fn(self.value)
        return self

    def map_err[V](self, fn: Callable[[E_co], V]) -> Err[V]:
        return Err(fn(self.value))

    def is_ok_and(self, predicate: Callable[[Never], bool]) -> Literal[False]:
        return False

    def is_err_and(self, predicate: Callable[[E_co], bool]) -> bool:
        return predicate(self.value)

    def or_[T, F](self, other: Result[T, F]) -> Result[T, F]:
        return other

    def unwrap_err(self, message: str = "") -> E_co:
        return self.value

    def into_err(self) -> E_co:
        return self.value
