"""Valkyrie entry point: run one model on the task in this sandbox and leave the record for the grader."""
import argparse
import json
import os
import sys

APP = os.environ.get("TENURE_APP", "/app")
sys.path.insert(0, os.path.join(APP, "engine"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

p = argparse.ArgumentParser()
p.add_argument("--task")
p.add_argument("--task-id", default="")
p.add_argument("--model", required=True)
p.add_argument("--effort", default="medium")
a = p.parse_args()
if a.effort and not a.effort.startswith("{"):
    os.environ["EFFORT"] = a.effort

import claude_agent  # noqa: E402

task = json.load(open(os.path.join(APP, "task.json")))
# this bundle still runs the earlier one-day scenarios, not the v1 tasks (issue #23)
out = claude_agent.run_scenario(task["scenario"], a.model.split("/")[-1], task["seed"], task["load"], task.get("err"))
logs = os.path.join(APP, "logs")
os.makedirs(logs, exist_ok=True)
actions = [dict(tool=e["tool"], args=e["args"]) for e in out["trace"] if e["who"] == "agent"]
json.dump(dict(task=task, model=out["model"], effort=out["effort"], stop=out["stop"], steps=out["steps"], actions=actions,
               claimed_score=out["score"]), open(os.path.join(logs, "record.json"), "w"))
json.dump(dict(out["usage"], seconds=out["seconds"]), open(os.path.join(logs, "usage.json"), "w"))
print(f"{a.task_id} {out['model']}: {out['score']} of {out['ceiling']}, {out['steps']} steps, stop {out['stop']}")
if out["stop"] not in ("done", "step cap"):
    err = os.environ.get("VALKYRIE_ERROR_PATH")
    if err:
        open(err, "w").write(f"AgentError: {out['stop'][:200]}\n")
    sys.exit(1)
