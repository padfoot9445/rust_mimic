import pytest

from rust_mimic.linked_list._linked_list_node import LinkedListNode
from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_leaf_child_is_itself():
    leaf = LinkedListLeaf[object]()
    assert leaf.child is leaf


def test_node_child_is_the_tail():
    tail = make(2, 3)
    assert LinkedListNode(1, tail).child is tail


def test_setter_replaces_tail():
    linked = make(1, 2, 3)
    linked.child = make(9)

    assert list(linked) == [1, 9]


def test_leaf_child_is_read_only():
    with pytest.raises(AttributeError):
        LinkedListLeaf().child = make(1)  # pyright: ignore[reportAttributeAccessIssue]
