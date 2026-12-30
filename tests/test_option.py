from unittest.mock import Mock

import pytest

from rust_mimic.option import Null, Option, Some, is_null, is_some

VALUES: list[object] = [0, 1, "", "a", False, None, [], {"k": 1}]


@pytest.mark.parametrize("value", VALUES)
def test_some_predicates(value: object) -> None:
    opt = Some(value)
    assert opt.is_some() is True
    assert opt.is_null() is False
    assert is_some(opt) is True
    assert is_null(opt) is False


def test_null_predicates() -> None:
    opt: Null[int] = Null()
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
    opt: Null[int] = Null()
    assert opt.map(fn) is opt
    fn.assert_not_called()


def test_map_mut_updates_in_place() -> None:
    opt = Some(2)
    alias = opt
    assert opt.map_mut(lambda x: x * 10) is None
    assert alias == Some(20)


def test_map_mut_on_null_skips_fn() -> None:
    opt: Null[int] = Null()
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
    assert Null[int]().map(f).map(g) == Null[int]().map(lambda x: g(f(x)))


def test_equality() -> None:
    assert Some(1) == Some(1)  # NOSONAR
    assert Some(1) != Some(2)
    assert Null() == Null()  # NOSONAR
    assert Some(None) != Null()
    assert Some(1) != 1


@pytest.mark.parametrize("opt", [Some(1), Null[int]()])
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
    assert str(exc.value) == message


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
    assert getattr(Some(1), method)(some, null) == "s"
    some.assert_called_once_with(1)
    null.assert_not_called()


@pytest.mark.parametrize("method", ["match", "map_or_else"])
def test_null_branches_to_null_handler(method: str) -> None:
    some, null = Mock(), Mock(return_value="n")
    assert getattr(Null[object](), method)(some, null) == "n"
    some.assert_not_called()
    null.assert_called_once_with()


@pytest.mark.parametrize("result", [Some("x"), Null[str]()])
def test_some_and_then_returns_fn_result_unwrapped(result: Option[object]) -> None:
    fn = Mock(return_value=result)
    assert Some(1).and_then(fn) is result
    fn.assert_called_once_with(1)


def test_null_and_then_skips_fn() -> None:
    opt: Null[int] = Null()
    fn = Mock()
    assert opt.and_then(fn) is opt
    fn.assert_not_called()


def test_some_or_else_returns_self_and_skips_fn() -> None:
    opt, fn = Some(1), Mock()
    assert opt.or_else(fn) is opt
    fn.assert_not_called()


@pytest.mark.parametrize("result", [Some(2), Null[int]()])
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
    for m in (Some(3), Some(-3), Null[int]()):
        assert m.and_then(Some) == m
        assert m.and_then(f).and_then(g) == m.and_then(lambda x: f(x).and_then(g))
