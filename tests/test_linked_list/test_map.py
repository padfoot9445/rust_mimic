from unittest.mock import Mock, call

import pytest

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


def test_leaf_never_calls_fn():
    fn = Mock()
    assert isinstance(LinkedListLeaf[object]().map(fn), LinkedListLeaf)
    fn.assert_not_called()


def test_applies_fn_once_per_item_in_order():
    fn = Mock(side_effect=str)
    assert list(make(1, 2, 3).map(fn)) == ["1", "2", "3"]
    assert fn.call_args_list == [call(1), call(2), call(3)]


def test_returns_new_list_and_keeps_original():
    original = make(1, 2)
    mapped = original.map(lambda x: x)
    assert mapped == original
    assert mapped is not original
    assert mapped.child is not original.child
    assert list(original) == [1, 2]


def test_identity_law():
    linked = make(1, 2, 3)
    assert linked.map(lambda x: x) == linked


def test_composition_law():
    def f(x: float):
        return x + 1

    def g(x: float):
        return x * 10

    linked = make(1, 2, 3)
    assert linked.map(f).map(g) == linked.map(lambda x: g(f(x)))


def test_propagates_exceptions():
    with pytest.raises(ZeroDivisionError):
        make(1, 0).map(lambda x: 1 / x)
