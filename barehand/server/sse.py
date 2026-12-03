"""SSE framing helpers."""


def event(name, payload):
    import json
    return "event: %s\ndata: %s\n\n" % (name, json.dumps(payload, ensure_ascii=False, default=str))


def retry(milliseconds=2000):
    return "retry: %d\n\n" % milliseconds


def comment(text=""):
    return ": %s\n\n" % text
