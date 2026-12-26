import unittest
from recipecli.decorators import count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def f():
            return 1
        f(); f(); f()
        self.assertEqual(f.call_count, 3)

    def test_retry_success(self):
        calls = {"n": 0}

        @retry(times=3)
        def flaky():
            calls["n"] += 1
            if calls["n"] < 2:
                raise ValueError("fail")
            return "ok"

        self.assertEqual(flaky(), "ok")

    def test_retry_exhausted(self):
        @retry(times=2)
        def always_fail():
            raise ValueError("bad")
        with self.assertRaises(ValueError):
            always_fail()