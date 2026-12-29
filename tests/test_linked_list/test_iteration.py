import pytest

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_leaf_yields_nothing():
    with pytest.raises(StopIteration):
        next(iter(LinkedListLeaf[object]()))


def test_can_iterate_repeatedly():
    linked = make(1, 2, 3)
    assert list(linked) == list(linked) == [1, 2, 3]


def test_iterators_are_independent():
    linked = make(1, 2)
    first, second = iter(linked), iter(linked)
    assert next(first) == 1
    assert next(first) == 2
    assert next(second) == 1
