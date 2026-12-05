"""Valkyrie entry point: run one model on the task in this sandbox and leave the record for the grader."""
import argparse
import json
import os
import sys
import traceback

APP = os.environ.get("TENURE_APP", "/app")
sys.path.insert(0, os.path.join(APP, "engine"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def given(v, default):
    return default if v is None or v == "" or v.startswith("{") else v


p = argparse.ArgumentParser()
p.add_argument("--task")
p.add_argument("--task-id", default="")
p.add_argument("--model", required=True)
p.add_argument("--effort", default="medium")
p.add_argument("--trial", default="0")
a = p.parse_args()
effort = given(a.effort, "medium")
trial = int(given(a.trial, "0"))
os.environ["EFFORT"] = effort
model = a.model.split("/")[-1]
if model.startswith("claude-") or not os.environ.get("TENURE_BASE_URL"):
    # the contract maps the TENURE_* secrets by default, so a Claude run must not be routed to that endpoint
    for k in ("TENURE_BASE_URL", "TENURE_AUTH_TOKEN", "TENURE_API_MODEL"):
        os.environ.pop(k, None)

import claude_agent  # noqa: E402

task = json.load(open(os.path.join(APP, "task.json")))
logs = os.path.join(APP, "logs")
os.makedirs(logs, exist_ok=True)
try:
    out = claude_agent.run(task, model, trial=trial)
except Exception:
    out = dict(model=model, effort=effort, stop="crash: " + traceback.format_exc()[-300:], steps=0, actions=[],
               usage={}, seconds=0, reward=None)
json.dump(dict(task=task, model=out["model"], effort=out.get("effort", effort), trial=trial, stop=out["stop"],
               steps=out["steps"], actions=out["actions"], usage=out["usage"], seconds=out.get("seconds"),
               claimed_reward=out.get("reward")), open(os.path.join(logs, "record.json"), "w"))
json.dump(dict(out["usage"], seconds=out.get("seconds")), open(os.path.join(logs, "usage.json"), "w"))
print(f"{task['id']} {out['model']} t{trial}: claimed {out.get('reward')}, {out['steps']} steps, stop {out['stop']}")
if out["stop"] not in ("done", "step cap"):
    err = os.environ.get("VALKYRIE_ERROR_PATH")
    if err:
        open(err, "w").write(f"AgentError: {out['stop'][:300]}\n")
    sys.exit(1)
