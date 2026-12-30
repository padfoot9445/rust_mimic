from typing import Literal

import pytest

from rust_mimic.linked_list._linked_list_leaf import LinkedListLeaf
from tests.test_linked_list import make


@pytest.mark.parametrize("value", [1, 0, None, False, ""])
def test_node_returns_head(value: Literal[1, 0, False, ""] | None):
    linked = make(value, "tail")
    assert linked.unwrap() is value
    assert linked.unwrap("unused") is value
    assert linked.expect("unused") is value


def test_leaf_unwrap_raises():
    with pytest.raises(ValueError):
        LinkedListLeaf().unwrap()


@pytest.mark.parametrize("method", ["unwrap", "expect"])
def test_leaf_error_includes_message(method: str):
    with pytest.raises(ValueError, match="needed a head"):
        getattr(LinkedListLeaf[object](), method)("needed a head")
