"""Route table kept as data, so the docs and the server cannot drift."""

ROUTES = [
    ("GET", "/", "dashboard"),
    ("GET", "/health", "liveness probe"),
    ("GET", "/v1/spec", "variants, penalties, prompt audit"),
    ("GET", "/v1/runs/<id>", "one run's result.json"),
    ("GET", "/metrics", "ledger aggregate"),
    ("GET", "/v1/stream?task=&variant=&seed=", "server-sent events"),
    ("POST", "/v1/run", "{task, variant, seed} -> scored row"),
]


def render():
    return "\n".join("- `%s %s` - %s" % row for row in ROUTES)


def paths():
    return [row[1] for row in ROUTES]
