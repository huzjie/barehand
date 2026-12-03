"""Build the provider named in the config."""
from ..core.errors import ConfigError
from .echo import EchoProvider
from .mock import MockProvider
from .openai_compat import OpenAICompatProvider
from .scripted import ScriptedProvider


def build_provider(config, plan=None):
    run = (config or {}).get("run", {})
    provider = (config or {}).get("provider", {})
    name = (run.get("provider") or "mock").lower()
    if name == "mock":
        return MockProvider(skill=provider.get("mock_skill", 0.92), seed=run.get("seed", 7))
    if name == "scripted":
        if not plan:
            raise ConfigError("scripted provider requires a plan")
        return ScriptedProvider(plan)
    if name in ("openai", "openai-compatible", "compat"):
        return OpenAICompatProvider(
            base_url=provider.get("base_url"),
            model=run.get("model", "gpt-6-astra"),
            timeout=provider.get("timeout", 60),
            key_env=provider.get("api_key_env", "OPENAI_API_KEY"),
        )
    if name == "echo":
        return EchoProvider()
    raise ConfigError("unknown provider: %s" % name)


def available():
    return ["mock", "scripted", "openai", "echo"]
