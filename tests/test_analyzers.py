import unittest
from recipecli.analyzers import Recipe
from recipecli.factories import create_slicer, create_heater


class TestRecipe(unittest.TestCase):
    def test_len_and_str(self):
        r = Recipe(["a", "b", "c", "d"])
        self.assertEqual(len(r), 4)
        self.assertIn("a", str(r))

    def test_history(self):
        r = Recipe(["x"])
        r(create_slicer(1.0))
        r(create_heater(100))
        self.assertEqual(len(r.history()), 2)

    def test_ingredients_property(self):
        r = Recipe(["x"])
        r(create_slicer(1.0))
        self.assertEqual(r.ingredients, ["x_sliced_1.0mm"])