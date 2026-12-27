# -*- coding: utf-8 -*-
"""Исправленный скрипт для отладки (ЛР 11, Этап 2, вариант Closure_3).

Все 7 багов из buggy_recipe.py исправлены.
Рядом с каждым исправлением — комментарий «БАГ N исправлен: ...».
"""

import functools
from typing import Callable, List

Ingredient = str
Operation = Callable[[List[Ingredient]], List[Ingredient]]


# ============================================================
# ЗАДАНИЕ 1. Фабрика операций обработки ингредиентов
# ============================================================

def create_slicer(thickness: float) -> Operation:
    """Возвращает операцию, «нарезающую» каждый ингредиент на кусочки заданной толщины."""
    def slicer(ingredients: List[Ingredient]) -> List[Ingredient]:
        # БАГ 1 исправлен: было f"_sliced_{thickness}mm_{ing}" (суффикс спереди),
        # стало f"{ing}_sliced_{thickness}mm" (ингредиент в начале, суффикс в конце)
        return [f"{ing}_sliced_{thickness}mm" for ing in ingredients]
    slicer.__name__ = f"slicer({thickness}mm)"
    return slicer


def create_marinator(sauce: str) -> Operation:
    """Возвращает операцию, «маринующую» ингредиенты в заданном соусе."""
    def marinator(ingredients: List[Ingredient]) -> List[Ingredient]:
        # БАГ 2 исправлен: было маринование только первого ингредиента (if i == 0),
        # стало маринование всех ингредиентов
        return [f"{ing}_in_{sauce}" for ing in ingredients]
    marinator.__name__ = f"marinator('{sauce}')"
    return marinator


def create_heater(temperature: int) -> Operation:
    """Возвращает операцию, «нагревающую» ингредиенты до заданной температуры."""
    def heater(ingredients: List[Ingredient]) -> List[Ingredient]:
        # БАГ 3 исправлен: было "_heated_{temperature}F" (Фаренгейт),
        # стало "_heated_{temperature}C" (Цельсий)
        return [f"{ing}_heated_{temperature}C" for ing in ingredients]
    heater.__name__ = f"heater({temperature})"
    return heater


def create_pipeline(operations: List[Operation]) -> Operation:
    """Возвращает функцию, применяющую список операций последовательно."""
    def pipeline(ingredients: List[Ingredient]) -> List[Ingredient]:
        result = ingredients
        # БАГ 4 исправлен: было for op in operations[::2] (каждая вторая),
        # стало for op in operations (все операции)
        for op in operations:
            result = op(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# ЗАДАНИЕ 2. Декораторы
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# ЗАДАНИЕ 3. Класс-рецепт
# ============================================================

class Recipe:
    """Класс-рецепт, хранящий список ингредиентов и применяющий к ним операции."""

    # БАГ 5 исправлен:
    #   было:  def __init__(self, ingredients, history: List[str] = []):
    #              self._ingredients = ingredients
    #              self._history = history
    #   стало: history=None по умолчанию (нет мутабельного аргумента) + копия списка
    def __init__(self, ingredients: List[Ingredient], history: List[str] | None = None):
        self._ingredients = list(ingredients)
        self._history = history if history is not None else []

    def __call__(self, operation: Callable) -> None:
        """Применяет операцию к ингредиентам, мутирует объект, обновляет историю."""
        self._ingredients = operation(self._ingredients)
        name = getattr(operation, '__name__', str(operation))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._ingredients)

    def __str__(self) -> str:
        # БАГ 6 исправлен: было preview = self._ingredients (все),
        # стало preview = self._ingredients[:3] (только первые 3)
        preview = self._ingredients[:3]
        lines = [f"  - {ing}" for ing in preview]
        result = "Рецепт:\n" + "\n".join(lines)
        if len(self._ingredients) > 3:
            result += f"\n  ... и ещё {len(self._ingredients) - 3} ингредиентов"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def ingredients(self) -> List[Ingredient]:
        return list(self._ingredients)


# ============================================================
# ЗАДАНИЕ 4. Класс-конвейер приготовления блюда
# ============================================================

class CookingPipeline:
    """Класс-конвейер, применяющий список операций к ингредиентам последовательно."""

    def __init__(self, operations: List[Operation]):
        self._operations = list(operations)

    def process(self, ingredients: List[Ingredient]) -> List[Ingredient]:
        """Применяет все операции последовательно с логированием."""
        current = list(ingredients)
        for op in self._operations:
            name = getattr(op, '__name__', str(op))
            current = op(current)
            print(f"[{name}] ингредиентов: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} ингредиентов")
        # БАГ 7 исправлен: было return len(current) (число),
        # стало return current (список ингредиентов)
        return current

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self):
        return iter(self._operations)


# ============================================================
# Тестовые данные
# ============================================================

INGREDIENTS = ["курица", "лук", "морковь", "картофель"]


# ============================================================
# ДЕМОНСТРАЦИЯ
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование исправленного скрипта (Closure_3)")
    print("=" * 60)

    # Тест 1: Нарезка
    print("\n--- Тест 1: Нарезка (толщина 2.0 мм) ---")
    slicer = create_slicer(2.0)
    result = slicer(["морковь"])
    print(f"Результат: '{result[0]}'")
    print("Ожидаем: 'морковь_sliced_2.0mm'")

    # Тест 2: Маринование
    print("\n--- Тест 2: Маринование в соусе 'соевый' ---")
    marinator = create_marinator("соевый")
    result = marinator(INGREDIENTS)
    marinated_count = sum(1 for ing in result if "_in_соевый" in ing)
    print(f"Промариновано ингредиентов: {marinated_count} (ожидаем 4)")

    # Тест 3: Нагрев
    print("\n--- Тест 3: Нагрев до 180 градусов ---")
    heater = create_heater(180)
    result = heater(["курица"])
    print(f"Результат: '{result[0]}'")
    print("Ожидаем: 'курица_heated_180C'")

    # Тест 4: Порядок конвейера
    print("\n--- Тест 4: Конвейер из 4 операций ---")
    pipeline = create_pipeline([
        create_slicer(2.0),
        create_marinator("соевый"),
        create_heater(180),
        create_slicer(5.0),
    ])
    result = pipeline(["морковь"])
    print(f"Результат: '{result[0]}'")
    print("Ожидаем: 'морковь_sliced_2.0mm_in_соевый_heated_180C_sliced_5.0mm'")

    # Тест 5: Независимость объектов
    print("\n--- Тест 5: Независимость объектов ---")
    recipe1 = Recipe(INGREDIENTS)
    recipe2 = Recipe(INGREDIENTS)
    recipe1(create_slicer(2.0))
    print(f"История recipe1: {recipe1.history()}")
    print(f"История recipe2: {recipe2.history()} (ожидаем [])")

    # Тест 6: __str__
    print("\n--- Тест 6: __str__ ---")
    recipe = Recipe(INGREDIENTS)
    print(f"str(recipe):\n{recipe}")
    print("Ожидаем: только первые 3 ингредиента")

    # Тест 7: Конвейер возвращает результат
    print("\n--- Тест 7: Конвейер возвращает результат ---")
    cp = CookingPipeline([create_heater(180)])
    result = cp.process(INGREDIENTS)
    print(f"Результат конвейера: {result} (тип: {type(result).__name__})")
    print("Ожидаем: список ингредиентов, а не число")

    print("\n" + "=" * 60)