"""Класс-анализатор: рецепт с историей применённых операций."""

from ..logger import get_logger
logger = get_logger("recipecli.analyzers")

class Recipe:
    def __init__(self, ingredients: list[str]) -> None:
        self._ingredients = list(ingredients)
        self._history: list[str] = []

    def __call__(self, operation: "Callable[[list[str]], list[str]]") -> None:
        self._ingredients = operation(self._ingredients)
        self._history.append(operation.__name__)

    def __len__(self) -> int:
        return len(self._ingredients)

    def __str__(self) -> str:
        preview = self._ingredients[:3]
        return f"Recipe({len(self._ingredients)} ингредиентов): {', '.join(preview)}"

    def history(self) -> list[str]:
        return list(self._history)

    @property
    def ingredients(self) -> list[str]:
        return list(self._ingredients)