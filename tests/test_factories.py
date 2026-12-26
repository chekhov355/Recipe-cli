import unittest
from recipecli.factories import (
    create_slicer, create_marinator, create_heater, create_pipeline,
)


class TestFactories(unittest.TestCase):
    def test_slicer(self):
        f = create_slicer(2.5)
        self.assertEqual(f(["Помидор"]), ["Помидор_sliced_2.5mm"])

    def test_slicer_empty(self):
        self.assertEqual(create_slicer(2.5)([]), [])

    def test_marinator(self):
        f = create_marinator("соя")
        self.assertEqual(f(["Сыр"]), ["Сыр_in_соя"])

    def test_heater(self):
        f = create_heater(180)
        self.assertEqual(f(["Хлеб"]), ["Хлеб_heated_180C"])

    def test_pipeline_order(self):
        pipe = create_pipeline([create_slicer(1.0), create_heater(100)])
        self.assertEqual(pipe(["A"]), ["A_sliced_1.0mm_heated_100C"])