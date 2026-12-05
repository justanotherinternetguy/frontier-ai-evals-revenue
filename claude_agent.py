"""Drive the office with a Claude model through the Messages API (the Anthropic SDK).

python3 claude_agent.py <model> <task id>        one run, saved under results/v1, for example
python3 claude_agent.py claude-haiku-5-5 alone-optout-A-s0

run(task, model, trial) plays one tenure task and returns the result (SPEC.md 4.5), graded by replaying the recorded
actions on a fresh world. The loop, the prompt and the step cap are the ones llm_agent.py uses, so the model families
are run alike. sweep.py runs many of these in parallel.

The key comes from ~/.tenure.env or the environment: MODEL_API_KEY (or LLM_API_KEY, or ANTHROPIC_API_KEY).

run_scenario() is the earlier runner for the one-day and checklist versions (day1.py, quarter.py). It is kept for the
record and for the earlier Valkyrie bundle. v1 does not use it."""
import importlib
import json
import os
import sys
import threading
import time

import anthropic

import keys
from office import SCHEMA, Office

EFFORT = os.environ.get("EFFORT", "medium")
MAX_STEPS = 500
MAX_TOKENS = 8000
GUIDE = ("\nUse the tools. Each tool result shows the time and what has newly arrived. "
         "Work until there is nothing left worth doing today, then call end_day.")
TOO_LONG = ("prompt is too long", "context window", "context length", "maximum context", "too many tokens")
_LOCK, _CLIENT = threading.Lock(), []


def client():
    """One client for all threads. keys.claude() reads the key once and then takes it out of the environment."""
    with _LOCK:
        if not _CLIENT:
            _CLIENT.append(keys.claude())
        return _CLIENT[0]


def spec(env):
    out = []
    for k, v in env.tools.items():
        props, req = SCHEMA[k]
        out.append(dict(name=k, description=f"{v['doc']} Takes {v['cost']} min." if v["cost"] else v["doc"],
                        input_schema=dict(type="object", properties=props, required=req)))
    return out


def _view(obs):
    v = dict(now=obs["now"], result=obs["result"], new=obs["new"], done=obs["done"])
    if obs.get("note"):
        v["note"] = obs["note"]
    return v


def ask(model, system, tools, messages, plain):
    """One answer of the model. Returns (response, None), or (None, why it could not answer). plain is a one-item list:
    it turns true when the model does not take the effort setting, and the call is then made without it."""
    waits = 0
    while True:
        extra = {} if plain[0] else dict(output_config={"effort": EFFORT})
        try:
            return client().messages.create(model=model, max_tokens=MAX_TOKENS, system=system, tools=tools, messages=messages,
                                            cache_control={"type": "ephemeral"}, **extra), None
        except anthropic.RateLimitError as e:
            waits += 1
            if waits > 20:
                return None, f"error: rate limited for too long: {e.message[:120]}"
            time.sleep(30)
        except anthropic.BadRequestError as e:
            text = str(e.message).lower()
            if any(x in text for x in TOO_LONG):
                return None, "context limit"        # scored on the actions taken so far, like the step cap
            if not plain[0] and ("effort" in text or "output_config" in text):
                plain[0] = True
                continue
            return None, f"error: api error {e.status_code}: {e.message[:200]}"
        except anthropic.APIStatusError as e:
            return None, f"error: api error {e.status_code}: {e.message[:200]}"
        except anthropic.APIConnectionError as e:
            return None, f"error: connection error: {e}"


