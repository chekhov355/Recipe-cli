"""Профилирование проекта recipe-cli через cProfile (ЛР 11, Этап 3)."""
import cProfile
import pstats
from io import StringIO
from pathlib import Path

from recipecli import CookingPipeline, create_slicer, create_marinator, create_heater


def main():
    data = Path("data/input.txt").read_text(encoding="utf-8").splitlines()
    pipeline = CookingPipeline([
        create_slicer(2.5),
        create_marinator("соевый соус"),
        create_heater(180),
    ])

    pr = cProfile.Profile()
    pr.enable()
    for _ in range(1000):
        pipeline.process(data)
    pr.disable()

    s = StringIO()
    pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(20)
    print(s.getvalue())


if __name__ == "__main__":
    main()