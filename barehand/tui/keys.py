"""Key handling for the interactive loop (single characters, no curses)."""
ACTIONS = {
    "n": "next turn",
    "p": "previous turn",
    "m": "memory.md",
    "h": "history ops",
    "a": "all turns",
    "q": "quit",
}


def parse(key):
    return key.strip().lower()[:1]


def help_text():
    return "  ".join("%s=%s" % (k, v) for k, v in ACTIONS.items())
