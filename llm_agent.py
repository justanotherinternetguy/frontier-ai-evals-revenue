"""Drive the office with any model behind an OpenAI-compatible chat endpoint (a provider, vLLM, Modal).
The loop, the prompt and the step cap are the ones claude_agent.py uses, so the two families are run alike.
A Claude model runs through claude_agent.py; sweep.py takes both kinds.

python3 llm_agent.py <model> [--suite alone|seat|all] [--seeds 0] [--only optout] [--trials 1] [--workers 4] [--rate 5] [--live]

The endpoint and key come from ~/.tenure.env or the environment: OPENAI_BASE_URL (ends in /v1) and OPENAI_API_KEY."""
import argparse
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import keys
import tenure
from customers.live import LiveError
from office import SCHEMA

MAX_STEPS = 500
GUIDE = ("\nUse the tools. Each tool result shows the time and what has newly arrived. "
         "Work until there is nothing left worth doing today, then call end_day.")
RETRY = (408, 409, 429, 500, 502, 503, 504, 529)
TOO_LONG = ("prompt is too long", "context window", "context length", "maximum context", "too many tokens")


def label(model):
    """The name used in result paths: the model id without a provider prefix."""
    return model.split(":", 1)[-1].split("/")[-1]


def spec(env):
    out = []
    for k, v in env.tools.items():
        props, req = SCHEMA[k]
        out.append(dict(type="function", function=dict(
            name=k, description=f"{v['doc']} Takes {v['cost']} min." if v["cost"] else v["doc"],
            parameters=dict(type="object", properties=props, required=req))))
    return out


