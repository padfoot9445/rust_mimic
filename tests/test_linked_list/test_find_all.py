import sys
from unittest.mock import Mock

import pytest

from rust_mimic import LinkedList, LinkedListLeaf


def make[T](*items: T) -> LinkedList[T]:
    return LinkedList.from_iterable(items)


def is_even(x: int) -> bool:
    return x % 2 == 0


def test_leaf_returns_empty_list_without_calling_predicate() -> None:
    predicate = Mock()
    assert LinkedListLeaf[object]().find_all(predicate) == []
    predicate.assert_not_called()


@pytest.mark.parametrize(
    "items, expected",
    [
        ((1, 3, 5), []),
        ((2,), [2]),
        ((2, 1, 3), [2]),
        ((1, 3, 4), [4]),
        ((1, 2, 3, 4), [2, 4]),
        ((6, 4, 2), [6, 4, 2]),
        ((2, 2), [2, 2]),
    ],
    ids=["none", "single", "head", "tail", "several", "all", "duplicates"],
)
def test_finds_matches_in_list_order(
    items: tuple[int, ...], expected: list[int]
) -> None:
    assert [n.value for n in make(*items).find_all(is_even)] == expected


def test_returns_the_original_nodes() -> None:
    linked = make(2, 3, 4)
    first, second = linked.find_all(is_even)
    assert first is linked
    assert second is linked.child.child


def test_returned_node_keeps_its_tail() -> None:
    (match,) = make(1, 2, 3, 4).find_all(lambda x: x == 2)
    assert list(match) == [2, 3, 4]


@pytest.mark.parametrize("value", [0, None, False, ""])
def test_finds_falsy_values(value: object) -> None:
    linked = make(value)
    matches = linked.find_all(lambda x: x is value)
    assert len(matches) == 1
    assert matches[0] is linked


def test_does_not_modify_list() -> None:
    linked = make(1, 2, 3)
    linked.find_all(is_even)
    assert list(linked) == [1, 2, 3]


def test_returns_new_result_list_each_call() -> None:
    linked = make(2)
    first = linked.find_all(is_even)
    first.clear()
    assert len(linked.find_all(is_even)) == 1


def test_propagates_predicate_exception() -> None:
    with pytest.raises(ZeroDivisionError):
        make(1, 0).find_all(lambda x: 1 / x > 0)


@pytest.mark.xfail
def test_handles_list_longer_than_recursion_limit() -> None:
    size = sys.getrecursionlimit() * 2
    matches = make(*range(size)).find_all(is_even)
    assert len(matches) == size // 2
