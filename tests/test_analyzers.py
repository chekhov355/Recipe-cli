import pytest
from recipecli.analyzers import Recipe
from recipecli.factories import create_slicer, create_heater

@pytest.fixture
def recipe():
    return Recipe(["помидор", "сыр", "огурец", "хлеб"])

def test_len_returns_count(recipe):
    assert len(recipe) == 4

def test_call_applies_operation_and_updates_history(recipe):
    recipe(create_slicer(2.0))
    assert recipe.history() == ["slicer"]
    assert recipe.ingredients[0] == "помидор_sliced_2.0mm"

def test_str_returns_readable_preview(recipe):
    text = str(recipe)
    assert "Recipe" in text
    assert "помидор" in text
    assert "4 ингредиентов" in text

def test_history_accumulates(recipe):
    recipe(create_slicer(2.0))
    recipe(create_heater(180))
    assert recipe.history() == ["slicer", "heater"]