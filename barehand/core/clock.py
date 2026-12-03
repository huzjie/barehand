"""Time helpers."""
import time


def now():
    return time.time()


def stamps():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())


class Timer(object):
    def __init__(self):
        self._start = time.perf_counter()
        self._marks = []

    def mark(self, label):
        self._marks.append((label, self.elapsed()))

    def elapsed(self):
        return time.perf_counter() - self._start

    def reset(self):
        self._start = time.perf_counter()
        self._marks = []

    @property
    def marks(self):
        return list(self._marks)
