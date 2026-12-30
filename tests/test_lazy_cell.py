from unittest.mock import Mock

import pytest

from rust_mimic import Some
from rust_mimic.cells.nullable_cell import NullableCell
from rust_mimic.option import Null, Option
from rust_mimic.result import Err, Ok, Result


class TestNullableCell:
    # Initialization and basic access

    def test_default_initialization(self) -> None:
        cell: NullableCell[int] = NullableCell()

        assert isinstance(cell.get(), Null)

    def test_initialization_with_value(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        assert cell.get().unwrap() == 42
        assert cell.get() == Some(42)

    def test_none_is_a_valid_stored_value(self) -> None:
        cell: NullableCell[int | None] = NullableCell(None)

        assert cell.get().unwrap() is None
        assert cell.get() == Some(None)

    def test_set(self) -> None:
        cell: NullableCell[int] = NullableCell()
        cell.set(42)

        assert cell.get().unwrap() == 42

    def test_get_uninitialized_raises_value_error(self) -> None:
        cell: NullableCell[int] = NullableCell()

        with pytest.raises(ValueError):
            cell.get().unwrap()

    def test_try_get_uninitialized(self) -> None:
        cell: NullableCell[int] = NullableCell()

        assert isinstance(cell.get(), Null)

    def test_try_get_initialized(self) -> None:
        cell: NullableCell[str] = NullableCell("hello")

        assert cell.get() == Some("hello")

    # Lazy initialization

    def test_get_or_init_initializes_empty_cell(self) -> None:
        init: Mock = Mock(return_value=42)
        cell: NullableCell[int] = NullableCell()

        result: int = cell.get_or_init(init)

        assert result == 42
        assert cell.get().unwrap() == 42
        init.assert_called_once_with()

    def test_get_or_init_preserves_existing_value(self) -> None:
        init: Mock = Mock(return_value=99)
        cell: NullableCell[int] = NullableCell(42)

        result: int = cell.get_or_init(init)

        assert result == 42
        init.assert_not_called()

    def test_get_or_init_calls_initializer_only_once(self) -> None:
        init: Mock = Mock(return_value=42)
        cell: NullableCell[int] = NullableCell()

        assert cell.get_or_init(init) == 42
        assert cell.get_or_init(init) == 42

        init.assert_called_once_with()

    def test_get_or_insert(self) -> None:
        cell: NullableCell[int] = NullableCell()

        result: int = cell.get_or_insert(42)

        assert result == 42
        assert cell.get().unwrap() == 42

    def test_get_or_insert_preserves_existing_value(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        result: int = cell.get_or_insert(42)

        assert result == 10
        assert cell.get().unwrap() == 10

    def test_get_or_insert_with(self) -> None:
        init: Mock = Mock(return_value=42)
        cell: NullableCell[int] = NullableCell()

        result: int = cell.get_or_insert_with(init)

        assert result == 42
        assert cell.get().unwrap() == 42
        init.assert_called_once_with()

    def test_get_or_insert_with_skips_initializer(self) -> None:
        init: Mock = Mock(return_value=42)
        cell: NullableCell[int] = NullableCell(10)

        assert cell.get_or_insert_with(init) == 10

        init.assert_not_called()

    # Fallible lazy initialization

    def test_get_or_try_insert_with_success(self) -> None:
        init: Mock = Mock(return_value=Ok(42))
        cell: NullableCell[int] = NullableCell()

        result: Result[int, ValueError] = cell.get_or_try_insert_with(init)

        assert result == Ok(42)
        assert cell.get().unwrap() == 42
        init.assert_called_once_with()

    def test_get_or_try_insert_with_error(self) -> None:
        error: ValueError = ValueError("initialization failed")
        init: Mock = Mock(return_value=Err(error))
        cell: NullableCell[int] = NullableCell()

        result: Result[int, ValueError] = cell.get_or_try_insert_with(init)

        assert result == Err(error)
        assert isinstance(cell.get(), Null)
        init.assert_called_once_with()

    def test_get_or_try_insert_with_existing_value(self) -> None:
        init: Mock = Mock(return_value=Ok(99))
        cell: NullableCell[int] = NullableCell(42)

        result: Result[int, ValueError] = cell.get_or_try_insert_with(init)

        assert result == Ok(42)
        assert cell.get().unwrap() == 42
        init.assert_not_called()

    # Mapping

    def test_map_initialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        mapped: NullableCell[int] = cell.map(lambda x: x * 2)

        assert mapped.get().unwrap() == 20
        assert cell.get().unwrap() == 10

    def test_map_uninitialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell()

        mapped: NullableCell[int] = cell.map(lambda x: x * 2)

        assert isinstance(mapped.get(), Null)

    def test_map_does_not_mutate_original(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        mapped: NullableCell[int] = cell.map(lambda x: x + 5)

        assert cell.get().unwrap() == 10
        assert mapped.get().unwrap() == 15

    def test_map_changes_type(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        mapped: NullableCell[str] = cell.map(str)

        assert mapped.get().unwrap() == "42"

    def test_map_mut(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        result: None = cell.map_mut(lambda x: x * 2)

        assert result is None
        assert cell.get().unwrap() == 20

    def test_map_mut_uninitialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell()

        cell.map_mut(lambda x: x * 2)

        assert isinstance(cell.get(), Null)

    # Insert and replace

    def test_insert(self) -> None:
        cell: NullableCell[int] = NullableCell()

        result: int = cell.insert(42)

        assert result == 42
        assert cell.get().unwrap() == 42

    def test_insert_overwrites_existing_value(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        result: int = cell.insert(42)

        assert result == 42
        assert cell.get().unwrap() == 42

    def test_replace_uninitialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell()

        result: Option[int] = cell.replace(42)

        assert isinstance(result, Null)
        assert cell.get().unwrap() == 42

    def test_replace_initialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell(10)

        result: Option[int] = cell.replace(42)

        assert result == Some(10)
        assert cell.get().unwrap() == 42

    # Take

    def test_take_initialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        result: Option[int] = cell.take()

        assert result == Some(42)
        assert isinstance(cell.get(), Null)

    def test_take_uninitialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell()

        result: Option[int] = cell.take()

        assert isinstance(result, Null)
        assert isinstance(cell.get(), Null)

    def test_take_can_be_called_multiple_times(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        assert cell.take() == Some(42)
        assert isinstance(cell.take(), Null)

    # Conditional take

    def test_take_if_predicate_matches(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        result: Option[int] = cell.take_if(lambda x: x > 10)

        assert result == Some(42)
        assert isinstance(cell.get(), Null)

    def test_take_if_predicate_does_not_match(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        result: Option[int] = cell.take_if(lambda x: x < 10)

        assert isinstance(result, Null)
        assert cell.get().unwrap() == 42

    def test_take_if_uninitialized_cell(self) -> None:
        cell: NullableCell[int] = NullableCell()
        predicate: Mock = Mock(return_value=True)

        result: Option[int] = cell.take_if(predicate)

        assert isinstance(result, Null)
        predicate.assert_not_called()

    def test_take_if_does_not_mutate_when_predicate_fails(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        cell.take_if(lambda x: False)

        assert cell.get().unwrap() == 42

    def test_take_if_mutates_when_predicate_matches(self) -> None:
        cell: NullableCell[int] = NullableCell(42)

        cell.take_if(lambda x: True)

        assert isinstance(cell.get(), Null)
