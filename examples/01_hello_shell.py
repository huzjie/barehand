import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""The whole runtime in fifteen lines: one shell, one command, one result."""
from barehand.agent.session import Session
from barehand.config.loader import load_config
from barehand.providers.echo import EchoProvider


def main():
    config = load_config()
    config["run"]["show_meter"] = False
    session = Session(task="say hello", config=config, workspace=".",
                      provider=EchoProvider(command="echo hello from barehand"),
                      show_meter=True, run_dir=os.path.join("runs", "example-01"))
    result = session.run(task_spec={"goal": "say hello", "steps": [], "evidence": "hello echoed"})
    print("\nturns=%d stop=%s cost=$%.6f" % (len(result.turns), result.stop, result.cost))
    print("transcript: %s" % os.path.join(session.out_dir, "transcript.md"))


if __name__ == "__main__":
    main()
