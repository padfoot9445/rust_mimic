from abc import abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from rust_mimic.cell import Composable
from rust_mimic.functor import Functor
from rust_mimic.option import Option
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

    @abstractmethod
    def find(self, predicate: Callable[[T], bool]) -> Option[LinkedListNode[T]]: ...
