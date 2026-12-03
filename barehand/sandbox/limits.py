"""Resource limits: the parts a shell cannot enforce on itself."""
from dataclasses import dataclass


@dataclass
class Limits:
    max_output_bytes: int = 2000000
    max_command_chars: int = 8000
    max_timeout: int = 600
    max_wall: float = 900.0

    def clip_output(self, data):
        if isinstance(data, str):
            data = data.encode("utf-8", "replace")
        if len(data) <= self.max_output_bytes:
            return data
        return data[: self.max_output_bytes]


def from_config(config):
    sandbox = (config or {}).get("sandbox", {})
    run = (config or {}).get("run", {})
    tools = (config or {}).get("tools", {})
    return Limits(
        max_output_bytes=int(sandbox.get("max_output_bytes", 2000000)),
        max_command_chars=8000,
        max_timeout=int(tools.get("max_timeout", 600)),
        max_wall=float(run.get("max_wall", 900.0)),
    )
