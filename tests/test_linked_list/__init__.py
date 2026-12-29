from typing import overload

from rust_mimic.linked_list import LinkedList, LinkedListLeaf, LinkedListNode


@overload
def make[T]() -> LinkedListLeaf[T]: ...  # pyright: ignore[reportInvalidTypeVarUse]
@overload
def make[T](first: T, /, *items: T) -> LinkedListNode[T]: ...
def make[T](*items: T) -> LinkedList[T]:
    return LinkedList.from_iterable(items)
