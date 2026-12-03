"""A tiny logger: one line per event, optional file sink, no config file."""
import os
import sys
from .clock import stamps

LEVELS = {"debug": 10, "info": 20, "warn": 30, "error": 40, "silent": 100}


class Logger(object):
    def __init__(self, name="barehand", level="info", path=None, echo=True):
        self.name = name
        self.level = LEVELS.get(level, 20)
        self.path = path
        self.echo = echo
        if path:
            parent = os.path.dirname(os.path.abspath(path))
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)

    def _emit(self, level, message):
        if LEVELS.get(level, 20) < self.level:
            return
        line = "%s %-5s %s %s" % (stamps(), level.upper(), self.name, message)
        if self.echo:
            sys.stderr.write(line + "\n")
        if self.path:
            with open(self.path, "a", encoding="utf-8", newline="\n") as handle:
                handle.write(line + "\n")

    def debug(self, message):
        self._emit("debug", message)

    def info(self, message):
        self._emit("info", message)

    def warn(self, message):
        self._emit("warn", message)

    def error(self, message):
        self._emit("error", message)


def get_logger(name="barehand", level="info", path=None, echo=True):
    return Logger(name=name, level=level, path=path, echo=echo)
