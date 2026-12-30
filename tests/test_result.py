from collections.abc import Callable
from typing import Any, NoReturn
from unittest.mock import Mock

import pytest

from rust_mimic import result
from rust_mimic.option import Null, Some
from rust_mimic.result import Err, Ok, Result, is_err, is_ok


def must_not_run(*_: object) -> NoReturn:
    pytest.fail("this closure must not be called")


# --- predicates --------------------------------------------------------


@pytest.mark.parametrize(
    ("result", "ok"),
    [
        (Ok(1), True),
        (Err("e"), False),
        # Falsy and None payloads must not change the variant.
        (Ok(None), True),
        (Err(None), False),
    ],
)
def test_is_ok_is_err(result: Result[Any, Any], ok: bool) -> None:
    assert result.is_ok() is ok
    assert result.is_err() is not ok
    assert is_ok(result) is ok
    assert is_err(result) is not ok


def test_is_ok_and() -> None:
    assert Ok(2).is_ok_and(lambda x: x > 1) is True
    assert Ok(0).is_ok_and(lambda x: x > 1) is False
    assert Err("e").is_ok_and(must_not_run) is False


def test_is_err_and() -> None:
    assert Err("boom").is_err_and(lambda e: e == "boom") is True
    assert Err("boom").is_err_and(lambda e: e == "no") is False
    assert Ok(1).is_err_and(must_not_run) is False


# --- equality and pattern matching -------------------------------------


def test_equality() -> None:
    assert Ok(1) == Ok(1)  # NOSONAR
    assert Err(1) == Err(1)  # NOSONAR
    assert Ok(1) != Err(1)
    assert Ok(1) != Ok(2)


@pytest.mark.parametrize(
    ("result", "expected"),
    [
        (Ok(1), "ok 1"),
        (Err("e"), "err e"),
    ],
)
def test_structural_pattern_matching(result: Result[int, str], expected: str) -> None:
    match result:
        case Ok(value):
            actual = f"ok {value}"
        case Err(value):
            actual = f"err {value}"
    assert actual == expected


# --- mapping -----------------------------------------------------------


def test_map() -> None:
    assert Ok(2).map(str) == Ok("2")
    assert Err("e").map(must_not_run) == Err("e")


def test_map_err() -> None:
    assert Err(2).map_err(str) == Err("2")
    assert Ok(1).map_err(must_not_run) == Ok(1)


def test_map_mut() -> None:
    ok, err = Ok(1), Err("e")
    ok.map_mut(lambda x: x + 1)
    err.map_mut(must_not_run)
    assert ok == Ok(2)
    assert err == Err("e")


def test_map_mut_err() -> None:
    ok, err = Ok(1), Err("e")
    ok.map_mut_err(must_not_run)
    err.map_mut_err(str.upper)
    assert ok == Ok(1)
    assert err == Err("E")


def test_match() -> None:
    assert (
        Ok(2).match(
            ok=lambda x: x * 10,
            err=must_not_run,
        )
        == 20
    )
    assert (
        Err("e").match(
            ok=must_not_run,
            err=str.upper,
        )
        == "E"
    )


def test_map_or_else_takes_default_first_like_rust() -> None:
    assert (
        Ok("foo").map_or_else(
            lambda e: -1,
            len,
        )
        == 3
    )
    assert (
        Err("bad").map_or_else(
            lambda e: f"default: {e}",
            must_not_run,
        )
        == "default: bad"
    )


# --- boolean-like combinators ------------------------------------------


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (Ok(1), Ok(2), Ok(2)),
        (Ok(1), Err("late"), Err("late")),
        (Err("early"), Ok(2), Err("early")),
        (Err("early"), Err("late"), Err("early")),
    ],
)
def test_and(
    left: Result[int, str],
    right: Result[int, str],
    expected: Result[int, str],
) -> None:
    assert left.and_(right) == expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (Ok(1), Ok(2), Ok(1)),
        (Ok(1), Err("late"), Ok(1)),
        (Err("early"), Ok(2), Ok(2)),
        (Err("early"), Err("late"), Err("late")),
    ],
)
def test_or(
    left: Result[int, str],
    right: Result[int, str],
    expected: Result[int, str],
) -> None:
    assert left.or_(right) == expected


def test_and_then() -> None:
    assert Ok(2).and_then(lambda x: Ok(x + 1)) == Ok(3)
    assert Ok(2).and_then(lambda x: Err("no")) == Err("no")
    assert Err("e").and_then(must_not_run) == Err("e")


def test_or_else() -> None:
    assert Ok(1).or_else(must_not_run) == Ok(1)
    assert Err("e").or_else(lambda e: Ok(len(e))) == Ok(1)
    # The error type may change.
    assert Err("e").or_else(lambda e: Err(len(e))) == Err(1)


# --- flatten -----------------------------------------------------------


@pytest.mark.parametrize(
    ("nested", "expected"),
    [
        (Ok(Ok(1)), Ok(1)),
        (Ok(Err("inner")), Err("inner")),
        (Err("outer"), Err("outer")),
        # Only one layer is removed.
        (Ok(Ok(Ok(1))), Ok(Ok(1))),
    ],
)
def test_flatten(
    nested: Result[Result[Any, str], str], expected: Result[Any, str]
) -> None:
    assert nested.then(result.flatten) == expected


# --- inspection --------------------------------------------------------


def test_inspect() -> None:
    spy = Mock()
    result = Ok(1)
    assert result.inspect(spy) is result
    spy.assert_called_once_with(1)
    assert Err("e").inspect(must_not_run) == Err("e")


def test_inspect_err() -> None:
    spy = Mock()
    result = Err("e")
    assert result.inspect_err(spy) is result
    spy.assert_called_once_with("e")
    assert Ok(1).inspect_err(must_not_run) == Ok(1)


# --- extraction --------------------------------------------------------


def test_err_returns_option() -> None:
    assert Err("e").err() == Some("e")
    assert Ok(1).err() == Null()


def test_unwrap_family_success() -> None:
    assert Ok(1).unwrap() == 1
    assert Ok(1).expect("unused") == 1
    assert Err("e").unwrap_err() == "e"
    assert Err("e").expect_err("unused") == "e"


@pytest.mark.parametrize(
    ("call", "fragments"),
    [
        (lambda: Err("boom").unwrap(), ["'boom'"]),
        (lambda: Ok(42).unwrap_err(), ["42"]),
    ],
)
def test_failures_report_message_and_payload(
    call: Callable[[], object], fragments: list[str]
) -> None:
    with pytest.raises(ValueError) as info:
        call()
    for fragment in fragments:
        assert fragment in str(info.value)


def test_expect_err_requires_a_message() -> None:
    with pytest.raises(TypeError):
        Err("e").expect_err()  # pyright: ignore[reportCallIssue]


def test_unwrap_or_else() -> None:
    assert Ok(1).unwrap_or_else(must_not_run) == 1
    assert Err("abc").unwrap_or_else(len) == 3


def test_into_ok_and_into_err() -> None:
    assert Ok(1).into_ok() == 1
    assert Err("e").into_err() == "e"
