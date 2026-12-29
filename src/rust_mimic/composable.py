lazy from collections.abc import Callable
lazy from typing import Self


class Composable:
    def then[T](self, fn: Callable[[Self], T]) -> T:
        return fn(self)
