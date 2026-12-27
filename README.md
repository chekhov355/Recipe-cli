# recipe-cli

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Tests](https://img.shields.io/badge/tests-14%20passed-brightgreen)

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

Уровни: `INFO`, `WARNING`, `ERROR`. Логируются запуск с версией, аргументы, загрузка данных, применённые операции, сохранение и завершение.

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

## Репозиторий

<<<<<<< HEAD
https://github.com/chekhov355/Recipe-cli
=======
https://github.com/chekhov355/Recipe-cli
>>>>>>> c26cd6a... abc
