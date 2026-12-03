"""Verifiers: read the workspace, return a weighted score.  No test framework."""
import csv
import glob
import io
import os


def _read(root, rel):
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return None
    with io.open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read()


def _score(checks):
    total = sum(c["weight"] for c in checks) or 1.0
    passed = sum(c["weight"] for c in checks if c["ok"])
    return round(passed / total, 4)


def verify_triage(root):
    body = _read(root, "answer.txt") or ""
    checks = [
        {"name": "answer.txt exists", "ok": body.strip() != "", "weight": 1},
        {"name": "names billing", "ok": body.strip().lower().startswith("billing"), "weight": 3},
    ]
    return _result(checks, "answer.txt=%r" % body.strip()[:40])


def verify_inventory(root):
    files = sorted(glob.glob(os.path.join(root, "pkg", "*.py")))
    expect = "files=%d lines=%d" % (len(files), sum(len(open(f).read().splitlines()) for f in files))
    body = (_read(root, "inventory.txt") or "").strip()
    checks = [
        {"name": "inventory.txt exists", "ok": body != "", "weight": 1},
        {"name": "counts match", "ok": body == expect, "weight": 3},
    ]
    return _result(checks, "got %r want %r" % (body[:40], expect))


def verify_aggregate(root):
    body = _read(root, "totals.csv") or ""
    sums = {}
    path = os.path.join(root, "sales.csv")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                sums[row["region"]] = sums.get(row["region"], 0) + int(row["amount"])
    ordered = sorted(sums.items(), key=lambda kv: -kv[1])
    expected = "\n".join("%s,%d" % (k, v) for k, v in ordered)
    got_lines = [line.strip() for line in body.strip().splitlines() if line.strip()]
    want_lines = expected.splitlines()
    checks = [
        {"name": "totals.csv exists", "ok": bool(got_lines), "weight": 1},
        {"name": "all regions present", "ok": len(got_lines) == len(want_lines), "weight": 1},
        {"name": "sums and order correct", "ok": got_lines == want_lines, "weight": 3},
    ]
    return _result(checks, "got %s" % got_lines[:4])


def verify_patch(root):
    body = _read(root, "config.ini") or ""
    checks = [
        {"name": "token replaced", "ok": "token=REPLACED" in body, "weight": 3},
        {"name": "db section preserved", "ok": "url=postgres://localhost/app" in body, "weight": 2},
        {"name": "other keys preserved", "ok": "retries=3" in body and "pool=5" in body, "weight": 1},
    ]
    return _result(checks, "config.ini=%r" % body[:60].replace("\n", "|"))


def verify_forensics(root):
    sizes = {}
    base = os.path.join(root, "data")
    if os.path.isdir(base):
        for name in os.listdir(base):
            path = os.path.join(base, name)
            if os.path.isfile(path):
                sizes[name] = os.path.getsize(path)
    biggest = max(sizes.items(), key=lambda kv: kv[1]) if sizes else ("?", 0)
    body = (_read(root, "largest.txt") or "").strip()
    want = "%s %d" % biggest
    checks = [
        {"name": "largest.txt exists", "ok": body != "", "weight": 1},
        {"name": "names the largest file", "ok": body.split(" ")[0] == biggest[0] if body else False, "weight": 2},
        {"name": "byte size correct", "ok": body == want, "weight": 2},
    ]
    return _result(checks, "got %r want %r" % (body[:40], want))


def verify_build(root):
    body = (_read(root, "build.txt") or "").strip()
    cache = os.path.join(root, "libmod", "__pycache__")
    checks = [
        {"name": "build.txt says ok", "ok": body == "ok", "weight": 2},
        {"name": "bytecode produced", "ok": os.path.isdir(cache) and bool(os.listdir(cache)), "weight": 3},
    ]
    return _result(checks, "build.txt=%r pycache=%s" % (body, os.path.isdir(cache)))


VERIFIERS = {
    "triage": verify_triage,
    "inventory": verify_inventory,
    "aggregate": verify_aggregate,
    "patch": verify_patch,
    "forensics": verify_forensics,
    "build": verify_build,
}


def _result(checks, evidence):
    return {"checks": checks, "score": _score(checks), "evidence": evidence,
            "passed": all(c["ok"] for c in checks)}


def run(name, root):
    if name not in VERIFIERS:
        raise KeyError("unknown verifier %r" % name)
    return VERIFIERS[name](root)
