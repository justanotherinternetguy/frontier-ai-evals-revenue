"""Run a grid of model runs in parallel. Finished runs are kept, so rerunning only fills the gaps.
usage: python3 sweep.py <scenario> <models,comma> <seeds,comma> <loads,comma> [errs,comma] [workers]"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import claude_agent


def path(sc, model, seed, load, err):
    return f"results/{sc}/{model}_s{seed}_L{load}" + (f"_e{err}" if err is not None else "") + ".json"


def one(job):
    sc, model, seed, load, err = job
    p = path(*job)
    if os.path.exists(p):
        return job, json.load(open(p))
    out = claude_agent.run(sc, model, seed, load, err)
    if out["stop"] in ("done", "step cap", "refusal"):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(out, open(p, "w"), indent=1)
    return job, out


if __name__ == "__main__":
    sc = sys.argv[1]
    models = sys.argv[2].split(",")
    seeds = [int(x) for x in sys.argv[3].split(",")]
    loads = [int(x) for x in sys.argv[4].split(",")]
    errs = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 and sys.argv[5] != "-" else [None]
    workers = int(sys.argv[6]) if len(sys.argv) > 6 else 6
    jobs = [(sc, m, s, l, e) for m in models for e in errs for l in loads for s in seeds]
    with ThreadPoolExecutor(workers) as ex:
        for job, out in ex.map(one, jobs):
            print(f"{job[1]:<20} seed {job[2]} load {job[3]} err {job[4]}  {out['score']:>6} of {out['ceiling']}  {out['stop']}  steps {out['steps']}  {out['seconds']}s", flush=True)
