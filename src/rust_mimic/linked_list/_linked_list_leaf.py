from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Literal, cast

from rust_mimic.linked_list._linked_list import LinkedList
from rust_mimic.linked_list._linked_list_node import LinkedListNode
from rust_mimic.option import Null


@dataclass
class LinkedListLeaf[T](LinkedList[T]):
    def _leaf[V](self) -> LinkedListLeaf[V]:  # pyright: ignore[reportInvalidTypeVarUse]
        return cast(LinkedListLeaf[V], self)

    def map[V](self, fn: Callable[[T], V]) -> LinkedListLeaf[V]:
        return self._leaf()

    def __iter__(self) -> Iterator[T]:
        yield from ()

    @property
    def child(self):
        return self

    def find(self, predicate: Callable[[T], bool]) -> Null[LinkedListNode[T]]:
        return Null()

    def _find_all(self, predicate: Callable[[T], bool]) -> list[LinkedListNode[T]]:
        return []

    def map_mut(self, fn: Callable[[T], T]) -> None:
        return None

    def is_node(self) -> Literal[False]:
        return False

    def is_leaf(self) -> Literal[True]:
        return True

    def unwrap(self, message: str = "") -> T:
        raise ValueError(message)

    def unwrap_or_else(self, fn: Callable[[], T]) -> T:
        return fn()

    def match[TSome, TNull](
        self, node: Callable[[T], TSome], leaf: Callable[[], TNull]
    ) -> TNull:
        return leaf()
