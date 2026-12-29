import sys

import pytest

from tests.test_linked_list import make

SIZE = sys.getrecursionlimit() * 2


def test_construction_is_not_recursive():
    assert make(*range(SIZE)).value == 0


@pytest.mark.xfail(raises=RecursionError, strict=True, reason="recursive __iter__")
def test_iteration():
    assert sum(1 for _ in make(*range(SIZE))) == SIZE


@pytest.mark.xfail(raises=RecursionError, strict=True, reason="recursive map")
def test_map():
    make(*range(SIZE)).map(lambda x: x)
