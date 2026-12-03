"""Lifecycle hooks - how recording, auditing and metrics attach without
touching the loop."""


class HookBus(object):
    def __init__(self):
        self._hooks = {}

    def on(self, event, fn):
        self._hooks.setdefault(event, []).append(fn)
        return fn

    def emit(self, event, **payload):
        out = []
        for fn in self._hooks.get(event, []):
            try:
                out.append(fn(**payload))
            except Exception as exc:  # noqa: BLE001 - hooks must not kill a run
                out.append({"hook_error": str(exc)})
        return out

    def events(self):
        return sorted(self._hooks)

    def count(self, event):
        return len(self._hooks.get(event, []))
