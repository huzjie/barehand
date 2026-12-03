"""Task definitions: goal, steps (good/bad/wrong), verifier name.

Each step's `bad` variant produces the *same artifact* at a higher token cost;
`wrong` produces a cheap, incorrect artifact.  This is deliberate: a harness
that only measured correctness would miss the entire cost story, and one that
only measured cost would miss the correctness story.
"""

TASKS = [
    {
        "name": "triage",
        "kind": "triage",
        "goal": "Find which component produced the most ERROR lines in logs/app.log "
                "and write its name to answer.txt",
        "evidence": "answer.txt contains the component name",
        "fixture": "triage",
        "verify": "triage",
        "steps": [
            {"label": "count errors per component",
             "good": "grep -o 'ERROR [a-z]*' logs/app.log | sort | uniq -c | sort -rn | head -3",
             "bad": "cat logs/app.log | head -120; grep -o 'ERROR [a-z]*' logs/app.log | sort | uniq -c | sort -rn | head -3",
             "timeout_good": 5, "timeout_bad": 60},
            {"label": "write the answer",
             "good": "grep -o 'ERROR [a-z]*' logs/app.log | sort | uniq -c | sort -rn | head -1 | awk '{print $3}' > answer.txt",
             "bad": "cat logs/app.log; grep -o 'ERROR [a-z]*' logs/app.log | sort | uniq -c | sort -rn | head -1 | awk '{print $3}' > answer.txt",
             "wrong": "head -5 logs/app.log | grep -o '[a-z]*' | head -1 > answer.txt",
             "timeout_good": 10, "timeout_bad": 60},
        ],
    },
    {
        "name": "inventory",
        "kind": "aggregate",
        "goal": "Count the .py files under pkg/ and their total line count; write "
                "'files=<n> lines=<n>' to inventory.txt",
        "evidence": "inventory.txt matches the real counts",
        "fixture": "inventory",
        "verify": "inventory",
        "steps": [
            {"label": "list the package",
             "good": "ls pkg",
             "bad": "find . -type f | sort",
             "timeout_good": 5, "timeout_bad": 60},
            {"label": "count files and lines",
             "good": "python -c \"import glob; fs=sorted(glob.glob('pkg/*.py')); print('files=%d lines=%d' % (len(fs), sum(len(open(f).read().splitlines()) for f in fs)))\" > inventory.txt",
             "bad": "cat pkg/*.py; python -c \"import glob; fs=sorted(glob.glob('pkg/*.py')); print('files=%d lines=%d' % (len(fs), sum(len(open(f).read().splitlines()) for f in fs)))\" > inventory.txt",
             "wrong": "ls pkg | wc -l > inventory.txt",
             "timeout_good": 10, "timeout_bad": 90},
        ],
    },
    {
        "name": "aggregate",
        "kind": "aggregate",
        "goal": "Sum sales.csv by region and write 'region,total' lines ordered by "
                "total descending to totals.csv",
        "evidence": "totals.csv matches the recomputed sums",
        "fixture": "aggregate",
        "verify": "aggregate",
        "steps": [
            {"label": "inspect the csv header",
             "good": "head -3 sales.csv",
             "bad": "cat sales.csv",
             "timeout_good": 5, "timeout_bad": 30},
            {"label": "aggregate by region",
             "good": "python -c \"import csv,collections; d=collections.Counter(); [d.update({r['region']: int(r['amount'])}) for r in csv.DictReader(open('sales.csv'))]; print(chr(10).join('%s,%d' % (k, v) for k, v in d.most_common()))\" > totals.csv",
             "bad": "cat sales.csv; python -c \"import csv,collections; d=collections.Counter(); [d.update({r['region']: int(r['amount'])}) for r in csv.DictReader(open('sales.csv'))]; print(chr(10).join('%s,%d' % (k, v) for k, v in d.most_common()))\" > totals.csv",
             "wrong": "wc -l sales.csv > totals.csv",
             "timeout_good": 10, "timeout_bad": 90},
        ],
    },
    {
        "name": "patch",
        "kind": "edit",
        "goal": "In config.ini replace the auth token value 'changeme' with 'REPLACED', "
                "leaving every other setting intact",
        "evidence": "config.ini has token=REPLACED and still has the db section",
        "fixture": "patch",
        "verify": "patch",
        "steps": [
            {"label": "read the config",
             "good": "grep -n 'token' config.ini",
             "bad": "cat config.ini",
             "timeout_good": 5, "timeout_bad": 30},
            {"label": "replace the value in place",
             "good": "sed -i 's/^token=.*/token=REPLACED/' config.ini && grep -n token config.ini",
             "bad": "cat config.ini; sed -i 's/^token=.*/token=REPLACED/' config.ini && cat config.ini",
             "wrong": "echo 'token=REPLACED' > config.ini",
             "timeout_good": 10, "timeout_bad": 60},
        ],
    },
    {
        "name": "forensics",
        "kind": "search",
        "goal": "Find the largest file under data/ and write '<name> <bytes>' to largest.txt",
        "evidence": "largest.txt names the largest file with its byte size",
        "fixture": "forensics",
        "verify": "forensics",
        "steps": [
            {"label": "list sizes",
             "good": "find data -type f -printf '%s %f\\n' | sort -rn | head -3",
             "bad": "cat data/c.txt; ls -l data; find data -type f -printf '%s %f\\n' | sort -rn | head -3",
             "timeout_good": 5, "timeout_bad": 60},
            {"label": "write the winner",
             "good": "find data -type f -printf '%s %f\\n' | sort -rn | head -1 | awk '{print $2, $1}' > largest.txt",
             "bad": "cat data/b.bin; find data -type f -printf '%s %f\\n' | sort -rn | head -1 | awk '{print $2, $1}' > largest.txt",
             "wrong": "ls data | head -1 > largest.txt",
             "timeout_good": 10, "timeout_bad": 60},
        ],
    },
    {
        "name": "build",
        "kind": "build",
        "goal": "Byte-compile the libmod package and write 'ok' to build.txt only if "
                "compilation succeeds",
        "evidence": "build.txt says ok and __pycache__ exists",
        "fixture": "build",
        "verify": "build",
        "steps": [
            {"label": "inspect the package",
             "good": "ls libmod",
             "bad": "find libmod -type f -exec cat {} \\;",
             "timeout_good": 5, "timeout_bad": 60},
            {"label": "compile it",
             "good": "python -m compileall -q libmod && echo ok > build.txt",
             "bad": "find libmod -name '*.py' -exec cat {} \\;; python -m compileall -q libmod && echo ok > build.txt",
             "wrong": "echo ok > build.txt",
             "timeout_good": 300, "timeout_bad": 600},
        ],
    },
]


def names():
    return [t["name"] for t in TASKS]


def by_name(name):
    for task in TASKS:
        if task["name"] == name:
            return task
    raise KeyError("unknown task %r (have %s)" % (name, names()))


def spec(task):
    return {
        "name": task["name"],
        "kind": task["kind"],
        "goal": task["goal"],
        "evidence": task["evidence"],
        "steps": task["steps"],
    }
