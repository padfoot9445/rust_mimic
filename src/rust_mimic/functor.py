from abc import abstractmethod
lazy from collections.abc import Callable
lazy from typing import Protocol


class Functor[T](Protocol):
    def map[V](self, fn: Callable[[T], V]) -> Functor[V]: ...


class MutFunctor[T](Functor[T]):
    @abstractmethod
    def map_mut(self, fn: Callable[[T], T]) -> None: ...
