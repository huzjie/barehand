"""Smallest possible provider: one command, then done.  For smoke tests."""
from ..core.text import estimate_tokens
from ..core.types import Completion, ToolCall, Usage
from .base import Provider


class EchoProvider(Provider):
    name = "echo"

    def __init__(self, command="echo hello", done_text="<<DONE>> echoed"):
        self.command = command
        self.done_text = done_text

    def complete(self, request):
        index = max(0, request.turn_index - 1)
        if index == 0:
            text = "RUN: " + self.command
            usage = Usage(max(1, request.context_tokens), estimate_tokens(text))
            return Completion(text=text, tool_calls=[ToolCall(command=self.command, timeout=5)], usage=usage)
        usage = Usage(max(1, request.context_tokens), estimate_tokens(self.done_text))
        return Completion(text=self.done_text, usage=usage, finished=True)
