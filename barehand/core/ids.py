"""Deterministic-ish identifiers."""
import hashlib
import os
import time

_ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


def short_hash(value, length=8):
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()[:length]


def run_id(prefix="run", when=None):
    stamp = time.strftime("%Y%m%dT%H%M%S", time.localtime(when))
    return "%s-%s-%s" % (prefix, stamp, os.getpid() % 10000)


def slug(text, limit=48):
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")[:limit] or "task"


def base36(number, width=4):
    if number == 0:
        return "0".rjust(width, "0")
    digits = []
    while number:
        number, rem = divmod(number, 36)
        digits.append(_ALPHABET[rem])
    return "".join(reversed(digits)).rjust(width, "0")
