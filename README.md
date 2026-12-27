# recipe-cli

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen)

CLI-утилита для обработки списка ингредиентов (рецептов): нарезка, маринование, нагрев.
Лабораторная работа № 10 — рефакторинг ЛР 8 (вариант Closure_3) в модульный пакет + консольный интерфейс.

## Предметная область и формат

- **Область:** Ингредиенты / рецепты.
- **Тип данных:** `list[str]` — по одному ингредиенту на строку.
- **Формат файла:** `.txt`.
- **Обоснование:** данные — плоский список строк, JSON избыточен.

## Структура проекта

```
Recipe_cli/
├── data/
│   └── input.txt
├── examples/
│   └── demo_usage.sh
├── src/
│   └── recipecli/
│       ├── __init__.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_analyzers.py
│   ├── test_decorators.py
│   ├── test_factories.py
│   └── test_pipeline.py
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
└── main.py
```

## Установка

Внешних зависимостей нет — используется стандартная библиотека Python 3.9+.

```bash
pip install -e .        # если есть pyproject.toml
# или без установки:
export PYTHONPATH=src    # Linux/macOS
$env:PYTHONPATH="src"    # PowerShell (Windows)
```

## Примеры запуска

```bash
# Справка
python main.py --help

# Режим process с фильтрами и подробным выводом
python main.py -i data/input.txt -o data/output.txt --mode process \
    --thickness 2.5 --sauce "соевый соус" --temperature 180 -v

# Режим analyze
python main.py -i data/input.txt --mode analyze --thickness 10 --sauce "оливковое масло"

# Режим stats
python main.py -i data/input.txt --mode stats

# Без фильтров — предупреждение, данные без изменений
python main.py -i data/input.txt -o data/output.txt --mode process
```

## Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|----------|----------|-----|--------------|--------------|------------|
| `--input` | `-i` | str | да | — | путь к входному файлу |
| `--output` | `-o` | str | нет | `data/output.txt` | путь к выходному файлу |
| `--mode` | `-m` | str + choices | нет | `process` | режим: `process`, `analyze`, `stats` |
| `--verbose` | `-v` | флаг | нет | `False` | подробный вывод шагов |
| `--thickness` | — | float | нет | `None` | толщина нарезки, мм (`create_slicer`) |
| `--sauce` | — | str | нет | `None` | соус для маринада (`create_marinator`) |
| `--temperature` | — | int | нет | `None` | температура нагрева, °C (`create_heater`) |
| `--help` | `-h` | — | — | — | справка |

## Режимы работы

| Режим | Что делает |
|-------|------------|
| `process` | Собирает конвейер из фабрик по аргументам и применяет к данным; результат пишется в выходной файл |
| `analyze` | Применяет операции через класс `Recipe`, выводит превью, количество ингредиентов и историю операций |
| `stats` | Выводит статистику: количество, уникальные значения, суммарно символов, средняя длина, самый длинный элемент |

## Коды возврата

| Код | Значение |
|-----|----------|
| `0` | Успех |
| `1` | Ошибка ввода: файл не найден, путь — папка, нет прав на чтение |
| `2` | Ошибка записи: нет прав на запись, не удалось создать директорию |
| `3` | Ошибка формата: файл не читается как UTF-8 (зарезервирован; для `.txt` — нечитаемая кодировка) |

## Логирование

Журнал пишется в `data/app.log` в режиме дозаписи. Формат строки:

```
[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение
```

Уровни: `INFO`, `WARNING`, `ERROR`, `DEBUG`. Логируются запуск с версией, аргументы, загрузка данных, применённые операции, сохранение и завершение. Флаг "-v" включает DEBUG в консоли; в файл data/app.log всегда пишется DEBUG (режим append)

## Тесты

```bash
# Linux/macOS
PYTHONPATH=src python -m unittest discover tests -v

# PowerShell
$env:PYTHONPATH="src"; python -m unittest discover -s tests -t . -v
```

