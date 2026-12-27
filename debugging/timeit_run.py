"""Профилирование через timeit (ЛР 11, Этап 3)."""
import timeit
from pathlib import Path

from recipecli import CookingPipeline, create_slicer, create_marinator, create_heater

data = Path("data/input.txt").read_text(encoding="utf-8").splitlines()
slicer = create_slicer(2.5)
marinator = create_marinator("соевый соус")
heater = create_heater(180)
pipe = CookingPipeline([slicer, marinator, heater])

print("slicer x1000:", timeit.timeit(lambda: slicer(data), number=1000))
print("marinator x1000:", timeit.timeit(lambda: marinator(data), number=1000))
print("heater x1000:", timeit.timeit(lambda: heater(data), number=1000))
print("pipeline x1000:", timeit.timeit(lambda: pipe.process(data), number=1000))