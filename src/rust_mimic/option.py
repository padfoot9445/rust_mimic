from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import (
    Any,
    Generic,
    Literal,
    Never,
    Self,
    TypeGuard,
    TypeIs,
    TypeVar,
    overload,
)

from rust_mimic.cells.once_cell import OnceCell
lazy from rust_mimic.composable import Composable
lazy from rust_mimic.functor import Functor
lazy from rust_mimic.result import Err, Ok, Result


def is_some[T](x: Option[T]) -> TypeIs[Some[T]]:
    return x.is_some()


def is_null[T](x: Option[T]) -> TypeIs[Null]:
    return x.is_null()


@overload
def flatten(x: Null) -> Null: ...
@overload
def flatten[T](x: Some[Some[T]]) -> Some[T]: ...
@overload
def flatten(x: Some[Null]) -> Null: ...
@overload
def flatten[T](x: Option[Option[T]]) -> Option[T]: ...
def flatten[T](x: Option[Option[T]]) -> Option[T]:
    if is_some(x):
        return x.into_some()
    return x


@overload
def reduce[T](self: Some[T], other: Option[T], fn: Callable[[T, T], T]) -> Some[T]: ...
@overload
def reduce[T](self: Option[T], other: Some[T], fn: Callable[[T, T], T]) -> Some[T]: ...
@overload
def reduce(self: Null, other: Null, fn: Callable[[Never, Never], object]) -> Null: ...
@overload
def reduce[T](
    self: Option[T], other: Option[T], fn: Callable[[T, T], T]
) -> Option[T]: ...


def reduce(
    self: Option[Any], other: Option[Any], fn: Callable[[Any, Any], Any]
) -> Option[Any]:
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


T_co = TypeVar("T_co", covariant=True)


@dataclass(frozen=True)
class _Option(Functor[T_co], Composable, Generic[T_co]):  # noqa: UP046
    @abstractmethod
    def map[V](self, fn: Callable[[T_co], V]) -> Option[V]: ...
    @abstractmethod
    def is_some(self) -> bool: ...
    @abstractmethod
    def is_null(self) -> bool: ...
    @abstractmethod
    def unwrap(self, message: str = "") -> T_co: ...
    def expect(self, message: str) -> T_co:
        return self.unwrap(message)

    @abstractmethod
    def unwrap_or_else(self, fn: Callable[[], T_co]) -> T_co: ...

    @abstractmethod
    def match[TSome, TNull](
        self, some: Callable[[T_co], TSome], null: Callable[[], TNull]
    ) -> TSome | TNull: ...

    @abstractmethod
    def and_then[V](self, fn: Callable[[T_co], Option[V]]) -> Option[V]: ...

    @abstractmethod
    def and_[U](self, optb: Option[U]) -> Option[U]: ...

    @overload
    def filter[U](self, predicate: Callable[[T_co], TypeGuard[U]]) -> Option[U]: ...
    @overload
    def filter(self, predicate: Callable[[T_co], bool]) -> Option[T_co]: ...
    @abstractmethod
    def filter(
        self,
        predicate: Callable[[T_co], bool],
    ) -> Option[Any]: ...

    @abstractmethod
    def inspect(self, fn: Callable[[T_co], None]) -> Option[T_co]: ...

    @abstractmethod
    def is_null_or(self, predicate: Callable[[T_co], bool]) -> bool: ...

    @abstractmethod
    def is_some_and(self, predicate: Callable[[T_co], bool]) -> bool: ...

    @abstractmethod
    def map_or[U](self, default: U, fn: Callable[[T_co], U]) -> U: ...

    def map_or_else[U](self, default: Callable[[], U], fn: Callable[[T_co], U]) -> U:
        return self.match(fn, default)

    @abstractmethod
    def ok(self) -> Result[T_co, Null]: ...

    @abstractmethod
    def ok_or[E](self, err: E) -> Result[T_co, E]: ...
    @abstractmethod
    def or_(self, opt_b: Option[T_co]) -> Option[T_co]: ...

    @abstractmethod
    def or_else(self, fn: Callable[[], Option[T_co]]) -> Option[T_co]: ...

    @abstractmethod
    def reduce(
        self, other: Option[T_co], fn: Callable[[T_co, T_co], T_co]
    ) -> Option[T_co]: ...

    @abstractmethod
    def zip[U](self, other: Option[U]) -> Option[tuple[T_co, U]]: ...

    @abstractmethod
    def zip_with[U, R](
        self, other: Option[U], fn: Callable[[T_co, U], R]
    ) -> Option[R]: ...

    @abstractmethod
    def unwrap_or(
        self,
        default: T_co,  # pyright: ignore[reportGeneralTypeIssues] # type: ignore
    ) -> T_co: ...

    @abstractmethod
    def xor(self, optb: Option[T_co]) -> Option[T_co]: ...

    @abstractmethod
    def optional(self) -> T_co | None: ...

    @abstractmethod
    def ok_or_else[E](self, err: Callable[[], E]) -> Result[T_co, E]: ...


