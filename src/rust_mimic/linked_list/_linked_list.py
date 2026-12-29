from abc import abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from rust_mimic.cell import Composable
from rust_mimic.functor import Functor
lazy from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
lazy from rust_mimic.linked_list._linked_list_node import LinkedListNode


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
