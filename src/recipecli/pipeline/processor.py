"""Класс-конвейер: последовательное применение операций к ингредиентам."""

from ..logger import get_logger
logger = get_logger("recipecli.pipeline")

from typing import Callable, Iterator
Operation = Callable[[list[str]], list[str]]

class CookingPipeline:
    def __init__(self, operations: list[Operation]) -> None:
        self._operations = list(operations)

    def process(self, ingredients, verbose: bool = False):
        current = list(ingredients)
        for operation in self._operations:
            current = operation(current)
            logger.debug("[%s] -> %d ингредиентов", operation.__name__, len(current))
        return current

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self) -> Iterator[Operation]:
        return iter(self._operations)