Покрытие: фабрики (5 тестов), декораторы (3), анализатор (3), конвейер (3) — всего 14 тестов.

## Лицензия

MIT — см. файл `LICENSE`.

# Отчёт об отладке

Скрипт: `debugging/buggy_recipe.py` → исправлен в `debugging/fixed_recipe.py`.

| № | Строка кода | Как проявлялся | Как нашёл (отладчик) | Как исправил |
|---|-------------|----------------|----------------------|--------------|
| 1 | `create_slicer` → `return [f"_sliced_{thickness}mm_{ing}" for ing in ingredients]` | Тест 1: результат `'_sliced_2.0mm_морковь'` вместо `'морковь_sliced_2.0mm'` | Breakpoint на строке `return`, Step Over → Variables: `ingredients=['морковь']`, `thickness=2.0`, `result=['_sliced_2.0mm_морковь']` | Поменял шаблон f-строки: `f"{ing}_sliced_{thickness}mm"` |
| 2 | `create_marinator` → `for i, ing in enumerate(ingredients): if i == 0:` | Тест 2: маринуется 1 ингредиент из 4 (`marinated_count=1`) | Breakpoint в цикле `for i, ing`, Step Over → Variables: `i=0` → добавлен, `i=1` → пропущен; `result` содержит только первый маринованный | Убрал условие `if i == 0`, мариную все: `[f"{ing}_in_{sauce}" for ing in ingredients]` |
| 3 | `create_heater` → `return [f"{ing}_heated_{temperature}F" for ing in ingredients]` | Тест 3: `'курица_heated_180F'` вместо `'курица_heated_180C'` | Breakpoint на `return`, Step Over → Variables: `temperature=180`, `result=['курица_heated_180F']` | `F` → `C`: `f"{ing}_heated_{temperature}C"` |
| 4 | `create_pipeline` → `for op in operations[::2]:` | Тест 4: применяются 2 операции из 4, результат без `_in_соевый_heated_180C` | Breakpoint на `for`, Step Over → Variables: `operations` — 4 элемента, но цикл делает 2 итерации (срез `[::2]`) | Убрал срез: `for op in operations:` |
| 5 | `Recipe.__init__` → `def __init__(self, ingredients, history: List[str] = []):` и `self._ingredients = ingredients` | Тест 5: `recipe2.history()` не пуст; `Recipe(INGREDIENTS)` мутирует общий список | Breakpoint в `__init__`, Step Over → Variables: `history` один и тот же объект у всех экземпляров; `self._ingredients is ingredients` (та же ссылка) | `history: List[str] | None = None`; `self._ingredients = list(ingredients)`; `self._history = history if history is not None else []` |
| 6 | `Recipe.__str__` → `preview = self._ingredients` | Тест 6: в `str(recipe)` выводятся все 4 ингредиента, а не первые 3 | Breakpoint в `__str__`, Step Over → Variables: `preview` содержит 4 элемента | `preview = self._ingredients[:3]` |
| 7 | `CookingPipeline.process` → `return len(current)` | Тест 7: результат — `int` (`4`), а не `list` ингредиентов | Breakpoint на `return`, Step Over → Variables: `current` — список, но возвращается `len(current)` | `return current` |

# Отчёт о профилировании

## cProfile — топ-5 функций по cumulative time

| № | Функция | ncalls | tottime | cumtime | Доля cumtime, % | Смысл функции |
|---|---------|--------|---------|---------|-----------------|---------------|
| 1 | `pipeline/processor.py:13(process)` | 1000 | 0.008 | 0.025 | ~62% | Метод конвейера: последовательно применяет все операции к списку ингредиентов (вызывает slicer → marinator → heater) |
| 2 | `factories/transformers.py:6(slicer)` | 1000 | 0.006 | 0.006 | ~15% | Замыкание `create_slicer`: формирует строки `{ing}_sliced_{thickness}mm` для каждого ингредиента |
| 3 | `logging/__init__.py:1498(debug)` | 3000 | 0.003 | 0.004 | ~10% | Метод логгера `logger.debug`: пишет отладочное сообщение о шаге конвейера (вызывается 3 раза на прогон — по разу на операцию) |
| 4 | `factories/transformers.py:16(heater)` | 1000 | 0.003 | 0.003 | ~7.5% | Замыкание `create_heater`: формирует строки `{ing}_heated_{temperature}C` |
| 5 | `factories/transformers.py:11(marinator)` | 1000 | 0.002 | 0.002 | ~5% | Замыкание `create_marinator`: формирует строки `{ing}_in_{sauce}` |

