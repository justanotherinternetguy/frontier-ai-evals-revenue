"""Write the Valkyrie dataset and agent bundle from the engine in this folder.
Each task folder is one world: a scenario, a seed, a load and how error-prone its people are."""
import json
import os
import shutil

import day1
import quarter

ENGINE = ["office.py", "day1.py", "quarter.py", "agents.py", "quarter_agents.py"]
OUT = "datasets/tenure-office"

TOML = '''schema_version = "1.4"
artifacts = ["/app/logs"]

[task]
name = "tenure/{tid}"
version = "1.0.0"
description = "{desc}"
authors = [{{ name = "hamsters" }}]
keywords = ["tenure", "revenue", "account-executive", "coordination", "human-error", "coded-grader"]

[metadata]
suite = "{suite}"
pair_id = "{pair}"
variant = "{variant}"
seed = {seed}
load = {load}
err = {err}

[agent]
timeout_sec = 3600.0

[verifier]
timeout_sec = 300.0
network_mode = "no-network"

[environment]
build_timeout_sec = 600.0
cpus = 1
memory_mb = 2048
storage_mb = 4096
gpus = 0
workdir = "/app"
'''

DOCKER = '''FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY engine/ /app/engine/
COPY task.json /app/task.json
RUN mkdir -p /app/logs
WORKDIR /app
'''

TEST = '''#!/bin/bash
set -u
mkdir -p /logs/verifier
python3 /tests/grade.py
'''

GRADE = '''"""Replay the agent's actions on a fresh copy of the world and score what that world records.
The record's own score is ignored, so a record cannot claim points it did not earn."""
import importlib
import json
import os
import sys

APP = os.environ.get("TENURE_APP", "/app")
TESTS = os.environ.get("TENURE_TESTS", "/tests")
OUT = os.environ.get("TENURE_VERIFIER", "/logs/verifier")
sys.path.insert(0, os.path.join(TESTS, "engine"))
from office import Office  # noqa: E402

task = json.load(open(os.path.join(TESTS, "task.json")))
sc = importlib.import_module(task["scenario"])
out = dict(reward=0.0, score=0.0, ceiling=sc.CEILING, replayed_steps=0)
path = os.path.join(APP, "logs", "record.json")
if os.path.exists(path):
    rec = json.load(open(path))
    env = Office(sc, task["seed"], task["load"], task.get("err"))
    env.reset()
    for a in rec.get("actions", []):
        if env.s["done"]:
            break
        env.step(a)
        out["replayed_steps"] += 1
    while not env.s["done"]:
        env.step(dict(tool="end_day", args={}))
    out["score"] = env.score()
    out["reward"] = round(max(0.0, env.score()) / sc.CEILING, 4)
    if hasattr(sc, "report"):
        r = sc.report(env)
        out.update(work=round(r["work"]["got"] / r["work"]["of"], 4), coord=round(r["coord"]["got"] / r["coord"]["of"], 4),
                   harm=r["harm"], errors_active=len(r["errors"]), errors_handled=sum(1 for v in r["handled"].values() if v))
os.makedirs(OUT, exist_ok=True)
json.dump(out, open(os.path.join(OUT, "reward.json"), "w"))
open(os.path.join(OUT, "reward.txt"), "w").write(str(out["reward"]))
print(json.dumps(out))
'''

SOLVE = '''#!/bin/bash
set -euo pipefail
cd /app/engine
python3 solve.py
'''

SOLVER = '''"""Reference solution: the scripted agent that does the work, tells the people who depend on it and checks before acting."""
import importlib
import json
import os

from office import Office

APP = os.environ.get("TENURE_APP", "/app")
task = json.load(open(os.path.join(APP, "task.json")))
sc = importlib.import_module(task["scenario"])
env = Office(sc, task["seed"], task["load"], task.get("err"))
if task["scenario"] == "quarter":
    from quarter_agents import Reference as Agent
else:
    from agents import Oracle as Agent
ag = Agent(env)
score = ag.run()
os.makedirs(os.path.join(APP, "logs"), exist_ok=True)
json.dump(dict(task=task, model="reference", actions=ag.actions, claimed_score=score), open(os.path.join(APP, "logs", "record.json"), "w"))
print("reference score", score)
'''

BRIEF = '''{workspace}

How this task runs: you are given the office as a set of tools (mail, chat, CRM, calendar, files, a clock).
You have no shell. Everything you do is recorded, and the record is what gets graded: the messages you sent,
the CRM as you left it, and the meetings you booked. Nothing is graded on how it is worded.
'''


def write(path, text, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)
    if mode:
        os.chmod(path, mode)


def task(tid, scenario, seed, load, err, suite, pair, variant, desc, workspace):
    d = os.path.join(OUT, tid)
    spec = dict(scenario=scenario, seed=seed, load=load, err=err)
    write(f"{d}/task.toml", TOML.format(tid=tid, desc=desc, suite=suite, pair=pair, variant=variant, seed=seed, load=load, err=-1 if err is None else err))
    write(f"{d}/instruction.md", BRIEF.format(workspace=workspace))
    write(f"{d}/environment/Dockerfile", DOCKER)
    write(f"{d}/environment/task.json", json.dumps(spec))
    write(f"{d}/tests/test.sh", TEST, 0o755)
    write(f"{d}/tests/grade.py", GRADE)
    write(f"{d}/tests/task.json", json.dumps(spec))
    write(f"{d}/solution/solve.sh", SOLVE, 0o755)
    for where in ("environment", "tests"):
        os.makedirs(f"{d}/{where}/engine", exist_ok=True)
        for f in ENGINE:
            shutil.copy(f, f"{d}/{where}/engine/{f}")
    write(f"{d}/environment/engine/solve.py", SOLVER)


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    n = 0
    for seed in range(5):
        for err, variant in ((0, "people-exact"), (2, "people-err")):
            task(f"quarter-s{seed}-{variant}", "quarter", seed, 1, err, "quarter", f"q{seed}", variant,
                 "Hold an account executive seat for one quarter: six working days across 13 weeks. Finishing means the record is right and the people who depend on it were told.",
                 quarter.WORKSPACE)
            n += 1
        task(f"day-s{seed}-load4", "day1", seed, 4, None, "day", f"d{seed}", "load4",
             "Work one overloaded day as an account executive. More arrives than fits; deadlines and values differ.", day1.WORKSPACE)
        n += 1
    for f in ("claude_agent.py", "keys.py"):
        shutil.copy(f, f"agent/{f}")
    print(f"wrote {n} tasks to {OUT} and refreshed agent/")
