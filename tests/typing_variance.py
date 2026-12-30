from rust_mimic import Err, Ok, Option, Result, Some


def check_some(x: Some[bool]) -> None:
    _: Some[int] = x


def check_option(x: Option[bool]) -> None:
    _: Option[int] = x


def check_ok(x: Ok[bool]) -> None:
    _: Ok[int] = x


def check_err(x: Err[KeyError]) -> None:
    _: Err[Exception] = x


def check_result(x: Result[bool, KeyError]) -> None:
    _: Result[int, Exception] = x


def check_not_contravariant(x: Some[int]) -> None:
    _: Some[bool] = x  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]
