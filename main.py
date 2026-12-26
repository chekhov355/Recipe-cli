"""CLI-утилита recipe-cli для обработки списка ингредиентов (ЛР 10, вариант Closure_3)."""
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from recipecli import (
    __version__,
    Recipe,
    CookingPipeline
)
from recipecli.factories import (
    create_slicer,
    create_marinator,
    create_heater,
)

DEFAULT_OUTPUT = Path("data/output.txt")
LOG_FILE = Path("data/app.log")


# ---------- Логирование ----------
def write_log(level: str, message: str) -> None:
    """Пишет строку в журнал data/app.log с временной меткой."""
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [{level}] {message}\n")
    except OSError:
        pass  # если лог не пишется — не валим программу


# ---------- Файловый ввод-вывод ----------
def load_data(path: Path) -> Optional[List[str]]:
    """Читает входной файл (по строке). Возвращает None при ошибке."""
    if not path.exists():
        print(f"Ошибка: файл не найден: {path}")
        write_log("ERROR", f"Файл не найден: {path}")
        return None
    if path.is_dir():
        print(f"Ошибка: путь указывает на папку, а не на файл: {path}")
        write_log("ERROR", f"Путь — папка: {path}")
        return None

    try:
        text = path.read_text(encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла: {path}")
        write_log("ERROR", f"Нет прав на чтение: {path}")
        return None
    except OSError as e:
        print(f"Ошибка чтения файла {path}: {e}")
        write_log("ERROR", f"Ошибка чтения {path}: {e}")
        return None

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        print(f"Предупреждение: файл пустой: {path}")
        write_log("WARNING", f"Пустой файл: {path}")
    else:
        write_log("INFO", f"Загружен файл: {path} ({len(text)} символов)")
    return lines


def save_data(data: List[str], path: Path) -> bool:
    """Пишет данные в файл. Возвращает True при успехе."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        print(f"Ошибка: нет прав на создание директории: {path.parent}")
        write_log("ERROR", f"Нет прав на создание директории: {path.parent}")
        return False

    try:
        path.write_text("\n".join(data) + ("\n" if data else ""), encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на запись в файл: {path}")
        write_log("ERROR", f"Нет прав на запись: {path}")
        return False
    except OSError as e:
        print(f"Ошибка записи файла {path}: {e}")
        write_log("ERROR", f"Ошибка записи {path}: {e}")
        return False

    write_log("INFO", f"Сохранён файл: {path} ({len(data)} строк)")
    return True


# ---------- Режимы ----------
def mode_process(data: List[str], args: argparse.Namespace) -> List[str]:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    operations = []
    if args.thickness is not None:
        operations.append(create_slicer(args.thickness))
    if args.sauce is not None:
        operations.append(create_marinator(args.sauce))
    if args.temperature is not None:
        operations.append(create_heater(args.temperature))

    if not operations:
        print("Фильтры не заданы — возвращаю исходные данные")
        write_log("WARNING", "Операции не заданы, данные без изменений")
        return data

    for op in operations:
        write_log("INFO", f"Применяется операция: {op.__name__}")

    pipeline = CookingPipeline(operations)
    result = pipeline.process(data, verbose=args.verbose)
    write_log("INFO", f"После конвейера: {len(result)} строк")
    return result


def mode_analyze(data: List[str], args: argparse.Namespace) -> List[str]:
    """Применяет операции через Recipe, показывает историю и размер."""
    recipe = Recipe(data)

    if args.thickness is not None:
        recipe(create_slicer(args.thickness))
    if args.sauce is not None:
        recipe(create_marinator(args.sauce))
    if args.temperature is not None:
        recipe(create_heater(args.temperature))

    print(f"{recipe}")
    print(f"Количество ингредиентов: {len(recipe)}")
    history = recipe.history()
    print(f"История операций: {history if history else '— (нет операций)'}")
    write_log("INFO", f"Анализ: {len(recipe)} ингредиентов, история={history}")
    return recipe.ingredients


def mode_stats(data: List[str], args: argparse.Namespace) -> List[str]:
    """Выводит сводную статистику по данным."""
    lengths = [len(item) for item in data]
    total_chars = sum(lengths)
    unique = len(set(data))
    longest = max(data, key=len) if data else "—"

    print("Статистика:")
    print(f"  Всего ингредиентов: {len(data)}")
    print(f"  Уникальных значений: {unique}")
    print(f"  Суммарно символов: {total_chars}")
    if data:
        print(f"  Средняя длина строки: {total_chars / len(data):.2f}")
    else:
        print("  Средняя длина: —")
    print(f"  Самый длинный: {longest}")
    write_log("INFO", f"Статистика: {len(data)} строк, {unique} уникальных")

    return data


# ---------- argparse ----------
def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="recipe-cli",
        description="CLI-утилита для обработки списка ингредиентов (рецептов).",
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="Путь к входному файлу (.txt)"
    )
    parser.add_argument(
        "-o", "--output", default=str(DEFAULT_OUTPUT),
        help=f"Путь к выходному файлу (по умолчанию: {DEFAULT_OUTPUT})"
    )
    parser.add_argument(
        "-m", "--mode", default="process",
        choices=["process", "analyze", "stats"],
        help="Режим работы (по умолчанию: process)"
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Подробный вывод шагов обработки"
    )

    # Специфичные аргументы (из фабрик ЛР 8)
    parser.add_argument(
        "--thickness", type=float, default=None,
        help="Толщина нарезки в мм (создаёт операцию create_slicer)"
    )
    parser.add_argument(
        "--sauce", type=str, default=None,
        help="Название соуса для маринования (create_marinator)"
    )
    parser.add_argument(
        "--temperature", type=int, default=None,
        help="Температура нагрева в °C (create_heater)"
    )

    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    write_log("INFO", f"=== Запуск recipe-cli v{__version__} ===")
    write_log("INFO", f"Аргументы: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    data = load_data(input_path)
    if data is None:
        return 1

    if args.mode == "process":
        result = mode_process(data, args)
        ok = save_data(result, output_path)
        if not ok:
            write_log("ERROR", "Не удалось сохранить результат")
            return 2
        print(f"Готово: {output_path}")

    elif args.mode == "analyze":
        result = mode_analyze(data, args)
        ok = save_data(result, output_path)
        if not ok:
            return 2

    elif args.mode == "stats":
        mode_stats(data, args)

    write_log("INFO", "=== Завершение ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())