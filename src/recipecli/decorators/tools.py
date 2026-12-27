"""Декораторы: логирование вызовов, счётчик вызовов, повтор при ошибке."""

from ..logger import get_logger
logger = get_logger("recipecli.decorators")

import functools
from typing import Any, Callable
Func = Callable[..., Any]

def log_calls(func: Func) -> Func:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов '%s' args=%s kwargs=%s", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("Результат '%s': %s", func.__name__, result)
        return result
    return wrapper

def count_calls(func: Func) -> Func:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable[[Func], Func]:
    def decorator(func: Func) -> Func:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: BaseException | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    last_exception = error
                    logger.warning("Попытка %d/%d не удалась: %s", attempt, times, error)
            raise last_exception
        return wrapper
    return decorator