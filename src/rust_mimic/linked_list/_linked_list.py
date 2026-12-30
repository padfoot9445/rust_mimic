from abc import abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import TypeIs

from rust_mimic.cells.cell import Composable
from rust_mimic.functor import Functor
from rust_mimic.option import Option
lazy from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
lazy from rust_mimic.linked_list._linked_list_node import LinkedListNode


def is_node[T](x: LinkedList[T]) -> TypeIs[LinkedListNode[T]]:
    return x.is_node()


def is_leaf[T](x: LinkedList[T]) -> TypeIs[LinkedListLeaf[T]]:
    return x.is_leaf()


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
    def traverse(self) -> Iterable[LinkedListNode[T]]:
        cursor = self
        while is_node(cursor):
            yield cursor
            cursor = cursor.child

    def find_all(self, predicate: Callable[[T], bool]) -> list[LinkedListNode[T]]:
        return list(filter(lambda x: predicate(x.value), self.traverse()))

    @abstractmethod
    def _find_all(self, predicate: Callable[[T], bool]) -> list[LinkedListNode[T]]: ...
    @abstractmethod
    def is_node(self) -> bool: ...
    @abstractmethod
    def is_leaf(self) -> bool: ...
    @abstractmethod
    def unwrap(self, message: str = "") -> T: ...
    def expect(self, message: str) -> T:
        return self.unwrap(message)

    @abstractmethod
    def unwrap_or_else(self, fn: Callable[[], T]) -> T: ...

    @abstractmethod
    def match[TNode, TLeaf](
        self, node: Callable[[T], TNode], leaf: Callable[[], TLeaf]
    ) -> TNode | TLeaf: ...
