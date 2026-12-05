"""Run models over the task specs in parallel. Finished result files are kept, so rerunning only fills the gaps."""
import argparse
import json
import os
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

import claude_agent
import codex_agent
import openai_agent
import tenure

API = {}

COST = ["haiku", "sonnet", "opus", "fable"]


def rank(model):
    return next((i for i, k in enumerate(COST) if k in model), len(COST))


def path(root, model, task, trial):
    return os.path.join(root, model, f"{task['id']}__t{trial}.json")


def one(job):
    model, task, trial, root = job
    api = API.get(model, "")
    if api.startswith("codex:"):
        res = codex_agent.run(task, model, trial, api_model=api[6:], keep="out/codex")
    elif api:
        res = openai_agent.run(task, model, trial, api_model=api)
    else:
        res = claude_agent.run(task, model, trial)
    if res["stop"] in ("done", "step cap", "refusal"):
        tenure.save(res, root=root)
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", required=True, help="comma separated model ids; label=api_id sends that one to an OpenAI-compatible endpoint, label=codex:model to the Codex CLI")
    p.add_argument("--suite", choices=["alone", "seat", "seat1", "all"], default="all")
    p.add_argument("--trials", type=int, default=3)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--only", default="", help="comma separated decision names")
    p.add_argument("--seeds", default="", help="comma separated seeds")
    p.add_argument("--root", default="results/v1")
    a = p.parse_args()
    models = []
    for m in a.models.split(","):
        label, _, api = m.partition("=")
        models.append(label)
        if api:
            API[label] = api
    models.sort(key=rank)
    only = set(filter(None, a.only.split(",")))
    seeds = {int(x) for x in a.seeds.split(",") if x}
    tasks = [t for t in tenure.tasks() if (a.suite == "all" or t["suite"] == a.suite)
             and (not seeds or t["seed"] in seeds) and (not only or only & set(t["bits"]))]
    jobs, kept = [], 0
    for m in models:
        for trial in range(a.trials):
            for t in tasks:
                if os.path.exists(path(a.root, m, t, trial)):
                    kept += 1
                else:
                    jobs.append((m, t, trial, a.root))
    print(f"{len(jobs)} runs to do, {kept} already done, {len(models)} models, {len(tasks)} tasks, {a.trials} trials", flush=True)
    tokens = {m: dict(input_tokens=0, output_tokens=0, cache_read_input_tokens=0, cache_creation_input_tokens=0) for m in models}
    bad, failed, t0 = 0, 0, time.time()
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one, j): j for j in jobs}
        for f in as_completed(futs):
            m, t, trial, _ = futs[f]
            try:
                res = f.result()
            except Exception:
                failed += 1
                print(f"{m:<20} {t['id']:<24} t{trial}  RAISED\n{traceback.format_exc()}", flush=True)
                continue
            for k in tokens[m]:
                tokens[m][k] += res["usage"].get(k, 0)
            if res["stop"] != "done":
                bad += 1
            print(claude_agent.line(res) + ("" if res.get("replay_ok", True) else "  REPLAY MISMATCH"), flush=True)
    for m, u in tokens.items():
        print(f"tokens {m}: {json.dumps(u)}")
    print(f"stop not done: {bad}   raised: {failed}   {round(time.time() - t0)}s")


if __name__ == "__main__":
    main()
