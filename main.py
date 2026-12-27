"""CLI-утилита recipe-cli для обработки списка ингредиентов (ЛР 11, вариант Closure_3)."""
import argparse
import sys
from pathlib import Path
from typing import List, Optional

from recipecli import (
    __version__,
    Recipe,
    CookingPipeline,
    setup_logging,
)
from recipecli.factories import (
    create_slicer,
    create_marinator,
    create_heater,
)

DEFAULT_OUTPUT = Path("data/output.txt")
LOG_FILE = Path("data/app.log")


def load_data(path: Path, logger) -> Optional[List[str]]:
    """Читает входной файл (по строке). Возвращает None при ошибке."""
    if not path.exists():
        logger.error("Файл не найден: %s", path)
        return None
    if path.is_dir():
        logger.error("Путь указывает на папку, а не на файл: %s", path)
        return None

    try:
        text = path.read_text(encoding="utf-8")
    except PermissionError:
        logger.error("Нет прав на чтение файла: %s", path)
        return None
    except UnicodeDecodeError:
        logger.error("Файл не в кодировке UTF-8 (битый формат): %s", path)
        return None
    except OSError as e:
        logger.error("Ошибка чтения файла %s: %s", path, e)
        return None

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        logger.warning("Файл пустой: %s", path)
    else:
        logger.info("Загружен файл: %s (%d символов)", path, len(text))
    return lines


def save_data(data: List[str], path: Path, logger) -> bool:
    """Пишет данные в файл. Возвращает True при успехе."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        logger.error("Нет прав на создание директории: %s", path.parent)
        return False

    try:
        path.write_text("\n".join(data) + ("\n" if data else ""), encoding="utf-8")
    except PermissionError:
        logger.error("Нет прав на запись в файл: %s", path)
        return False
    except OSError as e:
        logger.error("Ошибка записи файла %s: %s", path, e)
        return False

    logger.info("Сохранён файл: %s (%d строк)", path, len(data))
    return True


def mode_process(data: List[str], args: argparse.Namespace, logger) -> List[str]:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    operations = []
    if args.thickness is not None:
        operations.append(create_slicer(args.thickness))
    if args.sauce is not None:
        operations.append(create_marinator(args.sauce))
    if args.temperature is not None:
        operations.append(create_heater(args.temperature))

    if not operations:
        logger.warning("Операции не заданы, данные без изменений")
        return data

    for op in operations:
        logger.debug("Применяется операция: %s", op.__name__)

    pipeline = CookingPipeline(operations)
    result = pipeline.process(data, verbose=args.verbose)
    logger.info("После конвейера: %d строк", len(result))
    return result


def mode_analyze(data: List[str], args: argparse.Namespace, logger) -> List[str]:
    """Применяет операции через Recipe, показывает историю и размер."""
    recipe = Recipe(data)

    if args.thickness is not None:
        recipe(create_slicer(args.thickness))
    if args.sauce is not None:
        recipe(create_marinator(args.sauce))
    if args.temperature is not None:
        recipe(create_heater(args.temperature))

    logger.info("%s", recipe)
    logger.info("Количество ингредиентов: %d", len(recipe))
    history = recipe.history()
    logger.info("История операций: %s", history if history else "— (нет операций)")
    return recipe.ingredients


def mode_stats(data: List[str], args: argparse.Namespace, logger) -> List[str]:
    """Выводит сводную статистику по данным."""
    lengths = [len(item) for item in data]
    total_chars = sum(lengths)
    unique = len(set(data))
    longest = max(data, key=len) if data else "—"

    logger.info("Статистика:")
    logger.info("  Всего ингредиентов: %d", len(data))
    logger.info("  Уникальных значений: %d", unique)
    logger.info("  Суммарно символов: %d", total_chars)
    if data:
        logger.info("  Средняя длина строки: %.2f", total_chars / len(data))
    else:
        logger.info("  Средняя длина: —")
    logger.info("  Самый длинный: %s", longest)

    return data


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="recipe-cli",
        description="CLI-утилита для обработки списка ингредиентов (рецептов).",
    )
    parser.add_argument("-i", "--input", required=True, help="Путь к входному файлу (.txt)")
    parser.add_argument("-o", "--output", default=str(DEFAULT_OUTPUT),
                        help=f"Путь к выходному файлу (по умолчанию: {DEFAULT_OUTPUT})")
    parser.add_argument("-m", "--mode", default="process",
                        choices=["process", "analyze", "stats"],
                        help="Режим работы (по умолчанию: process)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Подробный вывод шагов обработки")
    parser.add_argument("--thickness", type=float, default=None,
                        help="Толщина нарезки в мм (создаёт операцию create_slicer)")
    parser.add_argument("--sauce", type=str, default=None,
                        help="Название соуса для маринования (create_marinator)")
    parser.add_argument("--temperature", type=int, default=None,
                        help="Температура нагрева в °C (create_heater)")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    logger = setup_logging(LOG_FILE, verbose=args.verbose)

    logger.info("=== Запуск recipe-cli v%s ===", __version__)
    logger.debug("Аргументы: %s", vars(args))

    input_path = Path(args.input)
    output_path = Path(args.output)

    data = load_data(input_path, logger)
    if data is None:
        return 1

    if args.mode == "process":
        result = mode_process(data, args, logger)
        if not save_data(result, output_path, logger):
            logger.error("Не удалось сохранить результат")
            return 2
        logger.info("Готово: %s", output_path)
    elif args.mode == "analyze":
        result = mode_analyze(data, args, logger)
        if not save_data(result, output_path, logger):
            return 2
    elif args.mode == "stats":
        mode_stats(data, args, logger)

    logger.info("=== Завершение ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())