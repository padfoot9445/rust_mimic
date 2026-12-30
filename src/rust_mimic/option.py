from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import (
    Any,
    Literal,
    Never,
    Self,
    TypeGuard,
    TypeIs,
    overload,
)

lazy from rust_mimic import NullableCell
lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import MutFunctor
lazy from rust_mimic.result import Err, Ok, Result


def is_some[T](x: Option[T]) -> TypeIs[Some[T]]:
    return x.is_some()


def is_null[T](x: Option[T]) -> TypeIs[Null]:
    return x.is_null()


def flatten[T](x: Option[Option[T]]) -> Option[T]:
    if is_some(x):
        return x.into_some()
    return x


@overload
def reduce[T](
    self: Option[T], other: Option[T], fn: Callable[[T, T], T]
) -> Some[T]: ...
@overload
def reduce(self: Null, other: Null, fn: Callable[[Any, Any], Any]) -> Null: ...


def reduce[T](self: Option[T], other: Option[T], fn: Callable[[T, T], T]) -> Option[T]:
    return self.reduce(other, fn)


@overload
def zip_with[T, U, R](
    self: Some[T], other: Some[U], fn: Callable[[T, U], R]
) -> Some[R]: ...
@overload
def zip_with[T, U, R](
    self: Option[T], other: Option[U], fn: Callable[[T, U], R]
) -> Option[R]: ...
def zip_with[T, U, R](
    self: Option[T], other: Option[U], fn: Callable[[T, U], R]
) -> Option[R]:
    return self.zip_with(other, fn)


def transpose[T, E](self: Option[Result[T, E]]) -> Result[Option[T], E]:
    match self:
        case Some(Ok(x)):
            return Ok(Some(x))
        case Some(Err() as err):
            return err
        case Null():
            return Ok(Null())
        case _:
            assert False, "unreachable"


def unzip[T, U](self: Option[tuple[T, U]]) -> tuple[Option[T], Option[U]]:
    match self:
        case Some((x, y)):
            return (Some(x), Some(y))
        case _:
            return (Null(), Null())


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

    @abstractmethod
    def and_then[V](self, fn: Callable[[T], Option[V]]) -> Option[V]: ...

    @abstractmethod
    def and_[U](self, optb: Option[U]) -> Option[U]: ...

    @overload
    def filter[U](self, predicate: Callable[[T], TypeGuard[U]]) -> Option[U]: ...
    @overload
    def filter(self, predicate: Callable[[T], bool]) -> Option[T]: ...
    @abstractmethod
    def filter(
        self,
        predicate: Callable[[T], bool],
    ) -> Option[Any]: ...

    @abstractmethod
    def inspect(self, fn: Callable[[T], None]) -> Option[T]: ...

    @abstractmethod
    def is_null_or(self, predicate: Callable[[T], bool]) -> bool: ...

    @abstractmethod
    def is_some_and(self, predicate: Callable[[T], bool]) -> bool: ...

    @abstractmethod
    def map_or[U](self, default: U, fn: Callable[[T], U]) -> U: ...

    def map_or_else[U](self, default: Callable[[], U], fn: Callable[[T], U]) -> U:
        return self.match(fn, default)

    @abstractmethod
    def ok(self) -> Result[T, Null]: ...

    @abstractmethod
    def ok_or[E](self, err: E) -> Result[T, E]: ...
    @abstractmethod
    def or_(self, opt_b: Option[T]) -> Option[T]: ...

    @abstractmethod
    def or_else(self, fn: Callable[[], Option[T]]) -> Option[T]: ...

    @abstractmethod
    def reduce(self, other: Option[T], fn: Callable[[T, T], T]) -> Option[T]: ...

    @abstractmethod
    def zip[U](self, other: Option[U]) -> Option[tuple[T, U]]: ...

    @abstractmethod
    def zip_with[U, R](
        self, other: Option[U], fn: Callable[[T, U], R]
    ) -> Option[R]: ...

    @abstractmethod
    def unwrap_or(self, default: T) -> T: ...

    @abstractmethod
    def xor(self, optb: Option[T]) -> Option[T]: ...

    @abstractmethod
    def optional(self) -> T | None: ...

    @abstractmethod
    def ok_or_else[E](self, err: Callable[[], E]) -> Result[T, E]: ...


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

    def or_else(self, fn: Callable[[], Option[T]]) -> Self:
        return self

    def into_some(self) -> T:
        return self.value

    @overload
    def and_[U](self: Some[T], optb: Some[U]) -> Some[U]: ...
    @overload
    def and_(self, optb: Null) -> Null: ...
    def and_[U](self, optb: Option[U]) -> Option[U]:
        return optb

    @overload
    def filter[U](self, predicate: Callable[[T], TypeGuard[U]]) -> Option[U]: ...

    @overload
    def filter(self, predicate: Callable[[T], bool]) -> Option[T]: ...

    def filter(self, predicate: Callable[[T], bool]) -> Option[Any]:
        if predicate(self.value):
            return self
        return Null()

    def inspect(self, fn: Callable[[T], None]) -> Self:
        fn(self.value)
        return self

    def is_null_or(self, predicate: Callable[[T], bool]) -> bool:
        return predicate(self.value)

    def is_some_and(self, predicate: Callable[[T], bool]) -> bool:
        return predicate(self.value)

    def map_or[U](self, default: U, fn: Callable[[T], U]) -> U:
        return fn(self.value)

    def ok(self) -> Ok[T]:
        return Ok(self.value)

    def ok_or(self, err: Any) -> Ok[T]:
        return Ok(self.value)

    def or_(self, opt_b: Option[T]) -> Self:
        return self

    def reduce(self, other: Option[T], fn: Callable[[T, T], T]) -> Some[T]:
        match other:
            case Some(x):
                return Some(fn(self.value, x))
            case Null():
                return self

    @overload
    def zip[U](self, other: Some[U]) -> Some[tuple[T, U]]: ...
    @overload
    def zip(self, other: Null) -> Null: ...
    def zip[U](self, other: Option[U]) -> Option[tuple[T, U]]:
        match other:
            case Some(x):
                return Some((self.value, x))
            case _:
                return Null()

    @overload
    def zip_with[U, R](
        self: Some[T], other: Some[U], fn: Callable[[T, U], R]
    ) -> Some[R]: ...
    @overload
    def zip_with[U, R](
        self, other: Option[U], fn: Callable[[T, U], R]
    ) -> Option[R]: ...
    def zip_with[U, R](self, other: Option[U], fn: Callable[[T, U], R]) -> Option[R]:
        match other:
            case Some(x):
                return Some(fn(self.value, x))
            case _:
                return Null()

    def unwrap_or(self, default: T) -> T:
        return self.value

    @overload
    def xor(self, optb: Null) -> Some[T]: ...
    @overload
    def xor(self, optb: Some[T]) -> Null: ...
    def xor(self, optb: Option[T]) -> Option[T]:
        if is_null(optb):
            return self
        return Null()

    def optional(self) -> T:
        return self.value

    def ok_or_else(self, err: Callable[[], Any]) -> Ok[T]:
        return Ok(self.value)


