from collections.abc import Callable, Iterator
from dataclasses import dataclass

from rust_mimic.linked_list._linked_list import LinkedList


@dataclass
class LinkedListLeaf[T](LinkedList[T]):
    def map[V](self, fn: Callable[[T], V]) -> LinkedListLeaf[V]:
        return LinkedListLeaf[V]()

    def __iter__(self) -> Iterator[T]:
        yield from ()

    @property
    def child(self):
        return self

    def try_find(self, predicate: Callable[[T], bool]) -> None:
        return None
