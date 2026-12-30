from typing import NoReturn, TypeGuard, assert_type
from unittest.mock import Mock

import pytest

from rust_mimic import option
from rust_mimic.option import Null, Option, Some, is_null, is_some
from rust_mimic.result import Err, Ok, Result

VALUES: list[object] = [0, 1, "", "a", False, None, [], {"k": 1}]


@pytest.mark.parametrize("value", VALUES)
def test_some_predicates(value: object) -> None:
    opt = Some(value)
    assert opt.is_some() is True
    assert opt.is_null() is False
    assert is_some(opt) is True
    assert is_null(opt) is False


def test_null_predicates() -> None:
    opt: Null = Null()
    assert opt.is_some() is False
    assert opt.is_null() is True
    assert is_some(opt) is False
    assert is_null(opt) is True


def test_map_returns_new_some_and_keeps_original() -> None:
    original = Some(2)
    result = original.map(str)
    assert result == Some("2")
    assert result is not original
    assert original == Some(2)


def test_map_calls_fn_once_with_value() -> None:
    fn = Mock(return_value="out")
    assert Some("in").map(fn) == Some("out")
    fn.assert_called_once_with("in")


def test_map_returning_none_stays_some() -> None:
    assert Some(1).map(lambda _: None) == Some(None)


def test_map_does_not_flatten() -> None:
    assert Some(1).map(Some) == Some(Some(1))


def test_map_on_null_skips_fn() -> None:
    fn = Mock()
    opt: Null = Null()
    assert opt.map(fn) is opt
    fn.assert_not_called()


def test_map_mut_updates_in_place() -> None:
    opt = Some(2)
    alias = opt
    assert opt.map_mut(lambda x: x * 10) is None
    assert alias == Some(20)


def test_map_mut_on_null_skips_fn() -> None:
    opt: Null = Null()
    fn = Mock()
    assert opt.map_mut(fn) is None
    assert opt == Null()
    fn.assert_not_called()


@pytest.mark.parametrize("method", ["map", "map_mut"])
def test_exceptions_propagate_and_value_is_unchanged(method: str) -> None:
    opt = Some(1)
    with pytest.raises(ZeroDivisionError):
        getattr(opt, method)(lambda x: x / 0)  # type: ignore
    assert opt == Some(1)


@pytest.mark.parametrize("value", VALUES)
def test_functor_identity_law(value: object) -> None:
    assert Some(value).map(lambda x: x) == Some(value)


def test_functor_composition_law() -> None:
    def f(x: int) -> int:
        return x + 1

    def g(x: int) -> int:
        return x * 2

    assert Some(3).map(f).map(g) == Some(3).map(lambda x: g(f(x)))
    assert Null().map(f).map(g) == Null().map(lambda x: g(f(x)))


def test_equality() -> None:
    assert Some(1) == Some(1)  # NOSONAR
    assert Some(1) != Some(2)
    assert Null() == Null()  # NOSONAR
    assert Some(None) != Null()
    assert Some(1) != 1


@pytest.mark.parametrize("opt", [Some(1), Null()])
def test_instances_are_unhashable(opt: Option[object]) -> None:
    # Documents current behaviour of a non-frozen dataclass.
    with pytest.raises(TypeError):
        hash(opt)


def test_pattern_matching() -> None:
    def describe(opt: Option[object]) -> str:
        match opt:
            case Some(v):
                return f"some {v}"
            case Null():
                return "null"
        raise AssertionError("unexpected Option variant")

    assert describe(Some(5)) == "some 5"
    assert describe(Null()) == "null"


@pytest.mark.parametrize("value", VALUES)
def test_some_unwrapping_returns_value(value: object) -> None:
    fallback = Mock()
    opt = Some(value)
    assert opt.unwrap() is value
    assert opt.expect("unused") is value
    assert opt.unwrap_or_else(fallback) is value
    fallback.assert_not_called()


@pytest.mark.parametrize("args, message", [((), ""), (("boom",), "boom")])
def test_null_unwrap_raises(args: tuple[str, ...], message: str) -> None:
    with pytest.raises(ValueError) as exc:
        Null().unwrap(*args)
    assert message in str(exc.value)


def test_null_expect_raises_with_message() -> None:
    with pytest.raises(ValueError, match="needed a value"):
        Null().expect("needed a value")


def test_null_unwrap_or_else_returns_fallback() -> None:
    fn = Mock(return_value=7)
    assert Null().unwrap_or_else(fn) == 7
    fn.assert_called_once_with()


@pytest.mark.parametrize("method", ["match", "map_or_else"])
def test_some_branches_to_some_handler(method: str) -> None:
    some, null = Mock(return_value="s"), Mock()
    if method == "map_or_else":
        assert getattr(Some(1), method)(null, some) == "s"
    else:
        assert getattr(Some(1), method)(some, null) == "s"
    some.assert_called_once_with(1)
    null.assert_not_called()


@pytest.mark.parametrize("method", ["match", "map_or_else"])
def test_null_branches_to_null_handler(method: str) -> None:
    some, null = Mock(), Mock(return_value="n")
    if method == "map_or_else":
        assert getattr(Null(), method)(null, some) == "n"
    else:
        assert getattr(Null(), method)(some, null) == "n"
    some.assert_not_called()
    null.assert_called_once_with()


@pytest.mark.parametrize("result", [Some("x"), Null()])
def test_some_and_then_returns_fn_result_unwrapped(result: Option[object]) -> None:
    fn = Mock(return_value=result)
    assert Some(1).and_then(fn) is result
    fn.assert_called_once_with(1)


