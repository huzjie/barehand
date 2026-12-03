"""Read-only view over the harness policy, so the loop never invents defaults."""


class PolicyView(object):
    def __init__(self, spec):
        self.spec = dict(spec or {})

    def get(self, key, default=None):
        return self.spec.get(key, default)

    @property
    def single_tool(self):
        return self.spec.get("tools_mode") == "single"

    @property
    def model_timeouts(self):
        return self.spec.get("timeout_regime") == "model"

    @property
    def editable(self):
        return bool(self.spec.get("editable_history"))

    @property
    def meters(self):
        return bool(self.spec.get("meter"))

    def describe(self):
        return "tools=%s prompt=%sw timeout=%s history=%s meter=%s" % (
            self.spec.get("tools_mode"), self.spec.get("prompt_words"),
            self.spec.get("timeout_regime"),
            "editable" if self.editable else self.spec.get("compaction"),
            "on" if self.meters else "off")
