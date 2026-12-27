import pytest
from recipecli.pipeline import CookingPipeline
from recipecli.factories import create_heater, create_slicer

@pytest.fixture
def pipeline():
    return CookingPipeline([create_slicer(2.0), create_heater(180)])

def test_process_applies_operations_in_order(pipeline):
    result = pipeline.process(["морковь"])
    assert result == ["морковь_sliced_2.0mm_heated_180C"]

def test_len_returns_operations_count(pipeline):
    assert len(pipeline) == 2

def test_iter_allows_iteration(pipeline):
    names = [op.__name__ for op in pipeline]
    assert len(names) == 2