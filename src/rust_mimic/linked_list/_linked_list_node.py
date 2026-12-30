from collections.abc import Callable, Iterator
from dataclasses import dataclass

from rust_mimic.linked_list._linked_list import LinkedList
from rust_mimic.option import Option, Some


@dataclass
class LinkedListNode[T](LinkedList[T]):
    value: T
    _child: LinkedList[T]

    @property
    def child(self) -> LinkedList[T]:
        return self._child

    @child.setter
    def child(self, value: LinkedList[T]):
        self._child = value

    def map[V](self, fn: Callable[[T], V]) -> LinkedListNode[V]:
        return LinkedListNode(fn(self.value), self.child.map(fn))

    def __iter__(self) -> Iterator[T]:
        yield self.value
        yield from self.child

    def find(self, predicate: Callable[[T], bool]) -> Option[LinkedListNode[T]]:
        if predicate(self.value):
            return Some(self)
        else:
            return self.child.find(predicate)
