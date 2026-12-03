import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""Fail if any relative markdown link points at a missing file."""
import os
import re
import sys

LINK = re.compile(r"\]\(([^)#][^)]*)\)")
SKIP = ("http://", "https://", "mailto:", "#")


def main(root="."):
    root = os.path.abspath(root)
    problems = []
    checked = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "_gen", "runs")]
        for name in filenames:
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, "r", encoding="utf-8") as handle:
                body = handle.read()
            for target in LINK.findall(body):
                if target.startswith(SKIP):
                    continue
                target = target.split(" ")[0]
                resolved = os.path.normpath(os.path.join(dirpath, target))
                checked += 1
                if not os.path.exists(resolved):
                    problems.append("%s -> %s" % (os.path.relpath(path, root), target))
    print("checked %d relative links" % checked)
    if problems:
        for problem in problems:
            print("BROKEN %s" % problem)
        return 1
    print("all links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