## timeit — 1000 вызовов

| Операция | Время, с |
|----------|----------|
| slicer | 0.0044   |
| marinator | 0.0016   |
| heater | 0.0031   |
| pipeline | 0.0121   |

## Рекомендации по оптимизации

- Например: `CookingPipeline.process` делает несколько проходов по списку (по одному на операцию). Для больших данных можно объединить операции в один проход или использовать list comprehension там, где это возможно.
- Ещё вариант: кэшировать результаты повторяющихся операций, если входные данные не меняются.

slicer x1000: 0.004385599982924759
marinator x1000: 0.0016275999951176345
heater x1000: 0.0030875999946147203
pipeline x1000: 0.012088899966329336

## Отладка

Багнутый скрипт: `debugging/buggy_recipe.py`.
Исправленный: `debugging/fixed_recipe.py`.

Запуск в PyCharm: открыть файл → поставить breakpoint (клик слева от строки) → Debug (Shift+F9) → Step Over (F8) / Step Into (F7), смотреть Variables.

## Тестирование

```bash
$env:PYTHONPATH="src"     # PowerShell
pytest tests/ -v
```

Ожидаемый результат: **27 passed**.

## Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
```

### Отчёт `coverage report`

| Name | Stmts | Miss | Cover |
|------|-------|------|-------|
| `src\recipecli\__init__.py` | 7 | 0 | 100% |
| `src\recipecli\analyzers\__init__.py` | 2 | 0 | 100% |
| `src\recipecli\analyzers\analyzer.py` | 19 | 0 | 100% |
| `src\recipecli\decorators\__init__.py` | 2 | 0 | 100% |
| `src\recipecli\decorators\tools.py` | 34 | 0 | 100% |
| `src\recipecli\factories\__init__.py` | 2 | 0 | 100% |
| `src\recipecli\factories\transformers.py` | 21 | 0 | 100% |
| `src\recipecli\logger.py` | 22 | 16 | 27% |
| `src\recipecli\pipeline\__init__.py` | 2 | 0 | 100% |
| `src\recipecli\pipeline\processor.py` | 17 | 0 | 100% |
| `tests\__init__.py` | 0 | 0 | 100% |
| `tests\test_analyzers.py` | 21 | 0 | 100% |
| `tests\test_decorators.py` | 51 | 1 | 98% |
| `tests\test_edge_cases.py` | 25 | 0 | 100% |
| `tests\test_factories.py` | 27 | 0 | 100% |
| `tests\test_pipeline.py` | 14 | 0 | 100% |
| **TOTAL** | **266** | **17** | **94%** |

## Анализ

- Общее покрытие — **94%**, порог 70% перекрыт.
- Наименьшее покрытие у `src/recipecli/logger.py` — **27%** (16 непокрытых строк). Причина: тесты не вызывают `setup_logging()` напрямую (он используется только в `main.py`), поэтому ветки с `FileHandler`, `StreamHandler`, уровнями DEBUG/INFO и форматированием остаются непокрытыми.
- Остальные модули (`factories`, `decorators`, `analyzers`, `pipeline`) покрыты на 100%.

## Рекомендации

- Добавить тесты для `logger.setup_logging()` (проверка, что создаётся файл, что уровень DEBUG/INFO переключается, что логгер имеет оба handler'а) — это поднимет покрытие `logger.py` до ~90%+ и закроет бонус Б2 (тесты для логирования из ЛР 11).

## Репозиторий

https://github.com/chekhov355/Recipe-cli