import logging
import time
from contextlib import contextmanager

logger = logging.getLogger("unimind.publish")

@contextmanager
def measure(timings, step):
    started = time.perf_counter()
    try:
        yield
    finally:
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        timings[step] = round(timings.get(step, 0) + elapsed, 2)
        logger.info("publish_timing step=%s duration_ms=%s", step, elapsed)

