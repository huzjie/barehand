import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Start the control plane in a thread and call it like any other service."""
import json
import threading
import urllib.request

from barehand.server.http import make_server


def main():
    server = make_server("127.0.0.1", 8791)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen("http://127.0.0.1:8791/health", timeout=10) as resp:
            print("health: %s" % resp.read().decode())
        body = json.dumps({"task": "inventory", "variant": "minimal", "seed": 4}).encode()
        req = urllib.request.Request("http://127.0.0.1:8791/v1/run", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode())
        row = data["row"]
        print("score=%.2f turns=%d cost=$%.6f" % (row["score"], row["turns"], row["cost"]))
        with urllib.request.urlopen("http://127.0.0.1:8791/v1/spec", timeout=10) as resp:
            spec = json.loads(resp.read().decode())
        print("variants: %s" % [v["variant"] for v in spec["variants"]])
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
