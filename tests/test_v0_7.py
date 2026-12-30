"""Tests for the 0.7.0 changes: exports, NullableCell.get, Null and OnceCell."""

import copy
import pickle
from collections.abc import Callable
from unittest.mock import Mock

import pytest

import rust_mimic
from rust_mimic import (
    Err,
    Null,
    Ok,
    Option,
    Result,
    Some,
    nullable_cell,
    option,
    result,
)
from rust_mimic.once_cell import OnceCell


@pytest.mark.parametrize("name", rust_mimic.__all__)
def test_every_name_in_all_resolves(name: str) -> None:
    assert getattr(rust_mimic, name) is not None


@pytest.mark.parametrize(
    ("name", "module"),
    [
        ("Ok", result),
        ("Err", result),
        ("Result", result),
        ("Some", option),
        ("Null", option),
        ("NullableCell", nullable_cell),
    ],
)
def test_top_level_export_is_the_submodule_object(name: str, module: object) -> None:
    assert getattr(rust_mimic, name) is getattr(module, name)


# NullableCell.get


def test_get_on_empty_cell_returns_the_null_singleton() -> None:
    assert rust_mimic.NullableCell[int]().get() is rust_mimic.Null()


@pytest.mark.parametrize("value", [0, False, "", None, rust_mimic.Null()])
def test_get_wraps_falsy_and_null_values_in_some(value: object) -> None:
    assert rust_mimic.NullableCell(value).get() == rust_mimic.Some(value)


def test_get_result_is_not_changed_by_later_cell_writes() -> None:
    cell: rust_mimic.NullableCell[int] = rust_mimic.NullableCell(1)
    before: Option[int] = cell.get()

    cell.set(2)
    cell.take()

    assert before == rust_mimic.Some(1)


def test_mutating_the_returned_some_does_not_change_the_cell() -> None:
    cell: rust_mimic.NullableCell[int] = rust_mimic.NullableCell(1)

    cell.get().map_mut(lambda x: x + 1)

    assert cell.get() == rust_mimic.Some(1)


def test_get_does_not_copy_the_stored_object() -> None:
    value: list[int] = []

    assert rust_mimic.NullableCell(value).get().unwrap() is value


# Null singleton


@pytest.mark.parametrize(
    "clone",
    [
        lambda x: type(x)(),  # type: ignore
        copy.copy,
        copy.deepcopy,
        lambda x: pickle.loads(pickle.dumps(x)),  # type: ignore
    ],  # type: ignore
    ids=["construct", "copy", "deepcopy", "pickle"],
)
def test_null_stays_a_singleton(clone: Callable[[Null], Null]) -> None:
    null: Null = Null()

    assert clone(null) is null


# OnceCell


@pytest.mark.parametrize("value", [42, None])
def test_once_cell_initializes_only_once(value: int | None) -> None:
    cell: OnceCell[int | None] = OnceCell()
    first: Mock = Mock(return_value=value)
    second: Mock = Mock(return_value=0)

    assert cell.get_or_init(first) is value
    assert cell.get_or_init(second) is value
    first.assert_called_once_with()
    second.assert_not_called()


def test_once_cell_stays_empty_if_initializer_raises() -> None:
    cell: OnceCell[int] = OnceCell()

    with pytest.raises(RuntimeError):
        cell.get_or_init(Mock(side_effect=RuntimeError))

    assert cell.get() == Null()


@pytest.mark.parametrize("method", ["set", "insert"])
def test_once_cell_rejects_a_second_write(method: str) -> None:
    cell: OnceCell[int] = OnceCell()
    write: Callable[[int], object] = getattr(cell, method)
    write(1)

    with pytest.raises(ValueError, match="already been initialized"):
        write(2)

    assert cell.get() == Some(1)


def test_once_cell_insert_returns_the_value() -> None:
    cell: OnceCell[int] = OnceCell()

    assert cell.insert(1) == 1


def test_once_cell_get_or_insert_keeps_the_first_value() -> None:
    cell: OnceCell[int] = OnceCell()

    assert cell.get_or_insert(1) == 1
    assert cell.get_or_insert(2) == 1


def test_once_cell_get_or_try_init_stores_ok() -> None:
    cell: OnceCell[int] = OnceCell()
    init: Mock = Mock(return_value=Ok(1))

    first: Result[int, str] = cell.get_or_try_init(init)
    second: Result[int, str] = cell.get_or_try_init(init)

    assert first == Ok(1)
    assert second == Ok(1)
    init.assert_called_once_with()


def test_once_cell_get_or_try_init_does_not_store_err() -> None:
    cell: OnceCell[int] = OnceCell()
    error: Result[int, str] = Err("no")

    assert cell.get_or_try_init(lambda: error) is error
    assert cell.get() == Null()


def test_once_cell_map_returns_a_new_cell() -> None:
    cell: OnceCell[int] = OnceCell(1)

    mapped: OnceCell[str] = cell.map(str)

    assert mapped.get() == Some("1")
    assert cell.get() == Some(1)


def test_once_cell_map_on_empty_cell_skips_the_function() -> None:
    fn: Mock = Mock()

    assert OnceCell[int]().map(fn).get() == Null()
    fn.assert_not_called()


def test_once_cell_can_be_set_again_after_take() -> None:
    cell: OnceCell[int] = OnceCell(1)

    assert cell.take() == Some(1)
    cell.set(2)

    assert cell.get() == Some(2)


@pytest.mark.parametrize(("matches", "left"), [(True, Null()), (False, Some(1))])
def test_once_cell_take_if(matches: bool, left: Option[int]) -> None:
    cell: OnceCell[int] = OnceCell(1)

    taken: Option[int] = cell.take_if(lambda _: matches)

    assert taken == (Some(1) if matches else Null())
    assert cell.get() == left
