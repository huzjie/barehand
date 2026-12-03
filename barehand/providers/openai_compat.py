"""Any OpenAI-compatible /chat/completions endpoint, stdlib only.

The tool schema is one function, `bash`.  That is the whole point of the
design: a single tool keeps the request small and the choice trivial.
"""
import json
import os
import urllib.error
import urllib.request

from ..core.errors import ProviderError
from ..core.text import estimate_tokens
from ..core.types import Completion, ToolCall, Usage
from .base import Provider
from .retry import with_retry

BASH_TOOL = {
    "type": "function",
    "function": {
        "name": "bash",
        "description": "Run a shell command in the workspace. Set timeout per command.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "timeout": {"type": "integer"},
                "note": {"type": "string"},
            },
            "required": ["command"],
        },
    },
}


class OpenAICompatProvider(Provider):
    name = "openai"

    def __init__(self, base_url=None, api_key=None, model="gpt-6-astra",
                 timeout=60, temperature=0.2, key_env="OPENAI_API_KEY", tools=True):
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL")
                         or "https://api.openai.com/v1").rstrip("/")
        self.api_key = api_key or os.environ.get(key_env, "")
        self.model = model
        self.timeout = int(timeout)
        self.temperature = float(temperature)
        self.use_tools = tools

    def complete(self, request):
        if not self.api_key:
            raise ProviderError("missing api key (env %s)" % "OPENAI_API_KEY")
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": request.context}],
            "temperature": self.temperature,
        }
        if self.use_tools:
            payload["tools"] = [BASH_TOOL]
            payload["tool_choice"] = "auto"
        body = json.dumps(payload).encode("utf-8")

        def call():
            req = urllib.request.Request(self.base_url + "/chat/completions", data=body,
                                        headers={"Content-Type": "application/json",
                                                 "Authorization": "Bearer " + self.api_key})
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))

        try:
            data = with_retry(call, attempts=3)
        except urllib.error.HTTPError as exc:
            raise ProviderError("http %s from provider" % exc.code)
        except Exception as exc:  # noqa: BLE001
            raise ProviderError("provider call failed: %s" % exc)

        return self._parse(data)

    def _parse(self, data):
        choice = (data.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        text = message.get("content") or ""
        calls = []
        for call in message.get("tool_calls") or []:
            fn = call.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except Exception:
                args = {}
            command = args.get("command") or ""
            if command:
                calls.append(ToolCall(command=command, timeout=args.get("timeout"),
                                      note=args.get("note", "")))
        usage = data.get("usage") or {}
        tokens = Usage(prompt_tokens=int(usage.get("prompt_tokens", 0) or 0),
                       completion_tokens=int(usage.get("completion_tokens", 0) or 0),
                       cached_tokens=int(usage.get("cached_tokens", 0) or 0))
        if not tokens.prompt_tokens:
            tokens.prompt_tokens = estimate_tokens(text)
        return Completion(text=text, tool_calls=calls, usage=tokens,
                          finished=choice.get("finish_reason") == "stop" and not calls, raw=data)

    def describe(self):
        return {"name": self.name, "model": self.model, "base_url": self.base_url}
