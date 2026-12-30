import pytest

from tests.test_linked_list import make


@pytest.mark.parametrize("items, is_node", [((), False), ((1,), True), ((1, 2), True)])
def test_predicates(items: tuple[int, ...], is_node: bool):
    linked = make(*items)
    assert linked.is_node() is is_node
    assert linked.is_leaf() is not is_node


def test_tail_of_last_node_is_leaf():
    assert make(1).child.is_leaf()
