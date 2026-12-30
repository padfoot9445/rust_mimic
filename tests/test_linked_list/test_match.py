from unittest.mock import Mock

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_node_calls_only_node_branch_with_head():
    node, leaf = Mock(return_value="node"), Mock()
    assert make(1, 2).match(node, leaf) == "node"
    node.assert_called_once_with(1)
    leaf.assert_not_called()


def test_leaf_calls_only_leaf_branch():
    node, leaf = Mock(), Mock(return_value="leaf")
    assert LinkedListLeaf[object]().match(node, leaf) == "leaf"
    leaf.assert_called_once_with()
    node.assert_not_called()
