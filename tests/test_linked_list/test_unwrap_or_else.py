from unittest.mock import Mock

import pytest

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_node_returns_head_without_calling_fn():
    fn = Mock()
    assert make(1, 2).unwrap_or_else(fn) == 1
    fn.assert_not_called()


def test_leaf_returns_fallback():
    fallback = object()
    fn = Mock(return_value=fallback)
    assert LinkedListLeaf().unwrap_or_else(fn) is fallback
    fn.assert_called_once_with()


def test_leaf_propagates_fn_exception():
    with pytest.raises(ZeroDivisionError):
        LinkedListLeaf().unwrap_or_else(lambda: 1 / 0)
