from collections.abc import Iterable
from typing import Any

import pytest

from rust_mimic.linked_list import LinkedList
from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from rust_mimic.linked_list._linked_list_node import LinkedListNode
from tests.test_linked_list import make


def test_empty_gives_leaf():
    assert isinstance(make(), LinkedListLeaf)


def test_builds_nodes_ending_in_leaf():
    assert make(1, 2) == LinkedListNode(1, LinkedListNode(2, LinkedListLeaf()))


@pytest.mark.parametrize(
    "src, expected",
    [
        ([1, 2, 3], [1, 2, 3]),
        ("abc", ["a", "b", "c"]),
        (range(4), [0, 1, 2, 3]),
        ((x * 2 for x in range(3)), [0, 2, 4]),
        ([None, None], [None, None]),
    ],
    ids=["list", "str", "range", "generator", "nones"],
)
def test_preserves_order(src: Iterable[Any], expected: list[Any]):
    assert list(LinkedList.from_iterable(src)) == expected


def test_not_affected_by_later_source_mutation():
    src = [1, 2]
    linked = LinkedList.from_iterable(src)
    src.append(3)
    assert list(linked) == [1, 2]
