"""Stable hashing: same seed, same decision, no RNG state to leak.

Every stochastic-looking decision in the runtime (a simulated model picking a
strategy, a fault injection firing) is derived from fnv1a(seed:key).  That is
what makes `replay` able to reproduce a trajectory exactly.
"""

_MASK = 0xFFFFFFFF


def fnv1a(value, seed=0x811C9DC5):
    if isinstance(value, str):
        value = value.encode("utf-8")
    h = seed & _MASK
    for byte in value:
        h ^= byte
        h = (h * 0x01000193) & _MASK
    return h


def mix(h):
    """splitmix-style finaliser.

    FNV-1a alone diffuses poorly in the low bytes: keys that differ only in a
    trailing index produce nearly identical outputs, which silently correlates
    decisions across steps.  Mix before use.
    """
    h ^= h >> 16
    h = (h * 0x7FEB352D) & _MASK
    h ^= h >> 15
    h = (h * 0x846CA68B) & _MASK
    h ^= h >> 16
    return h


def roll01(*parts):
    """Map any tuple of parts to a float in [0, 1), with good avalanche."""
    key = ":".join(str(p) for p in parts)
    return mix(fnv1a(key)) / float(_MASK + 1)


def pick(seq, *parts):
    if not seq:
        return None
    return seq[int(roll01(*parts) * len(seq)) % len(seq)]


def digest(obj):
    import json
    if not isinstance(obj, (str, bytes)):
        obj = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    return fnv1a(obj)


def digest_hex(obj, length=16):
    """Stable hex digest for transcripts and snapshots."""
    import hashlib
    import json
    if not isinstance(obj, (str, bytes)):
        obj = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    if isinstance(obj, str):
        obj = obj.encode("utf-8")
    return hashlib.sha256(obj).hexdigest()[:length]
