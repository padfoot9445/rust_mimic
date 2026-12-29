import pytest

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_leaves_are_equal():
    assert LinkedListLeaf() == LinkedListLeaf()  # NOSONAR


@pytest.mark.parametrize("other", [(), (1,), (2, 1), (1, 2, 3)])
def test_different_contents_are_unequal(other: tuple[int, ...]):
    assert make(1, 2) != make(*other)
