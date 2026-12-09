import asyncio
import inspect
from collections.abc import Callable
from typing import Any


async def run_delay_timer(duration_sec: int, event: Callable[..., Any]) -> Any:
    await asyncio.sleep(duration_sec)

    result = event()

    if inspect.isawaitable(result):
        result = await result

    return result
