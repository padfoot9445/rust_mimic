from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Literal

from rust_mimic.linked_list._linked_list import LinkedList, is_node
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
        out = LinkedList.from_iterable(map(fn, self))
        assert isinstance(out, LinkedListNode)
        return out

    def __iter__(self) -> Iterator[T]:
        cursor: LinkedList[T] = self
        while is_node(cursor):
            yield cursor.value
            cursor = cursor.child

    def find(self, predicate: Callable[[T], bool]) -> Option[LinkedListNode[T]]:
        if predicate(self.value):
            return Some(self)
        else:
            return self.child.find(predicate)

    def _find_all(self, predicate: Callable[[T], bool]) -> list[LinkedListNode[T]]:
        child_all = self.child._find_all(predicate)
        if predicate(self.value):
            child_all.append(self)
        return child_all

    def map_mut(self, fn: Callable[[T], T]) -> None:
        self.value = fn(self.value)

    def is_node(self) -> Literal[True]:
        return True

    def is_leaf(self) -> Literal[False]:
        return False

    def unwrap(self, message: str = "") -> T:
        return self.value

    def unwrap_or_else(self, fn: Callable[[], T]) -> T:
        return self.value

    def match[TNode, TLeaf](
        self, node: Callable[[T], TNode], leaf: Callable[[], TLeaf]
    ) -> TNode:
        return node(self.value)
