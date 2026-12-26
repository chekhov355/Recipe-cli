import unittest
from recipecli.pipeline import CookingPipeline
from recipecli.factories import create_slicer


class TestPipeline(unittest.TestCase):
    def test_process(self):
        p = CookingPipeline([create_slicer(2.0)])
        self.assertEqual(p.process(["a"]), ["a_sliced_2.0mm"])

    def test_len_and_iter(self):
        p = CookingPipeline([create_slicer(1.0), create_slicer(2.0)])
        self.assertEqual(len(p), 2)
        self.assertEqual(len(list(p)), 2)

    def test_verbose_flag(self):
        p = CookingPipeline([create_slicer(1.0)])
        self.assertEqual(p.process(["a"], verbose=False), ["a_sliced_1.0mm"])