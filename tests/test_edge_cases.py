import pytest
from recipecli.factories import create_slicer, create_marinator
from recipecli.analyzers import Recipe
from recipecli.decorators import retry


def test_empty_input_returns_empty():
    assert create_slicer(2.0)([]) == []


def test_single_element_input():
    assert create_slicer(2.0)(["a"]) == ["a_sliced_2.0mm"]


def test_all_elements_pass_filter():
    ingredients = ["a", "b"]
    result = create_marinator("соус")(ingredients)
    assert len(result) == 2


def test_none_pass_filter():
    assert create_marinator("соус")([]) == []


def test_recipe_call_empty_operation_list():
    r = Recipe([])
    r(create_slicer(2.0))
    assert len(r) == 0
    assert r.history() == ["slicer"]


def test_retry_invalid_times_raises():
    @retry(times=1)
    def always_fail():
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        always_fail()