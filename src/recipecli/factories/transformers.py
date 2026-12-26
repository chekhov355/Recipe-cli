"""Фабрики операций над списком ингредиентов и сборщик конвейера."""
from typing import Callable
Operation = Callable[[list[str]], list[str]]

def create_slicer(thickness: float) -> Operation:
    def slicer(ingredients: list[str]) -> list[str]:
        return [f"{ingredient}_sliced_{thickness}mm" for ingredient in ingredients]
    return slicer

def create_marinator(sauce: str) -> Operation:
    def marinator(ingredients: list[str]) -> list[str]:
        return [f"{ingredient}_in_{sauce}" for ingredient in ingredients]
    return marinator

def create_heater(temperature: float) -> Operation:
    def heater(ingredients: list[str]) -> list[str]:
        return [f"{ingredient}_heated_{temperature}C" for ingredient in ingredients]
    return heater

def create_pipeline(operations: list[Operation]) -> Operation:
    def pipeline(ingredients: list[str]) -> list[str]:
        result = list(ingredients)
        for operation in operations:
            result = operation(result)
        return result
    return pipeline