@dataclass(frozen=True)
class Some(_Option[T_co], Generic[T_co]):  # noqa: UP046
    value: T_co

    def map[V](self, fn: Callable[[T_co], V]) -> Some[V]:
        return Some(fn(self.value))

    def is_some(self) -> Literal[True]:
        return True

    def is_null(self) -> Literal[False]:
        return False

    def unwrap(self, message: str = "") -> T_co:
        return self.value

    def unwrap_or_else(self, fn: Callable[[], T_co]) -> T_co:
        return self.value

    def match[TSome, TNull](
        self, some: Callable[[T_co], TSome], null: Callable[[], TNull]
    ) -> TSome:
        return some(self.value)

    def and_then[V](self, fn: Callable[[T_co], Option[V]]) -> Option[V]:
        return fn(self.value)

    def or_else(self, fn: Callable[[], Option[T_co]]) -> Self:
        return self

    def into_some(self) -> T_co:
        return self.value

    @overload
    def and_[U](self: Some[T_co], optb: Some[U]) -> Some[U]: ...
    @overload
    def and_(self, optb: Null) -> Null: ...
    def and_[U](self, optb: Option[U]) -> Option[U]:
        return optb

    @overload
    def filter[U](self, predicate: Callable[[T_co], TypeGuard[U]]) -> Option[U]: ...

    @overload
    def filter(self, predicate: Callable[[T_co], bool]) -> Option[T_co]: ...

    def filter(self, predicate: Callable[[T_co], bool]) -> Option[Any]:
        if predicate(self.value):
            return self
        return Null()

    def inspect(self, fn: Callable[[T_co], None]) -> Self:
        fn(self.value)
        return self

    def is_null_or(self, predicate: Callable[[T_co], bool]) -> bool:
        return predicate(self.value)

    def is_some_and(self, predicate: Callable[[T_co], bool]) -> bool:
        return predicate(self.value)

    def map_or[U](self, default: U, fn: Callable[[T_co], U]) -> U:
        return fn(self.value)

    def ok(self) -> Ok[T_co]:
        return Ok(self.value)

    def ok_or(self, err: Any) -> Ok[T_co]:
        return Ok(self.value)

    def or_(self, opt_b: Option[T_co]) -> Self:
        return self

    def reduce(
        self, other: Option[T_co], fn: Callable[[T_co, T_co], T_co]
    ) -> Some[T_co]:
        match other:
            case Some(x):
                return Some(fn(self.value, x))
            case Null():
                return self

    @overload
    def zip[U](self, other: Some[U]) -> Some[tuple[T_co, U]]: ...
    @overload
    def zip(self, other: Null) -> Null: ...
    def zip[U](self, other: Option[U]) -> Option[tuple[T_co, U]]:
        match other:
            case Some(x):
                return Some((self.value, x))
            case _:
                return Null()

    @overload
    def zip_with[U, R](
        self: Some[T_co], other: Some[U], fn: Callable[[T_co, U], R]
    ) -> Some[R]: ...
    @overload
    def zip_with[U, R](
        self, other: Option[U], fn: Callable[[T_co, U], R]
    ) -> Option[R]: ...
    def zip_with[U, R](self, other: Option[U], fn: Callable[[T_co, U], R]) -> Option[R]:
        match other:
            case Some(x):
                return Some(fn(self.value, x))
            case _:
                return Null()

    def unwrap_or(
        self,
        default: T_co,  # pyright: ignore[reportGeneralTypeIssues] # type: ignore
    ) -> T_co:
        return self.value

    @overload
    def xor(self, optb: Null) -> Some[T_co]: ...
    @overload
    def xor(self, optb: Some[T_co]) -> Null: ...
    def xor(self, optb: Option[T_co]) -> Option[T_co]:
        if is_null(optb):
            return self
        return Null()

    def optional(self) -> T_co:
        return self.value

    def ok_or_else(self, err: Callable[[], Any]) -> Ok[T_co]:
        return Ok(self.value)


@dataclass(frozen=True)
class Null(_Option[Never]):
    _singleton_instance = OnceCell[Self]()

    def __new__(cls: type[Self]) -> Self:
        return cls._singleton_instance.get_or_init(
            lambda: super(Null, cls).__new__(cls)
        )

    def map(self, fn: Callable[[Never], object]) -> Self:
        return self

    def is_some(self) -> Literal[False]:
        return False

    def is_null(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> Never:
        raise ValueError(f"Tried to unwrap Null. message: {message}")

    def unwrap_or_else[T](self, fn: Callable[[], T]) -> T:
        return fn()

    def match[TSome, TNull](
        self, some: Callable[[Never], TSome], null: Callable[[], TNull]
    ) -> TNull:
        return null()

    def and_then(self, fn: Callable[[Never], Option[Any]]) -> Self:
        return self

    def or_else[T](self, fn: Callable[[], Option[T]]) -> Option[T]:
        return fn()

    def and_[U](self, optb: Option[U]) -> Self:
        return self

    @overload
    def filter[U](self, predicate: Callable[[Never], TypeGuard[U]]) -> Self: ...

    @overload
    def filter(self, predicate: Callable[[Never], bool]) -> Self: ...

    def filter(self, predicate: Callable[[Never], bool]) -> Self:
        _ = predicate
        return self

    def inspect(self, fn: Callable[[Never], None]) -> Self:
        return self

    def is_null_or(self, predicate: Callable[[Never], bool]) -> Literal[True]:
        return True

    def is_some_and(self, predicate: Callable[[Never], bool]) -> Literal[False]:
        return False

    def map_or[U](self, default: U, fn: Callable[[Never], U]) -> U:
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
    def reduce(
        self: Null, other: Null, fn: Callable[[Never, Never], object]
    ) -> Null: ...
    def reduce(self, other: Option[Any], fn: Callable[[Any, Any], Any]) -> Option[Any]:
        _ = fn
        return other

    def zip[U](self, other: Option[U]) -> Self:
        return self

    def zip_with[U](self, other: Option[U], fn: Callable[[Never, U], object]) -> Self:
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