def test_null_and_then_skips_fn() -> None:
    opt: Null = Null()
    fn = Mock()
    assert opt.and_then(fn) is opt
    fn.assert_not_called()


def test_some_or_else_returns_self_and_skips_fn() -> None:
    opt, fn = Some(1), Mock()
    assert opt.or_else(fn) is opt
    fn.assert_not_called()


@pytest.mark.parametrize("result", [Some(2), Null()])
def test_null_or_else_returns_fn_result(result: Option[object]) -> None:
    fn = Mock(return_value=result)
    assert Null().or_else(fn) is result
    fn.assert_called_once_with()


def test_and_then_monad_laws() -> None:
    def f(x: int) -> Option[int]:
        return Some(x + 1)

    def g(x: int) -> Option[int]:
        return Some(x * 2) if x > 0 else Null()

    assert Some(3).and_then(f) == f(3)
    for m in (Some(3), Some(-3), Null()):
        assert m.and_then(Some) == m
        assert m.and_then(f).and_then(g) == m.and_then(lambda x: f(x).and_then(g))


def must_not_run(*_: object) -> NoReturn:
    pytest.fail("this closure must not be called")


def test_predicates() -> None:
    assert Some(None).is_some()
    assert Null().is_null()
    assert Some(2).is_some_and(lambda x: x > 1)
    assert not Null().is_some_and(must_not_run)
    assert not Some(0).is_null_or(lambda x: x > 1)
    assert Null().is_null_or(must_not_run)


def test_singleton() -> None:
    assert Null() is Null()


def test_extraction() -> None:
    assert Some(1).unwrap() == Some(1).expect("x") == 1
    assert Some(1).unwrap_or(2) == 1
    assert Null().unwrap_or(2) == 2
    assert Some(1).unwrap_or_else(must_not_run) == 1
    assert Null().unwrap_or_else(lambda: 2) == 2
    with pytest.raises(ValueError):
        Null().unwrap()
    with pytest.raises(ValueError, match="ctx"):
        Null().expect("ctx")


def test_mapping() -> None:
    assert Some(2).map(str) == Some("2")
    assert Null().map(must_not_run) is Null()
    assert Some("ab").map_or(0, len) == 2
    assert Null().map_or(0, must_not_run) == 0
    assert Some("ab").map_or_else(must_not_run, len) == 2
    assert Null().map_or_else(lambda: 0, must_not_run) == 0
    assert Some(1).match(str, must_not_run) == "1"
    assert Null().match(must_not_run, lambda: "n") == "n"


def test_mutation_inspect_iter() -> None:
    some = Some(1)
    some.map_mut(lambda x: x + 1)
    seen: list[int] = []
    assert some.inspect(seen.append) is some
    # assert seen == list(some.iter()) == [2]
    assert Null().inspect(must_not_run) is Null()
    # assert list(Null().iter()) == []


def test_ok_or() -> None:
    assert Some(1).ok_or("e") == Ok(1)
    assert Null().ok_or("e") == Err("e")
    assert Some(1).ok_or_else(must_not_run) == Ok(1)
    assert Null().ok_or_else(lambda: "e") == Err("e")


@pytest.mark.parametrize("a", [Some(1), Null()])
@pytest.mark.parametrize("b", [Some(2), Null()])
def test_boolean_combinators(a: Option[int], b: Option[int]) -> None:
    both = a.is_some() and b.is_some()
    assert a.and_(b) == (b if a.is_some() else a)
    assert a.or_(b) == (a if a.is_some() else b)
    assert a.or_else(lambda: b) == (a if a.is_some() else b)
    assert a.xor(b) == (Null() if both else a if a.is_some() else b)
    assert a.zip(b) == (Some((1, 2)) if both else Null())


def test_and_then_filter() -> None:
    assert Some(1).and_then(lambda x: Some(x + 1)) == Some(2)
    assert Null().and_then(must_not_run) is Null()
    assert Some(2).filter(lambda x: x > 1) == Some(2)
    assert Some(0).filter(lambda x: x > 1) is Null()
    assert Null().filter(must_not_run) is Null()


def test_free_functions() -> None:
    assert option.flatten(Some(Some(1))) == Some(1)
    assert option.flatten(Some(Null())) is Null()
    assert option.flatten(Null()) is Null()
    assert option.unzip(Some((1, "a"))) == (Some(1), Some("a"))
    assert option.unzip(Null()) == (Null(), Null())
    assert option.transpose(Some(Ok(1))) == Ok(Some(1))
    assert option.transpose(Some(Err("e"))) == Err("e")
    assert option.transpose(Null()) == Ok(Null())


def check_types(
    x: Option[int],
    nested: Option[Option[int]],
    pair: Option[tuple[int, str]],
    res: Option[Result[int, str]],
    mixed: Some[int | str],
) -> None:
    if is_some(x):
        assert_type(x, Some[int])
    else:
        assert_type(x, Null)
    if is_null(x):
        assert_type(x, Null)
    else:
        assert_type(x, Some[int])
    assert_type(option.flatten(nested), Some[int] | Null)
    assert_type(Some(1).ok_or("e"), Ok[int])
    assert_type(Null().ok_or("e"), Err[str])
    assert_type(Some(1).xor(Null()), Some[int])
    assert_type(Some(1).zip(Some("a")), Some[tuple[int, str]])
    assert_type(Some(1).and_(Null()), Null)
    assert_type(Null().or_(Some(1)), Some[int])

    def is_int(v: int | str) -> TypeGuard[int]:
        return isinstance(v, int)

    assert_type(mixed.filter(is_int), Some[int] | Null)
    option.unzip(pair)
    option.transpose(res)
