"""Per-million-token prices.  Override in config; never hardcode in the loop.

The mock provider is priced at zero on purpose: the harness overhead we measure
is tokens and turns, not dollars.  Real providers are listed so the meter has
something honest to do in production.
"""
PRICING = {
    "mock-minimal": {"in": 0.0, "out": 0.0, "cached": 0.0},
    "mock-verbose": {"in": 0.0, "out": 0.0, "cached": 0.0},
    "gpt-6-astra": {"in": 2.50, "out": 10.00, "cached": 0.25},
    "claude-opus-5.5": {"in": 3.00, "out": 15.00, "cached": 0.30},
    "gemini-4-carbon": {"in": 1.25, "out": 5.00, "cached": 0.30},
    "deepseek-v4-pro": {"in": 0.55, "out": 2.20, "cached": 0.10},
    "local": {"in": 0.0, "out": 0.0, "cached": 0.0},
}


def price_for(model, overrides=None):
    overrides = overrides or {}
    if model in overrides:
        return dict(overrides[model])
    if model in PRICING:
        return dict(PRICING[model])
    best = None
    for name in overrides:
        if model.startswith(name):
            best = dict(overrides[name])
    for name in PRICING:
        if model.startswith(name):
            best = dict(PRICING[name])
    return best or {"in": 0.0, "out": 0.0, "cached": 0.0}


def known_models():
    return sorted(PRICING)
