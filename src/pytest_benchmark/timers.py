"""
..
  PYTEST_DONT_REWRITE
"""

from __future__ import annotations

from collections.abc import Callable
from time import time as timeout_timer

try:
    from __pypy__.time import CLOCK_MONOTONIC  # type: ignore
    from __pypy__.time import clock_gettime  # type: ignore

    def monotonic() -> float:
        return clock_gettime(CLOCK_MONOTONIC)  # type: ignore

    default_timer = monotonic

except ImportError:
    from timeit import default_timer

    default_timer = default_timer


def compute_timer_precision(timer: Callable[[], float]) -> float:
    precision = None
    points = 0
    timeout = timeout_timer() + 1.0
    previous = timer()

    # Initialize t2 to prevent unbound access type warning
    t2 = 0.0

    # Stop as soon as we have enough data points or the timeout expires.
    while timeout_timer() < timeout and points < 100:
        for _ in range(10):
            t1 = timer()
            t2 = timer()
            dt = t2 - t1
            if 0 < dt:
                break
        else:
            dt = t2 - previous
            if dt <= 0.0:
                continue
        if precision is not None:
            precision = min(precision, dt)
        else:
            precision = dt
        points += 1
        previous = timer()
    assert precision is not None
    return precision
