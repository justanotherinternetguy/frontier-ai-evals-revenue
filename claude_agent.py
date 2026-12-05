"""Drive the office with a Claude model through the Messages API. One run, one JSON result file."""
import importlib
import json
import os
import sys
import time

import anthropic

import keys
from office import SCHEMA, Office

EFFORT = os.environ.get("EFFORT", "medium")
GUIDE = ("\nUse the tools. Each tool result shows the time and what has newly arrived. "
         "Work until there is nothing left worth doing today, then call end_day.")


def spec(env):
    out = []
    for k, v in env.tools.items():
        props, req = SCHEMA[k]
        out.append(dict(name=k, description=f"{v['doc']} Takes {v['cost']} min." if v["cost"] else v["doc"],
                        input_schema=dict(type="object", properties=props, required=req)))
    return out


def run(scenario, model, seed, load, err=None, max_steps=500, log=None):
    sc = importlib.import_module(scenario)
    env = Office(sc, seed, load, err)
    obs = env.reset()
    client = keys.claude()
    tools = spec(env)
    system = [dict(type="text", text=sc.WORKSPACE + GUIDE)]
    messages = [dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    use = dict(input=0, cache_read=0, cache_write=0, output=0, calls=0)
    steps, quiet, stop, t0 = 0, 0, "done", time.time()
    while not obs["done"] and steps < max_steps:
        try:
            r = client.messages.create(model=model, max_tokens=8000, system=system, tools=tools, messages=messages,
                                       cache_control={"type": "ephemeral"}, output_config={"effort": EFFORT})
        except anthropic.RateLimitError:
            time.sleep(30)
            continue
        except anthropic.APIStatusError as e:
            stop = f"api error {e.status_code}: {e.message[:200]}"
            break
        except anthropic.APIConnectionError as e:
            stop = f"connection error: {e}"
            break
        u = r.usage
        use["calls"] += 1
        use["input"] += u.input_tokens
        use["output"] += u.output_tokens
        use["cache_read"] += u.cache_read_input_tokens or 0
        use["cache_write"] += u.cache_creation_input_tokens or 0
        if r.stop_reason == "refusal":
            stop = "refusal"
            break
        messages.append(dict(role="assistant", content=r.content))
        calls = [b for b in r.content if b.type == "tool_use"]
        if not calls:
            quiet += 1
            if quiet >= 3:
                obs, _, _, _ = env.step(dict(tool="end_day", args={}))
                steps += 1
                quiet = 0
                messages.append(dict(role="user", content="No tool was used three times in a row, so the day was ended for you. " + json.dumps(_view(obs))))
            else:
                messages.append(dict(role="user", content="The work is not over. Use a tool, or call end_day when today is finished."))
            continue
        quiet = 0
        results = []
        for c in calls:
            obs, _, _, _ = env.step(dict(tool=c.name, args=dict(c.input or {})))
            steps += 1
            results.append(dict(type="tool_result", tool_use_id=c.id, content=json.dumps(_view(obs))))
        messages.append(dict(role="user", content=results))
        if log:
            print(f"{log} {obs['now']} steps {steps} score so far {env.score()}", flush=True)
    if not obs["done"] and stop == "done":
        stop = "step cap"
    s = env.s
    return dict(scenario=scenario, version=s["world"].get("version"), model=model, effort=EFFORT, seed=seed, load=load, err=err,
                score=env.score(), ceiling=sc.CEILING, stop=stop, steps=steps, seconds=round(time.time() - t0), usage=use,
                ledger=s["ledger"], report=sc.report(env) if hasattr(sc, "report") else None,
                sent=s["sent"], meetings=s["meetings"], crm=s["crm"], crm_log=s["crm_log"], trace=s["trace"])


def _view(obs):
    v = dict(now=obs["now"], result=obs["result"], new=obs["new"], done=obs["done"])
    if obs.get("note"):
        v["note"] = obs["note"]
    return v


if __name__ == "__main__":
    scenario, model, seed, load = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    err = int(sys.argv[5]) if len(sys.argv) > 5 else None
    out = run(scenario, model, seed, load, err, log=model)
    path = sys.argv[6] if len(sys.argv) > 6 else f"results/{scenario}/{model}_s{seed}_L{load}" + (f"_e{err}" if err is not None else "") + ".json"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"), indent=1)
    print(f"{model} seed {seed} load {load} err {err}: {out['score']} of {out['ceiling']}  stop {out['stop']}  steps {out['steps']}  {out['seconds']}s  {out['usage']}")
    for e in out["ledger"]:
        print(f"  {e['pts']:>6}  {e['key']:<22} {e['why']}")
