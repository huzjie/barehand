"""ThreadingHTTPServer with six routes.  No framework, no dependencies.

Routes
  GET  /                 dashboard (single file, no build step)
  GET  /health           liveness
  GET  /v1/spec          variants, penalties, prompt stats
  GET  /v1/runs/<id>     one run's result.json
  POST /v1/run           run a task now, return the scored row
  GET  /metrics          aggregate from the ledger
  GET  /v1/stream?task=  server-sent events for one run
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from ..version import __version__, CODENAME
from ..config.loader import load_config
from ..core import jsonx
from ..eval import runner as eval_runner
from ..eval import tasks as task_mod
from ..eval.compare import aggregate
from ..harness.variants import build_policy, compare_table, names as variant_names
from ..harness.penalty import compute as compute_penalty
from ..prompt.runtime_prompt import build_runtime_prompt, prompt_stats
from ..prompt.evaluator import audit_prompt
from ..web.assets import INDEX_HTML


def spec_payload(config=None):
    prompt = build_runtime_prompt(".", ".barehand/history")
    rows = []
    for row in compare_table():
        penalty = compute_penalty(tool_count=row["tools"], prompt_words=row["prompt_words"],
                                  fixed_timeout=row["timeout"] == "fixed",
                                  compaction=row["compaction"] == "threshold")
        row["penalty"] = penalty["total"]
        row["penalty_terms"] = penalty["terms"]
        rows.append(row)
    return {
        "version": __version__,
        "codename": CODENAME,
        "prompt": dict(prompt_stats(prompt), audit=audit_prompt(prompt)),
        "variants": rows,
        "tasks": task_mod.names(),
        "providers": ["mock", "scripted", "openai", "echo"],
    }


def run_payload(body, config=None):
    task_name = body.get("task") or "triage"
    variant = body.get("variant") or "minimal"
    seed = int(body.get("seed") or 1)
    task = task_mod.by_name(task_name)
    policy = build_policy(variant, config)
    row = eval_runner.run_task(task, policy, seed=seed, config=config, keep=False)
    return {"ok": True, "row": row}


class Handler(BaseHTTPRequestHandler):
    server_version = "barehand/" + __version__
    config = None
    ledger_path = None

    def log_message(self, fmt, *args):
        return

    def _send(self, status, payload, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(
            payload, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status, message):
        self._send(status, {"ok": False, "error": message})

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path in ("/", "/index.html"):
            return self._send(200, INDEX_HTML.encode("utf-8"), "text/html")
        if path == "/health":
            return self._send(200, {"ok": True, "version": __version__})
        if path == "/v1/spec":
            return self._send(200, spec_payload(self.config))
        if path == "/metrics":
            rows = jsonx.read_lines(self.ledger_path) if self.ledger_path else []
            return self._send(200, {"ok": True, "runs": len(rows),
                                    "by_variant": _ledger_agg(rows)})
        if path.startswith("/v1/runs/"):
            run_id = path.rsplit("/", 1)[-1]
            return self._run(run_id)
        if path == "/v1/stream":
            return self._stream(parse_qs(parsed.query))
        return self._error(404, "no route for %s" % path)

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            return self._error(400, "body must be json")
        if parsed.path == "/v1/run":
            try:
                return self._send(200, run_payload(body, self.config))
            except KeyError as exc:
                return self._error(400, "unknown task or variant: %s" % exc)
            except Exception as exc:  # noqa: BLE001
                return self._error(500, str(exc))
        return self._error(404, "no route for %s" % parsed.path)

    def _run(self, run_id):
        base = os.path.join((self.config or {}).get("run", {}).get("out_dir", "runs"))
        candidate = os.path.join(base, run_id, "result.json")
        if not os.path.exists(candidate):
            return self._error(404, "run not found: %s" % run_id)
        return self._send(200, jsonx.read(candidate, {}))

    def _stream(self, query):
        task = (query.get("task") or ["triage"])[0]
        variant = (query.get("variant") or ["minimal"])[0]
        seed = int((query.get("seed") or ["1"])[0])
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            row = run_payload({"task": task, "variant": variant, "seed": seed}, self.config)
            for chunk in _sse_events(row["row"]):
                self.wfile.write(chunk.encode("utf-8"))
                self.wfile.flush()
        except Exception as exc:  # noqa: BLE001
            self.wfile.write(("event: error\ndata: %s\n\n" % exc).encode("utf-8"))


def _sse_events(row):
    yield "event: start\ndata: %s\n\n" % json.dumps(
        {"task": row["task"], "variant": row["variant"]}, ensure_ascii=False)
    for check in row.get("checks", []):
        yield "event: check\ndata: %s\n\n" % json.dumps(check, ensure_ascii=False)
    yield "event: done\ndata: %s\n\n" % json.dumps(
        {"score": row["score"], "cost": row["cost"], "turns": row["turns"]}, ensure_ascii=False)


def _ledger_agg(rows):
    buckets = {}
    for row in rows:
        bucket = buckets.setdefault(row.get("variant", "?"),
                                    {"runs": 0, "cost": 0.0, "score": 0.0})
        bucket["runs"] += 1
        bucket["cost"] += row.get("cost", 0.0)
        bucket["score"] += row.get("score", 0.0) or 0.0
    for bucket in buckets.values():
        n = max(1, bucket["runs"])
        bucket["mean_cost"] = round(bucket["cost"] / n, 6)
        bucket["mean_score"] = round(bucket["score"] / n, 4)
    return buckets


def make_server(host="127.0.0.1", port=8787, config=None):
    config = config or load_config()
    handler = type("BoundHandler", (Handler,), {
        "config": config,
        "ledger_path": os.path.join(config.get("run", {}).get("out_dir", "runs"), "ledger.jsonl"),
    })
    return ThreadingHTTPServer((host, port), handler)


def serve(host="127.0.0.1", port=8787, config=None):
    server = make_server(host, port, config)
    print("barehand control plane on http://%s:%d" % (host, port))
    print("  GET  /            dashboard")
    print("  GET  /v1/spec     variants + prompt audit")
    print("  POST /v1/run      {task, variant, seed}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        server.server_close()
    return server
