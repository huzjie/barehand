"""Exception hierarchy.  All runtime errors carry a stable machine code."""


class BarehandError(Exception):
    code = "barehand.error"

    def __init__(self, message, **detail):
        super().__init__(message)
        self.message = message
        self.detail = detail

    def as_dict(self):
        return {"code": self.code, "message": self.message, "detail": self.detail}


class ConfigError(BarehandError):
    code = "config.invalid"


class YamlError(ConfigError):
    code = "config.yaml"


class PolicyError(BarehandError):
    code = "sandbox.policy"


class CommandBlocked(PolicyError):
    code = "sandbox.blocked"


class PathDenied(PolicyError):
    code = "sandbox.path_denied"


class SecretDenied(PolicyError):
    code = "sandbox.secret_denied"


class ToolTimeout(BarehandError):
    code = "tool.timeout"


class BudgetExceeded(BarehandError):
    code = "meter.budget"


class ProviderError(BarehandError):
    code = "provider.error"


class HistoryError(BarehandError):
    code = "history.error"


class ReplayError(BarehandError):
    code = "replay.error"
