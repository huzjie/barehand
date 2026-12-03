"""Static file serving for a directory, with a path containment check."""
import os

from ..core.paths import is_within

MIME = {
    ".html": "text/html", ".css": "text/css", ".js": "application/javascript",
    ".json": "application/json", ".md": "text/markdown", ".svg": "image/svg+xml",
}


def resolve(root, path):
    candidate = os.path.realpath(os.path.join(root, path.lstrip("/")))
    if not is_within(candidate, root):
        return None
    if not os.path.isfile(candidate):
        return None
    return candidate


def content_type(path):
    return MIME.get(os.path.splitext(path)[1].lower(), "application/octet-stream")
