"""The sandbox policy object: one place where refusal is decided."""
from dataclasses import dataclass, field
from typing import List

from ..core.errors import CommandBlocked
from . import denylist, pathguard, secrets


@dataclass
class SandboxPolicy:
    workspace: str = "."
    allow_write: List[str] = field(default_factory=list)
    deny_read: List[str] = field(default_factory=list)
    deny_network: bool = True
    extra_patterns: List[str] = field(default_factory=list)
    scrub_env: List[str] = field(default_factory=list)
    allow_sudo: bool = False

    def __post_init__(self):
        if self.allow_write and self.workspace not in self.allow_write:
            self.allow_write = list(self.allow_write) + [self.workspace]
        self._extra = denylist.compile_extra(self.extra_patterns)

    def check_command(self, command):
        label = denylist.match(command, self._extra)
        if label:
            raise CommandBlocked("denied by sandbox: %s" % label, pattern=label)
        if self.deny_network:
            hit = denylist.network_hit(command)
            if hit:
                raise CommandBlocked("network access denied by sandbox (matched %r)" % hit,
                                     pattern=hit)
        if not self.allow_sudo and _mentions_sudo(command):
            raise CommandBlocked("privilege escalation denied")
        return True

    def check_write(self, path):
        return pathguard.check_write(path, self.allow_write)

    def check_read(self, path):
        hit = pathguard.denied_read(path, self.deny_read)
        if hit:
            from ..core.errors import SecretDenied
            raise SecretDenied("read denied for secret pattern %r" % hit, path=path)
        return True

    def scrub(self, env):
        return secrets.scrub_env(env, self.scrub_env)

    def to_dict(self):
        return {
            "workspace": self.workspace,
            "allow_write": list(self.allow_write),
            "deny_read": list(self.deny_read),
            "deny_network": self.deny_network,
            "extra_patterns": list(self.extra_patterns),
            "scrub_env": list(self.scrub_env),
        }


def _mentions_sudo(command):
    import re
    return re.search(r"(^|[\s;&|])sudo\s", command or "") is not None


def from_config(config, workspace=None):
    sandbox = (config or {}).get("sandbox", {})
    ws = workspace or ((config or {}).get("run", {}) or {}).get("workspace", ".")
    allow = []
    for entry in sandbox.get("allow_write", ["."]) or ["."]:
        allow.append(entry if entry not in (".", "") else ws)
    return SandboxPolicy(
        workspace=ws,
        allow_write=allow,
        deny_read=list(sandbox.get("deny_read", []) or []),
        deny_network=bool(sandbox.get("deny_network", True)),
        extra_patterns=list(sandbox.get("deny_patterns", []) or []),
        scrub_env=list(sandbox.get("scrub_env", []) or []),
    )
