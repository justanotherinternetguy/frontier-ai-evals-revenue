"""Run a grid of model runs on the v1 tasks in parallel. Finished runs are kept, so running it again only fills the gaps.

python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5 [--suite alone|seat|all] [--seeds 0,1,2] [--trials 1]
                 [--only optout] [--workers 8] [--rate 5] [--live] [--plan]

A model whose name starts with "claude-" runs through the Messages API (claude_agent.py; key MODEL_API_KEY). Any other
model runs through an OpenAI-compatible endpoint (llm_agent.py; OPENAI_BASE_URL and OPENAI_API_KEY). Both read
~/.tenure.env. Results go to results/v1/<model>/<task id>__t<trial>.json. --plan lists the runs and starts none.

This is the fallback run path of SPEC.md section 3: the same worlds and the same grader as a Valkyrie run."""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor

import keys
import llm_agent
import tenure

DONE = ("done", "step cap", "refusal", "context limit")       # a run that ended for another reason is run again


def is_claude(model):
    return model.startswith("claude-")


def one(job):
    task, model, trial = job
    p = llm_agent.path(task, model, trial)
    if os.path.exists(p):
        old = json.load(open(p))
        if old.get("stop") in DONE:
            return job, old, True
    if is_claude(model):
        import claude_agent
        res = claude_agent.run(task, model, trial)
    else:
        res = llm_agent.run(task, model, trial)
    tenure.save(res)
    return job, res, False


def jobs(models, suite="alone", seeds=(0, 1, 2), trials=1, only=None, rate=0, live=False):
    tasks = tenure.live() if live else tenure.dial(rate) if rate else tenure.tasks()
    return [(t, m, k) for m in models for k in range(trials) for t in tasks
            if t["seed"] in seeds and suite in ("all", t["suite"]) and (not only or only in t["bits"] and t["suite"] == "alone")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", required=True, help="comma-separated")
    ap.add_argument("--suite", default="alone", choices=["alone", "seat", "all"])
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--only", help="one decision of the alone suite")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--rate", type=int, default=0, help="background fault dial: percent of tool calls that fail once")
    ap.add_argument("--live", action="store_true", help="the customer tasks with a live customer")
    ap.add_argument("--plan", action="store_true", help="list the runs and start none")
    a = ap.parse_args()
    keys.load()
    models = [m for m in a.models.split(",") if m]
    todo = jobs(models, a.suite, {int(x) for x in a.seeds.split(",")}, a.trials, a.only, a.rate, a.live)
    if a.plan:
        for task, model, trial in todo:
            print(f"{llm_agent.label(model):<24} {task['id']:<30} t{trial}{'  (stored)' if os.path.exists(llm_agent.path(task, model, trial)) else ''}")
        print(f"{len(todo)} runs")
        raise SystemExit(0)
    if any(not is_claude(m) for m in models) and not os.environ.get("OPENAI_BASE_URL"):
        raise SystemExit("A model that is not a Claude model needs OPENAI_BASE_URL (and OPENAI_API_KEY) in ~/.tenure.env or the environment.")
    if any(is_claude(m) for m in models) and not any(os.environ.get(k) for k in ("LLM_API_KEY", "MODEL_API_KEY", "ANTHROPIC_API_KEY")):
        raise SystemExit("A Claude model needs MODEL_API_KEY in ~/.tenure.env or the environment.")
    tin = tout = bad = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for (task, model, trial), res, kept in ex.map(one, todo):
            u = res.get("usage") or {}
            tin, tout = tin + u.get("input_tokens", 0), tout + u.get("output_tokens", 0)
            bad += res.get("stop") not in DONE
            print(f"{llm_agent.label(model):<24} {task['id']:<30} t{trial}  reward {res['reward']:.2f}  stop {str(res.get('stop'))[:60]}  steps {res['steps']}"
                  f"  {res.get('seconds', 0)}s{'  (kept)' if kept else ''}", flush=True)
    print(f"{len(todo)} runs, {bad} cut short by the infrastructure, {tin:,} input tokens, {tout:,} output tokens")
