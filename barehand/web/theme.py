"""Two theme tokens, so the dashboard matches light or dark hosts."""

LIGHT = {"bg": "#fbfbfa", "ink": "#1b1b1a", "line": "#e4e4e0", "accent": "#c0392b"}
DARK = {"bg": "#141413", "ink": "#f2f2ef", "line": "#2c2c2a", "accent": "#e2564a"}


def css_vars(theme="light"):
    tokens = DARK if theme == "dark" else LIGHT
    return "\n".join("--%s: %s;" % (k, v) for k, v in tokens.items())
