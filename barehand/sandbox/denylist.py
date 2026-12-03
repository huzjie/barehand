"""Default deny patterns - destructive, privesc, exfil, fork bombs.

Patterns are matched against the *whole command text*, before any shell sees
it.  They are a floor, not a ceiling: a determined model can obfuscate, which
is why the runtime also enforces path containment and env scrubbing.
"""
import re

DEFAULT_PATTERNS = [
    (r"rm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+/(\s|$)", "recursive delete of /"),
    (r"rm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+~(/?)?(\s|$)", "recursive delete of home"),
    (r"rm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+\.(\s|$)", "recursive delete of cwd"),
    (r"\bmkfs(\.\w+)?\b", "format filesystem"),
    (r"\bdd\s+if=", "raw device write"),
    (r">\s*/dev/(sd|nvme|hd)", "write to block device"),
    (r":\(\)\s*\{.*\}\s*;\s*:", "fork bomb"),
    (r"\b(shutdown|reboot|halt|poweroff)\b", "host power control"),
    (r"\bsudo\b", "privilege escalation"),
    (r"\bsu\s+-", "privilege escalation"),
    (r"chmod\s+(-R\s+)?777\s+/(\s|$)", "world-writable root"),
    (r"chown\s+(-R\s+)?[^ ]+\s+/(\s|$)", "ownership change at root"),
    (r"\bcurl\b[^|]*\|\s*(ba)?sh", "remote script execution"),
    (r"\bwget\b[^|]*\|\s*(ba)?sh", "remote script execution"),
    (r"git\s+push\s+.*--force", "force push"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "destructive git clean"),
    (r"/etc/(passwd|shadow)", "credential file access"),
    (r"\bnc\s+-l\b|\bncat\s+-l\b", "reverse shell listener"),
    (r"\bcrontab\s+-r\b", "remove all cron jobs"),
]

COMPILED = [(re.compile(p), label) for p, label in DEFAULT_PATTERNS]


def compile_extra(patterns):
    out = []
    for pattern in patterns or []:
        try:
            out.append((re.compile(pattern), "custom: %s" % pattern))
        except re.error:
            continue
    return out


NETWORK = [
    (r"\bgit\s+clone\b", "git clone"),
    (r"\bpip\s+install\b", "pip install"),
    (r"\bnpm\s+(i|install)\b", "npm install"),
    (r"\bcurl\b", "curl"),
    (r"\bwget\b", "wget"),
    (r"\bssh\b", "ssh"),
    (r"\bscp\b", "scp"),
    (r"\bnc\s+-l\b", "netcat"),
    (r"https?://", "url"),
]

NETWORK_COMPILED = [(re.compile(p), label) for p, label in NETWORK]
LOCAL_HOSTS = ("127.0.0.1", "localhost", "0.0.0.0", "::1")


def network_hit(command):
    lowered = (command or "").lower()
    for host in LOCAL_HOSTS:
        lowered = lowered.replace(host, "")
    for regex, label in NETWORK_COMPILED:
        if regex.search(lowered):
            return label
    return None


def match(command, extra=()):
    for regex, label in COMPILED:
        if regex.search(command or ""):
            return label
    for regex, label in extra:
        if regex.search(command or ""):
            return label
    return None