@dataclass
class Null(_Option[Any]):
    _singleton_instance = NullableCell[Self]()

    def __new__(cls: type[Self]) -> Self:
        return cls._singleton_instance.get_or_init(
            lambda: super(Null, cls).__new__(cls)
        )

    def map(self, fn: Callable[[Any], Any]) -> Self:
        return self

    def map_mut(self, fn: Callable[[Any], Any]) -> None:
        return None

    def is_some(self) -> Literal[False]:
        return False

    def is_null(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> Never:
        raise ValueError(f"Tried to unwrap Null. message: {message}")

    def unwrap_or_else[T](self, fn: Callable[[], T]) -> T:
        return fn()

    def match[TSome, TNull](
        self, some: Callable[[Any], TSome], null: Callable[[], TNull]
    ) -> TNull:
        return null()

    def and_then[Any](self, fn: Callable[[Any], Option[Any]]) -> Self:
        return self

    def or_else[T](self, fn: Callable[[], Option[T]]) -> Option[T]:
        return fn()

    def and_[U](self, optb: Option[U]) -> Self:
        return self

    @overload
    def filter[U](self, predicate: Callable[[Any], TypeGuard[U]]) -> Self: ...

    @overload
    def filter(self, predicate: Callable[[Any], bool]) -> Self: ...

    def filter(self, predicate: Callable[[Any], bool]) -> Self:
        _ = predicate
        return self

    def inspect(self, fn: Callable[[Any], None]) -> Self:
        return self

    def is_null_or(self, predicate: Callable[[Any], bool]) -> Literal[True]:
        return True

    def is_some_and(self, predicate: Callable[[Any], bool]) -> Literal[False]:
        return False

    def map_or[U](self, default: U, fn: Callable[[Any], U]) -> U:
        return default

    def ok(self) -> Err[Null]:
        return Err(self)

    def ok_or[E](self, err: E) -> Err[E]:
        return Err(err)

    @overload
    def or_[T](self, opt_b: Some[T]) -> Some[T]: ...
    @overload
    def or_(self: Null, opt_b: Null) -> Null: ...
    def or_[T](self, opt_b: Option[T]) -> Option[T]:
        return opt_b

    @overload
    def reduce[T](self: Null, other: Some[T], fn: Callable[[T, T], T]) -> Some[T]: ...
    @overload
    def reduce(self: Null, other: Null, fn: Callable[[Any, Any], Any]) -> Null: ...
    def reduce[T](self, other: Option[T], fn: Callable[[T, T], T]) -> Option[T]:
        _ = fn
        return other

    def zip[U](self, other: Option[U]) -> Self:
        return self

    def zip_with[U, R](self, other: Option[U], fn: Callable[[Any, U], R]) -> Self:
        return self

    def unwrap_or[T](self, default: T) -> T:
        return default

    @overload
    def xor(self: Null, optb: Null) -> Null: ...
    @overload
    def xor[T](self: Null, optb: Some[T]) -> Some[T]: ...
    def xor[T](self, optb: Option[T]) -> Option[T]:
        return optb

    def optional(self) -> None:
        return None

    def ok_or_else[E](self, err: Callable[[], E]) -> Err[E]:
        return Err(err())
