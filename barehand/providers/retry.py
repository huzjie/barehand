"""Exponential backoff for a real endpoint; a no-op for the mock."""
import time


def with_retry(fn, attempts=4, base=0.5, on_error=None):
    last = None
    for index in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - provider errors are heterogeneous
            last = exc
            if on_error:
                on_error(exc, index)
            if index == attempts - 1:
                break
            time.sleep(base * (2 ** index))
    raise last


def is_transient(exc):
    text = str(exc).lower()
    markers = ("timeout", "connection", "reset", "429", "502", "503", "504", "temporar")
    return any(m in text for m in markers)
