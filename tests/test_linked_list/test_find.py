from typing import Any, Literal
from unittest.mock import Mock, call

import pytest

from tests.test_linked_list import make


def test_returns_first_match():
    assert make(1, 2, 3, 4).find(lambda x: x % 2 == 0).value == 2


@pytest.mark.parametrize("value", [0, None, False, ""])
def test_returns_falsy_match(value: Literal[0, False, ""] | None):
    assert make(value).find(lambda x: x == value).value is value


def test_stops_at_first_match():
    predicate = Mock(side_effect=lambda x: x == 2)  # type: ignore
    make(1, 2, 3).find(predicate)
    assert predicate.call_args_list == [call(1), call(2)]


@pytest.mark.parametrize("items", [(), (1, 3)], ids=["empty", "no-match"])
def test_no_match_raises_value_error(items: list[Any]):
    with pytest.raises(ValueError):
        make(*items).find(lambda x: x == 2)


@pytest.mark.parametrize("items", [(), (1, 3)], ids=["empty", "no-match"])
def test_try_find_no_match_returns_none(items: list[Any]):
    assert make(*items).try_find(lambda x: x == 2) is None
