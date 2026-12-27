import pytest
from recipecli.factories import (
    create_slicer, create_marinator, create_heater, create_pipeline,
)

@pytest.fixture
def ingredients():
    return ["курица", "лук", "морковь"]

@pytest.mark.parametrize("thickness, expected", [
    (2.0, "морковь_sliced_2.0mm"),
    (5.0, "морковь_sliced_5.0mm"),
])
def test_slicer_appends_thickness(thickness, expected):
    assert create_slicer(thickness)(["морковь"]) == [expected]

def test_slicer_empty_input_returns_empty():
    assert create_slicer(2.0)([]) == []

def test_marinator_marinates_all_ingredients(ingredients):
    result = create_marinator("соевый")(ingredients)
    assert all("_in_соевый" in item for item in result)
    assert len(result) == 3

def test_heater_uses_celsius(ingredients):
    result = create_heater(180)(ingredients)
    assert result[0] == "курица_heated_180C"

def test_factories_are_independent():
    f1 = create_slicer(1.0)
    f2 = create_slicer(2.0)
    assert f1(["a"]) == ["a_sliced_1.0mm"]
    assert f2(["a"]) == ["a_sliced_2.0mm"]

def test_pipeline_applies_operations_in_order():
    pipe = create_pipeline([
        create_slicer(2.0),
        create_marinator("соевый"),
        create_heater(180),
    ])
    assert pipe(["морковь"]) == [
        "морковь_sliced_2.0mm_in_соевый_heated_180C"
    ]

def test_pipeline_empty_operations_returns_input():
    assert create_pipeline([])(["a", "b"]) == ["a", "b"]