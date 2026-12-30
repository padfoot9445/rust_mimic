from collections.abc import Callable, Iterator
from dataclasses import dataclass

from rust_mimic.linked_list._linked_list import LinkedList
from rust_mimic.linked_list._linked_list_node import LinkedListNode
from rust_mimic.option import Null


@dataclass
class LinkedListLeaf[T](LinkedList[T]):
    def map[V](self, fn: Callable[[T], V]) -> LinkedListLeaf[V]:
        return LinkedListLeaf[V]()

    def __iter__(self) -> Iterator[T]:
        yield from ()

    @property
    def child(self):
        return self

    def find(self, predicate: Callable[[T], bool]) -> Null[LinkedListNode[T]]:
        return Null()