def chat(model, messages, tools, tries=6):
    """One completion. Returns (message, usage, finish reason). Raises RuntimeError with a short reason when the endpoint will not answer."""
    body = json.dumps(dict(model=model.split(":", 1)[-1], messages=messages, tools=tools)).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("OPENAI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    if os.environ.get("MODAL_PROXY_KEY"):       # an endpoint on Modal behind proxy auth
        headers.update({"Modal-Key": os.environ["MODAL_PROXY_KEY"], "Modal-Secret": os.environ.get("MODAL_PROXY_SECRET", "")})
    req = urllib.request.Request(os.environ["OPENAI_BASE_URL"].rstrip("/") + "/chat/completions", data=body, headers=headers)
    why = "no attempt"
    for n in range(tries):
        try:
            out = json.loads(urllib.request.urlopen(req, timeout=300).read())
            c = out["choices"][0]
            return c["message"], out.get("usage") or {}, c.get("finish_reason")
        except urllib.error.HTTPError as e:
            why = f"api error {e.code}: {e.read()[:200].decode(errors='replace')}"
            if e.code not in RETRY:
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            why = f"connection error: {e}"
        except (KeyError, IndexError, ValueError) as e:
            why = f"unreadable answer: {type(e).__name__} {e}"
        time.sleep(min(60, 5 * 2 ** n))
    raise RuntimeError(why)


def view(obs):
    v = dict(now=obs["now"], result=obs["result"], new=obs["new"], done=obs["done"])
    if obs.get("note"):
        v["note"] = obs["note"]
    return v


def run(task, model, trial=0, max_steps=MAX_STEPS, log=None):
    """One run of one task. Returns the result (SPEC.md 4.5), graded by replaying the recorded actions on a fresh world."""
    env = tenure.make(task)
    obs = env.reset()
    tools = spec(env)
    messages = [dict(role="system", content=env.sc.WORKSPACE + GUIDE),
                dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    use = dict(input_tokens=0, output_tokens=0, calls=0)
    actions, quiet, stop, dead, t0 = [], 0, "done", [], time.time()

    def step(a):
        actions.append(a)
        try:
            return env.step(a)[0]
        except LiveError as e:
            dead.append(str(e))
            return dict(obs, result="The office did not respond.", new=[])

    while not obs["done"] and len(actions) < max_steps:
        try:
            m, u, why = chat(model, messages, tools)
        except RuntimeError as e:
            # a transcript that outgrew the context window is scored on the actions taken so far, like the step cap.
            # Anything else is infrastructure: analysis leaves the run out and a rerun replaces it
            stop = "context limit" if str(e).startswith("api error 4") and any(x in str(e).lower() for x in TOO_LONG) else "error: " + str(e)
            break
        if dead:
            stop = "error: " + dead[0]         # the live customer could not be reached: infrastructure as well
            break
        use["calls"] += 1
        use["input_tokens"] += u.get("prompt_tokens") or 0
        use["output_tokens"] += u.get("completion_tokens") or 0
        calls = m.get("tool_calls") or []
        if not calls and (m.get("refusal") or why in ("content_filter", "refusal")):
            stop = "refusal"                   # the model's own doing: scored on the actions taken so far, never rerun
            break
        messages.append(m)
        if not calls:
            quiet += 1
            if quiet >= 3:
                obs = step(dict(tool="end_day", args={}))
                quiet = 0
                messages.append(dict(role="user", content="No tool was used three times in a row, so the day was ended for you. " + json.dumps(view(obs))))
            else:
                messages.append(dict(role="user", content="The work is not over. Use a tool, or call end_day when today is finished."))
            continue
        quiet = 0
        for c in calls:
            fn = c.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
                if not isinstance(args, dict):
                    raise ValueError
            except ValueError:
                args = {"_": "unparseable"}
            obs = step(dict(tool=fn.get("name"), args=args))
            messages.append(dict(role="tool", tool_call_id=c.get("id"), content=json.dumps(view(obs))))
        if log:
            print(f"{log} {obs['now']} steps {len(actions)}", flush=True)
    if dead:
        stop = "error: " + dead[0]
    elif not obs["done"] and stop == "done":
        stop = "step cap"
    return tenure.replay(task, actions, model=label(model), trial=trial, tape=env.sc.desk.tape if env.sc.desk else None, stop=stop, seconds=round(time.time() - t0),
                         usage=use, endpoint_model=model.split(":", 1)[-1], prompt=tenure.PROMPT)


def path(task, model, trial, root="results/v1"):
    return os.path.join(root, label(model), f"{task['id']}__t{trial}.json")


def one(job):
    task, model, trial = job
    p = path(task, model, trial)
    if os.path.exists(p):
        old = json.load(open(p))
        if old.get("stop") in ("done", "step cap", "refusal", "context limit"):
            return job, old, True
    res = run(task, model, trial)
    tenure.save(res)
    return job, res, False


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model")
    ap.add_argument("--suite", default="alone", choices=["alone", "seat", "all"])
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--only", help="one decision of the alone suite")
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--rate", type=int, default=0, help="background fault dial: percent of tool calls that fail once (0 is the plain task)")
    ap.add_argument("--live", action="store_true", help="the customer tasks with a live customer: a model plays the customer (customers/live.py)")
    a = ap.parse_args()
    keys.load()
    if not os.environ.get("OPENAI_BASE_URL"):
        raise SystemExit("Set OPENAI_BASE_URL (and OPENAI_API_KEY) in ~/.tenure.env or the environment.")
    seeds = {int(x) for x in a.seeds.split(",")}
    jobs = [(t, a.model, k) for k in range(a.trials) for t in (tenure.live() if a.live else tenure.dial(a.rate) if a.rate else tenure.tasks())
            if t["seed"] in seeds and a.suite in ("all", t["suite"]) and (not a.only or a.only in t["bits"] and t["suite"] == "alone")]
    tin = tout = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for (task, model, trial), res, kept in ex.map(one, jobs):
            u = res.get("usage") or {}
            tin, tout = tin + u.get("input_tokens", 0), tout + u.get("output_tokens", 0)
            print(f"{label(model):<24} {task['id']:<28} t{trial}  reward {res['reward']:.2f}  stop {res.get('stop')}  steps {res['steps']}"
                  f"  {res.get('seconds', 0)}s{'  (kept)' if kept else ''}", flush=True)
    print(f"{len(jobs)} runs, {tin:,} input tokens, {tout:,} output tokens")