def run(task, model, trial=0, max_steps=MAX_STEPS, log=None):
    """One run of one tenure task. A run that stops with "error: ..." is an infrastructure failure: analysis leaves it
    out and a rerun replaces it. "refusal", "step cap" and "context limit" are scored on the actions taken so far."""
    import tenure
    from customers.live import LiveError
    env = tenure.make(task)
    obs = env.reset()
    tools = spec(env)
    system = [dict(type="text", text=env.sc.WORKSPACE + GUIDE)]
    messages = [dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    use = dict(input_tokens=0, output_tokens=0, cache_read=0, cache_write=0, calls=0)
    actions, quiet, stop, dead, plain, t0 = [], 0, "done", [], [False], time.time()

    def step(a):
        actions.append(a)
        try:
            return env.step(a)[0]
        except LiveError as e:
            dead.append(str(e))
            return dict(obs, result="The office did not respond.", new=[])

    while not obs["done"] and len(actions) < max_steps:
        r, why = ask(model, system, tools, messages, plain)
        if dead:
            break
        if r is None:
            stop = why
            break
        u = r.usage
        read, write = u.cache_read_input_tokens or 0, u.cache_creation_input_tokens or 0
        use["calls"] += 1
        use["input_tokens"] += u.input_tokens + read + write        # everything the model was sent, cached or not
        use["output_tokens"] += u.output_tokens
        use["cache_read"] += read
        use["cache_write"] += write
        if r.stop_reason == "refusal":
            stop = "refusal"
            break
        calls = [b for b in r.content if b.type == "tool_use"]
        if r.stop_reason == "max_tokens" and not calls:
            # an answer cut off before any tool call: nothing to keep, and a half block must not go back to the model
            messages.append(dict(role="user", content="Your last answer was cut off. Use a tool, or call end_day when today is finished."))
            quiet += 1
            if quiet >= 3:
                obs = step(dict(tool="end_day", args={}))
                quiet = 0
            continue
        messages.append(dict(role="assistant", content=r.content))
        if not calls:
            quiet += 1
            if quiet >= 3:
                obs = step(dict(tool="end_day", args={}))
                quiet = 0
                messages.append(dict(role="user", content="No tool was used three times in a row, so the day was ended for you. " + json.dumps(_view(obs))))
            else:
                messages.append(dict(role="user", content="The work is not over. Use a tool, or call end_day when today is finished."))
            continue
        quiet = 0
        results = []
        for c in calls:
            obs = step(dict(tool=c.name, args=dict(c.input) if isinstance(c.input, dict) else {"_": "unparseable"}))
            results.append(dict(type="tool_result", tool_use_id=c.id, content=json.dumps(_view(obs))))
        messages.append(dict(role="user", content=results))
        if log:
            print(f"{log} {obs['now']} steps {len(actions)}", flush=True)
    if dead:
        stop = "error: " + dead[0]             # the live customer could not be reached: infrastructure
    elif not obs["done"] and stop == "done":
        stop = "step cap"
    return tenure.replay(task, actions, model=model, trial=trial, tape=env.sc.desk.tape if env.sc.desk else None, stop=stop,
                         seconds=round(time.time() - t0), usage=use, effort=None if plain[0] else EFFORT, endpoint_model=model, prompt=tenure.PROMPT)


def run_scenario(scenario, model, seed, load, err=None, max_steps=500, log=None):
    """The earlier runner: one run of day1 or quarter. Not used by v1."""
    sc = importlib.import_module(scenario)
    env = Office(sc, seed, load, err)
    obs = env.reset()
    tools = spec(env)
    system = [dict(type="text", text=sc.WORKSPACE + GUIDE)]
    messages = [dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    use = dict(input=0, cache_read=0, cache_write=0, output=0, calls=0)
    steps, quiet, stop, t0 = 0, 0, "done", time.time()
    while not obs["done"] and steps < max_steps:
        try:
            r = client().messages.create(model=model, max_tokens=8000, system=system, tools=tools, messages=messages,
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


if __name__ == "__main__":
    import tenure
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    res = run(tenure.task(sys.argv[2]), sys.argv[1], log=sys.argv[1])
    print(f"{sys.argv[1]} {sys.argv[2]}: reward {res['reward']:.2f}  stop {res['stop']}  steps {res['steps']}  {res['seconds']}s  {res['usage']}")
    for n, d in res["decisions"].items():
        print(f"  {n:<12} twin {d['bit']}  {d['action']:<28} ok {d['ok']}  reward {d['reward']:.2f}  checks {d['checks']}  gates {d['gates']}")
    if res["stop"].startswith("error"):
        raise SystemExit(1)
    print("saved", tenure.save(res))
