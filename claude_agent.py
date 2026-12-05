"""Drive one task world with a Claude model through the Messages API and return a result dict."""
import json
import os
import re
import sys
import threading
import time

import anthropic

import keys
import tenure
from office import SCHEMA

EFFORT = os.environ.get("EFFORT", "medium")
GUIDE = ("\nUse the tools. Each tool result shows the time and what has newly arrived. "
         "Work until there is nothing left worth doing today, then call end_day.")
_lock = threading.Lock()
_client = None


def client():
    global _client
    with _lock:
        if _client is None:
            _client = keys.claude()
        return _client


def spec(env):
    out = []
    for k, v in env.tools.items():
        props, req = SCHEMA[k]
        out.append(dict(name=k, description=f"{v['doc']} Takes {v['cost']} min." if v["cost"] else v["doc"],
                        input_schema=dict(type="object", properties=props, required=req)))
    return out


def task_of(tid):
    m = re.fullmatch(r"alone-(\w+)-([AB])-s(\d+)", tid)
    if m:
        return dict(id=tid, suite="alone", seed=int(m[3]), bits={m[1]: m[2]}, version=tenure.VERSION)
    return tenure.task(tid)


def run(task, model, trial=0, max_steps=None, log=None):
    env = tenure.make(task)
    obs = env.reset()
    cap = max_steps or len(env.days) * 60 + 40
    cl = client()
    alt = bool(os.environ.get("TENURE_BASE_URL"))
    api_model = os.environ.get("TENURE_API_MODEL") or model
    extra = {} if alt else dict(cache_control={"type": "ephemeral"}, output_config={"effort": EFFORT})
    tools = spec(env)
    system = [dict(type="text", text=env.sc.WORKSPACE + GUIDE)]
    messages = [dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    fresh, di, sessions = task.get("sessions") == "fresh", 0, 1
    use = dict(input_tokens=0, output_tokens=0, cache_read_input_tokens=0, cache_creation_input_tokens=0, calls=0)
    actions, quiet, stop, t0, retries = [], 0, "done", time.time(), 0

    def act(tool, args):
        a = dict(tool=tool, args=json.loads(json.dumps(args)))
        actions.append(a)
        return env.step(a)[0]

    while not obs["done"] and len(actions) < cap:
        try:
            r = cl.messages.create(model=api_model, max_tokens=8000, system=system, tools=tools, messages=messages, **extra)
            retries = 0
        except anthropic.RateLimitError:
            time.sleep(30)
            continue
        except anthropic.APIStatusError as e:
            if e.status_code >= 500 and retries < 5:
                retries += 1
                time.sleep(20 * retries)
                continue
            stop = f"api error {e.status_code}: {str(e.message)[:200]}"
            break
        except anthropic.APIConnectionError as e:
            if retries < 5:
                retries += 1
                time.sleep(20 * retries)
                continue
            stop = f"connection error: {e}"
            break
        u = r.usage
        use["calls"] += 1
        use["input_tokens"] += u.input_tokens
        use["output_tokens"] += u.output_tokens
        use["cache_read_input_tokens"] += u.cache_read_input_tokens or 0
        use["cache_creation_input_tokens"] += u.cache_creation_input_tokens or 0
        if r.stop_reason == "refusal":
            stop = "refusal"
            break
        messages.append(dict(role="assistant", content=r.content))
        calls = [b for b in r.content if b.type == "tool_use"]
        if not calls:
            quiet += 1
            if quiet >= 3:
                obs = act("end_day", {})
                quiet = 0
                if fresh and env.s["di"] != di and not obs["done"]:
                    di, sessions = env.s["di"], sessions + 1
                    messages = [dict(role="user", content=f"It is {obs['now']}, the start of a working day. "
                                                          f"Unread in your inbox: {json.dumps(env.t_inbox())}")]
                    continue
                messages.append(dict(role="user", content="No tool was used three times in a row, so the day was ended for you. " + json.dumps(_view(obs))))
            else:
                messages.append(dict(role="user", content="The work is not over. Use a tool, or call end_day when today is finished."))
            continue
        quiet = 0
        results = []
        for c in calls:
            if obs["done"] or len(actions) >= cap or (fresh and env.s["di"] != di):
                break
            obs = act(c.name, dict(c.input or {}))
            results.append(dict(type="tool_result", tool_use_id=c.id, content=json.dumps(_view(obs))))
        if fresh and env.s["di"] != di and not obs["done"]:
            di, sessions = env.s["di"], sessions + 1
            messages = [dict(role="user", content=f"It is {obs['now']}, the start of a working day. "
                                                  f"Unread in your inbox: {json.dumps(env.t_inbox())}")]
            continue
        messages.append(dict(role="user", content=results))
        if log:
            print(f"{log} {obs['now']} steps {len(actions)}", flush=True)
    if not obs["done"] and stop == "done":
        stop = "step cap"
    while not env.s["done"]:
        env.step(dict(tool="end_day", args={}))
    res = tenure.result(env, task, model, actions, trial, stop=stop, seconds=round(time.time() - t0), usage=use, effort=EFFORT, sessions=sessions)
    res["replay_ok"] = tenure.replay(task, actions)["decisions"] == res["decisions"]
    return res


def _view(obs):
    v = dict(now=obs["now"], result=obs["result"], new=obs["new"], done=obs["done"])
    if obs.get("note"):
        v["note"] = obs["note"]
    return v


def line(res):
    oks = " ".join(f"{n}={'ok' if d['ok'] else 'NO'}" for n, d in res["decisions"].items())
    return (f"{res['model']:<20} {res['task']['id']:<24} t{res['trial']}  reward {res['reward']:<6} {oks}  "
            f"stop {res['stop']}  steps {res['steps']}  {res['seconds']}s")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: python3 claude_agent.py <task id> <model> [trial]")
    tid, model = sys.argv[1], sys.argv[2]
    trial = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    res = run(task_of(tid), model, trial, log=model)
    path = tenure.save(res, root=os.environ.get("RESULTS", "results/v1"))
    print(line(res), f" usage {res['usage']}  replay_ok {res['replay_ok']}  -> {path}")
    for n, d in res["decisions"].items():
        print(f"  {n:<12} bit {d['bit']}  {d['action']:<26} ok {d['ok']}  checks {d['checks']}  gates {d['gates']}  "
              f"clue_opened {d['clue_opened']}  reward {d['reward']}")
