"""Valkyrie entry point for the v1 tasks: run one model on the task in this sandbox and leave the record for the grader.

A Claude model goes through the Messages API (claude_agent.py, ANTHROPIC_API_KEY). Any other model goes through an
OpenAI-compatible endpoint (llm_agent.py, OPENAI_BASE_URL and OPENAI_API_KEY). The grader trusts nothing in the record
but the list of actions, which it replays."""
import argparse
import json
import os
import sys
import traceback

APP = os.environ.get("TENURE_APP", "/app")
sys.path.insert(0, os.path.join(APP, "engine"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DONE = ("done", "step cap", "refusal", "context limit")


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
claude = a.model.split("/")[-1].startswith("claude-")
model = a.model.split("/")[-1] if claude else a.model
if not claude:
    # the endpoint's own name for the model may come from a secret, and a service URL may come without its /v1
    model = os.environ.get("TENURE_API_MODEL") or model
    url = (os.environ.get("OPENAI_BASE_URL") or "").rstrip("/")
    if url and not url.endswith("/v1"):
        os.environ["OPENAI_BASE_URL"] = url + "/v1"

task = json.load(open(os.path.join(APP, "task.json")))
logs = os.path.join(APP, "logs")
os.makedirs(logs, exist_ok=True)
try:
    if claude:
        import claude_agent as runner
    else:
        import llm_agent as runner
    out = runner.run(task, model, trial=trial)
except Exception:
    out = dict(model=model, effort=effort, stop="crash: " + traceback.format_exc()[-300:], steps=0, actions=[],
               usage={}, seconds=0, reward=None)
json.dump(dict(task=task, model=out["model"], effort=out.get("effort", effort), trial=trial, stop=out["stop"],
               steps=out["steps"], actions=out["actions"], usage=out.get("usage") or {}, seconds=out.get("seconds"),
               claimed_reward=out.get("reward")), open(os.path.join(logs, "record.json"), "w"))
json.dump(dict(out.get("usage") or {}, seconds=out.get("seconds")), open(os.path.join(logs, "usage.json"), "w"))
print(f"{task['id']} {out['model']} t{trial}: claimed {out.get('reward')}, {out['steps']} steps, stop {out['stop']}")
if out["stop"] not in DONE:
    err = os.environ.get("VALKYRIE_ERROR_PATH")
    if err:
        open(err, "w").write(f"AgentError: {out['stop'][:300]}\n")
    sys.exit(1)
