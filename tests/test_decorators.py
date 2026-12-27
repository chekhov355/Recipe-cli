import pytest
from recipecli.decorators import log_calls, count_calls, retry


def test_log_calls_returns_result(caplog):
    import logging
    caplog.set_level(logging.DEBUG)

    @log_calls
    def f(x):
        return x * 2

    assert f(3) == 6
    assert "Вызов 'f'" in caplog.text
    assert "Результат 'f': 6" in caplog.text

def test_count_calls_increments():
    @count_calls
    def f():
        return 1

    f()
    f()
    assert f.call_count == 2

def test_count_calls_independent_for_different_functions():
    @count_calls
    def f1():
        return 1

    @count_calls
    def f2():
        return 2

    f1()
    f1()
    f2()
    assert f1.call_count == 2
    assert f2.call_count == 1


def test_retry_succeeds_after_failures():
    calls = {"n": 0}

    @retry(times=3)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 2:
            raise ValueError("fail")
        return "ok"

    assert flaky() == "ok"

def test_retry_raises_after_all_attempts_fail():
    @retry(times=2)
    def always_fail():
        raise ValueError("bad")

    with pytest.raises(ValueError):
        always_fail()

def test_log_calls_preserves_metadata():
    @log_calls
    def my_func():
        """My docstring."""
        return 1

    assert my_func.__name__ == "my_func"
    assert my_func.__doc__ == "My docstring."