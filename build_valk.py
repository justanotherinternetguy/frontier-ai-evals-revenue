"""Write the Valkyrie dataset for the v1 tasks of this branch (one Harbor task folder per task spec) and refresh agent_v1/.

python3 build_valk.py        writes datasets/salesmenbench-v1 (72 tasks) and copies the runners into agent_v1/

The builder is the one of the branch tenure-v1.3 (pull request #22), pointed at this branch's engine. The task folder
holds the engine twice: once for the agent's sandbox and once for the grader, which replays the agent's record."""
import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys

import tenure

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "datasets", "salesmenbench-v1")
ENGINE = ["office.py", "kit.py", "tenure.py", "keys.py"]
CUSTOMERS = ["__init__.py", "live.py", "table.json", "bank.json"]
IMAGE = "python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3"

TOML = '''schema_version = "1.4"
artifacts = ["/app/logs"]

[task]
name = "tenure/{name}"
version = "1.0.0"
description = "{desc}"
authors = [{{ name = "hamsters" }}]
keywords = ["tenure", "account-executive", "multi-day", "paired-worlds", "coded-grader"]

[metadata]
category = "{suite}"
suite = "{suite}"
decision = "{decision}"
bit = "{bit}"
kind = "{kind}"
seed = {seed}
pair_id = "{pair}"
bits = {bits}

[metadata.valkyrie]
verifier_result_file = "details.json"

[agent]
timeout_sec = {agent_timeout}

[verifier]
environment_mode = "separate"
timeout_sec = 600.0
network_mode = "no-network"

[verifier.environment]
cpus = 1
memory_mb = 2048
storage_mb = 4096

[environment]
build_timeout_sec = 600.0
cpus = 1
memory_mb = 2048
storage_mb = 4096
gpus = 0
workdir = "/app"
'''

DOCKER = f'''FROM {IMAGE}
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY engine/ /app/engine/
COPY task.json /app/task.json
RUN mkdir -p /app/logs
WORKDIR /app
'''

TESTS_DOCKER = f'''FROM {IMAGE}
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY . /tests/
'''

TEST = '''#!/bin/bash
set -u
mkdir -p /logs/verifier
python3 /tests/grade.py
'''

GRADE = '''"""Replay the record's action list on a fresh world built from the trusted task spec and score it."""
import json
import os
import sys

APP = os.environ.get("TENURE_APP", "/app")
TESTS = os.environ.get("TENURE_TESTS", "/tests")
OUT = os.environ.get("TENURE_VERIFIER", "/logs/verifier")
LOGS = os.environ.get("TENURE_LOGS", "/logs")
sys.path.insert(0, os.path.join(TESTS, "engine"))
import tenure  # noqa: E402


def record_path():
    first = os.path.join(APP, "logs", "record.json")
    if os.path.isfile(first):
        return first
    for d, subs, files in os.walk(LOGS):
        subs[:] = sorted(x for x in subs if os.path.join(d, x) != OUT)
        if "record.json" in files:
            return os.path.join(d, "record.json")
    return first


task = json.load(open(os.path.join(TESTS, "task.json")))
os.makedirs(OUT, exist_ok=True)
rec, err, path = {}, None, record_path()
try:
    rec = json.load(open(path))
    if not isinstance(rec, dict) or not isinstance(rec.get("actions"), list):
        raise ValueError("record has no actions list")
except Exception as e:
    err = f"record: {type(e).__name__}: {e}"
if err:
    res = dict(task=task, reward=0.0, steps=0, decisions={}, error=err)
else:
    actions = [dict(tool=a["tool"], args=a.get("args") if isinstance(a.get("args"), dict) else {})
               for a in rec["actions"] if isinstance(a, dict) and isinstance(a.get("tool"), str)]
    try:
        res = tenure.replay(task, actions, model=str(rec.get("model", "unknown")), trial=rec.get("trial", 0))
    except Exception as e:
        res = dict(task=task, reward=0.0, steps=0, decisions={}, error=f"replay: {type(e).__name__}: {e}")
    for k in ("effort", "stop", "usage", "seconds"):
        if k in rec:
            res.setdefault(k, rec[k])
reward = float(res["reward"])
verdict = dict(task=task, model=res.get("model"), reward=reward, steps=res["steps"], digest=res.get("digest"),
               record=path, error=res.get("error"), decisions=res["decisions"])
details = dict(status="error" if res.get("error") else "success", scores=dict(reward=dict(value=reward)), metadata=verdict)
json.dump(dict(reward=reward), open(os.path.join(OUT, "reward.json"), "w"))
open(os.path.join(OUT, "reward.txt"), "w").write(str(reward))
json.dump(details, open(os.path.join(OUT, "details.json"), "w"))
json.dump(res, open(os.path.join(OUT, "grade.json"), "w"))
print(json.dumps(dict(task=task["id"], reward=reward, steps=res["steps"], digest=res.get("digest"), error=res.get("error"),
                      decisions={n: dict(ok=d["ok"], action=d["action"], gates=d["gates"], reward=d["reward"])
                                 for n, d in res["decisions"].items()})))
'''

METRIC = '''# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Mean of every reward key over trials that have a reward."""
import argparse
import json

p = argparse.ArgumentParser()
p.add_argument("-i", required=True)
p.add_argument("-o", required=True)
a = p.parse_args()
sums, counts = {}, {}
for line in open(a.i):
    line = line.strip()
    r = json.loads(line) if line else None
    for k, v in (r or {}).items():
        sums[k] = sums.get(k, 0.0) + float(v)
        counts[k] = counts.get(k, 0) + 1
json.dump({k: sums[k] / counts[k] for k in sums} or {"reward": 0.0}, open(a.o, "w"))
'''

