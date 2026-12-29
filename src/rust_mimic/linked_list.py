from abc import abstractmethod
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass

from .cell import Composable
from .functor import Functor


@dataclass
class LinkedList[T](Functor[T], Composable, Iterable[T]):
    @abstractmethod
    def map[V](self, fn: Callable[[T], V]) -> LinkedList[V]: ...
    @classmethod
    def from_iterable[V](cls, src: Iterable[V]) -> LinkedList[V]:
        out: LinkedList[V] = LinkedListLeaf[V]()
        for i in reversed(list(src)):
            out = LinkedListNode(i, out)
        return out

    @property
    @abstractmethod
    def child(self) -> LinkedList[T]: ...

    def find(self, predicate: Callable[[T], bool]) -> LinkedListNode[T]:
        x = self.try_find(predicate)
        if x is None:
            raise ValueError(
                f"Could not find anything matching predicate {predicate} in linked list {x}"
            )
        return x

    @abstractmethod
    def try_find(self, predicate: Callable[[T], bool]) -> LinkedListNode[T] | None: ...


@dataclass
class LinkedListLeaf[T](LinkedList[T]):
    def map[V](self, fn: Callable[[T], V]) -> LinkedListLeaf[V]:
        return LinkedListLeaf[V]()

    def __iter__(self) -> Iterator[T]:
        return
        yield  # required here to make python treat this as a generator still

    @property
    def child(self):
        return self

    def try_find(self, predicate: Callable[[T], bool]) -> None:
        return None


@dataclass
class LinkedListNode[T](LinkedList[T]):
    data: T
    _child: LinkedList[T]

    @property
    def child(self) -> LinkedList[T]:
        return self._child

    @child.setter
    def child(self, value: LinkedList[T]):
        self._child = value

    def map[V](self, fn: Callable[[T], V]) -> LinkedListNode[V]:
        return LinkedListNode(fn(self.data), self.child.map(fn))

    def __iter__(self) -> Iterator[T]:
        yield self.data
        yield from self.child

    def try_find(self, predicate: Callable[[T], bool]) -> LinkedListNode[T] | None:
        if predicate(self.data):
            return self
        else:
            return self.child.try_find(predicate)
