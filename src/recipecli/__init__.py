"""recipecli - Кулинарный конвеер."""
__version__ = "1.0.0"

from .analyzers import Recipe
from .pipeline import CookingPipeline
from .factories import (
    create_slicer,
    create_marinator,
    create_heater,
    create_pipeline,
)
from .decorators import log_calls, count_calls, retry
from .logger import setup_logging, get_logger

__all__ = [
    "Recipe",
    "CookingPipeline",
    "create_slicer",
    "create_marinator",
    "create_heater",
    "create_pipeline",
    "log_calls",
    "count_calls",
    "retry",
    "setup_logging",
    "get_logger"
    "__version__",
]