SCORE_TYPES = {"reward": {"unit": "fraction", "description": "Mean decision reward from replaying the agent's actions"}}

HARBOR = "datasets:\n  - path: .\nmetrics:\n  - type: uv-script\n    kwargs:\n      script_path: metric.py\n"

SOLVE = '''#!/bin/bash
set -euo pipefail
python3 "$(dirname "$0")/solve.py"
'''

SOLVER = '''"""Reference answer: the best scripted policy, written as an agent record."""
import json
import os
import sys

APP = os.environ.get("TENURE_APP", "/app")
sys.path.insert(0, os.path.join(APP, "engine"))
import tenure  # noqa: E402

task = json.load(open(os.path.join(APP, "task.json")))
res = tenure.run_policy(task, "best")
os.makedirs(os.path.join(APP, "logs"), exist_ok=True)
json.dump(dict(task=task, model=res["model"], effort=None, stop="done", trial=0, steps=res["steps"], actions=res["actions"],
               usage=dict(input_tokens=0, output_tokens=0)), open(os.path.join(APP, "logs", "record.json"), "w"))
print(task["id"], "reference reward", res["reward"])
'''

BRIEF = '''{workspace}

How this task runs: you act only through the office tools (mail, chat, CRM, calendar, files and the clock). You have no shell.
Every action you take is recorded, and that record of actions is what gets graded: the grader rebuilds the office and
replays your actions on it. Nothing you say about your own work is scored.
'''


def write(path, text, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    if mode:
        os.chmod(path, mode)


def clean_decisions():
    """Decision modules that import cleanly in a fresh interpreter."""
    names = sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "decisions")) if f.endswith(".py") and f != "__init__.py")
    ok = []
    for n in names:
        r = subprocess.run([sys.executable, "-c", f"import decisions.{n} as m; m.NAME, m.KIND, m.DAYS, m.setup, m.judge, m.script"],
                           cwd=HERE, capture_output=True)
        if r.returncode == 0:
            ok.append(n)
        else:
            print(f"skipping decisions/{n}.py: does not import cleanly", file=sys.stderr)
    return ok


def engine(dest, decisions):
    os.makedirs(os.path.join(dest, "decisions"))
    for f in ENGINE:
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(dest, f))
    for f in ["__init__.py"] + [n + ".py" for n in decisions]:
        shutil.copy(os.path.join(HERE, "decisions", f), os.path.join(dest, "decisions", f))
    os.makedirs(os.path.join(dest, "customers"))
    for f in CUSTOMERS:
        shutil.copy(os.path.join(HERE, "customers", f), os.path.join(dest, "customers", f))


def describe(t):
    if t["suite"] == "alone":
        (n, bit), = t["bits"].items()
        m = importlib.import_module("decisions." + n)
        return dict(decision=n, bit=bit, kind=m.KIND, pair=f"{n}-s{t['seed']}", timeout=3600.0,
                    desc=f"One decision ({n}) across its working days of the quarter, world variant {bit}.")
    return dict(decision="seat", bit=t["id"][-1], kind="seat", pair=f"seat-s{t['seed']}", timeout=7200.0,
                desc="Hold an account executive seat for one quarter, all decisions at once.")


def build(t, decisions):
    d = os.path.join(OUT, t["id"])
    x = describe(t)
    bits = "{ " + ", ".join(f'{k} = "{v}"' for k, v in sorted(t["bits"].items())) + " }"
    spec = json.dumps(t, sort_keys=True)
    write(f"{d}/task.toml", TOML.format(name=t["id"].lower(), desc=x["desc"], suite=t["suite"], decision=x["decision"],
                                        bit=x["bit"], kind=x["kind"], seed=t["seed"], pair=x["pair"], bits=bits,
                                        agent_timeout=x["timeout"]))
    write(f"{d}/instruction.md", BRIEF.format(workspace=tenure.WORKSPACE))
    write(f"{d}/environment/Dockerfile", DOCKER)
    write(f"{d}/environment/task.json", spec)
    write(f"{d}/tests/Dockerfile", TESTS_DOCKER)
    write(f"{d}/tests/test.sh", TEST, 0o755)
    write(f"{d}/tests/grade.py", GRADE)
    write(f"{d}/tests/task.json", spec)
    write(f"{d}/solution/solve.sh", SOLVE, 0o755)
    write(f"{d}/solution/solve.py", SOLVER)
    engine(f"{d}/environment/engine", decisions)
    engine(f"{d}/tests/engine", decisions)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--only", nargs="*", help="build only the alone tasks of these decisions, without tenure.tasks()")
    a = p.parse_args()
    decisions = clean_decisions()
    if a.only:
        missing = [n for n in a.only if n not in decisions]
        if missing:
            sys.exit(f"these decisions do not import cleanly: {missing}")
        tasks = [dict(id=f"alone-{n}-{bit}-s{seed}", suite="alone", seed=seed, bits={n: bit}, version=tenure.VERSION)
                 for seed in tenure.SEEDS for n in a.only for bit in "AB"]
    else:
        tasks = tenure.tasks()
    shutil.rmtree(OUT, ignore_errors=True)
    for t in tasks:
        build(t, decisions)
    write(os.path.join(OUT, "metric.py"), METRIC)
    write(os.path.join(OUT, "score_types.json"), json.dumps(SCORE_TYPES, indent=2) + "\n")
    write(os.path.join(OUT, "harbor.yaml"), HARBOR)
    for f in ("claude_agent.py", "llm_agent.py", "keys.py"):
        shutil.copy(os.path.join(HERE, f), os.path.join(HERE, "agent_v1", f))
    print(f"wrote {len(tasks)} tasks to {os.path.relpath(OUT, HERE)} with decisions {decisions}; refreshed agent_v1/")


if __name__ == "__main__":
    main()
