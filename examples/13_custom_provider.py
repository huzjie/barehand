import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Write a provider: list the workspace, then finish."""
from barehand.core.text import estimate_tokens
from barehand.core.types import Completion, ToolCall, Usage
from barehand.providers.base import Provider, Request
from barehand.agent.session import Session
from barehand.config.loader import load_config


class ListThenDone(Provider):
    name = "list-then-done"

    def complete(self, request):
        if request.turn_index == 1:
            text = "Let me see what is here.\n\nRUN: ls -la"
            usage = Usage(request.context_tokens, estimate_tokens(text))
            return Completion(text=text, tool_calls=[ToolCall(command="ls -la", timeout=5)],
                              usage=usage)
        text = "The workspace is listed.\n\n<<DONE>> ls exited 0"
        return Completion(text=text, usage=Usage(request.context_tokens, estimate_tokens(text)),
                          finished=True)


def main():
    config = load_config()
    session = Session(task="list the workspace", config=config, workspace=".",
                      provider=ListThenDone(), show_meter=True,
                      run_dir=os.path.join("runs", "example-13"))
    result = session.run(task_spec={"goal": "list the workspace", "steps": [],
                                   "evidence": "ls output present"})
    print("\nstop=%s turns=%d" % (result.stop, len(result.turns)))


if __name__ == "__main__":
    main()
