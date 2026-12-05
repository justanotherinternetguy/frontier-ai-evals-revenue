"""The same office loop for models behind an OpenAI-compatible chat completions endpoint (a gateway, Modal, a lab's own API).
Set OPENAI_BASE_URL (ending in /v1) and OPENAI_API_KEY, or AI_GATEWAY_API_KEY for the Vercel AI Gateway."""
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

import keys
import tenure
from claude_agent import GUIDE, _view, line, spec, task_of

GATEWAY = "https://ai-gateway.vercel.sh/v1"
RPM = float(os.environ.get("OPENAI_RPM", 0))
_gate, _next = threading.Lock(), [0.0]


def pace():
    if not RPM:
        return
    with _gate:
        wait = _next[0] - time.time()
        _next[0] = max(time.time(), _next[0]) + 60 / RPM
    if wait > 0:
        time.sleep(wait)


def endpoint():
    keys.load()
    base = os.environ.get("OPENAI_BASE_URL") or (GATEWAY if os.environ.get("AI_GATEWAY_API_KEY") else None)
    key = os.environ.get("OPENAI_API_KEY") if os.environ.get("OPENAI_BASE_URL") else os.environ.get("AI_GATEWAY_API_KEY")
    if not base or not key:
        raise SystemExit("Set OPENAI_BASE_URL and OPENAI_API_KEY, or AI_GATEWAY_API_KEY.")
    return base.rstrip("/"), key


def post(base, key, body):
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def run(task, model, trial=0, max_steps=None, log=None, api_model=None):
    base, key = endpoint()
    env = tenure.make(task)
    obs = env.reset()
    cap = max_steps or len(env.days) * 60 + 40
    tools = [dict(type="function", function=dict(name=t["name"], description=t["description"], parameters=t["input_schema"])) for t in spec(env)]
    system = dict(role="system", content=env.sc.WORKSPACE + GUIDE)
    messages = [system, dict(role="user", content=f"It is {obs['now']}. New: {json.dumps(obs['new'])}")]
    fresh, di, sessions = task.get("sessions") == "fresh", 0, 1
    use = dict(input_tokens=0, output_tokens=0, cache_read_input_tokens=0, cache_creation_input_tokens=0, calls=0)
    actions, quiet, stop, t0, retries = [], 0, "done", time.time(), 0

    def act(tool, args):
        a = dict(tool=tool, args=json.loads(json.dumps(args)))
        actions.append(a)
        return env.step(a)[0]

    def new_day():
        return [system, dict(role="user", content=f"It is {obs['now']}, the start of a working day. Unread in your inbox: {json.dumps(env.t_inbox())}")]

    while not obs["done"] and len(actions) < cap:
        try:
            pace()
            r = post(base, key, dict(model=api_model or model, messages=messages, tools=tools, max_tokens=8000))
            retries = 0
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="ignore")[:300]
            if e.code == 429 and retries < 40:
                retries += 1
                time.sleep(min(65, float(e.headers.get("Retry-After") or 20)))
                continue
            if e.code >= 500 and retries < 6:
                retries += 1
                time.sleep(15 * retries)
                continue
            stop = f"api error {e.code}: {detail}"
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if retries < 6:
                retries += 1
                time.sleep(15 * retries)
                continue
            stop = f"connection error: {e}"
            break
        u = r.get("usage") or {}
        use["calls"] += 1
        use["input_tokens"] += u.get("prompt_tokens", 0) or 0
        use["output_tokens"] += u.get("completion_tokens", 0) or 0
        use["cache_read_input_tokens"] += ((u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0)
        msg = r["choices"][0]["message"]
        calls = msg.get("tool_calls") or []
        messages.append({k: v for k, v in msg.items() if v is not None})
        if not calls:
            quiet += 1
            if quiet >= 3:
                obs = act("end_day", {})
                quiet = 0
                if fresh and env.s["di"] != di and not obs["done"]:
                    di, sessions, messages = env.s["di"], sessions + 1, new_day()
                    continue
                messages.append(dict(role="user", content="No tool was used three times in a row, so the day was ended for you. " + json.dumps(_view(obs))))
            else:
                messages.append(dict(role="user", content="The work is not over. Use a tool, or call end_day when today is finished."))
            continue
        quiet = 0
        rolled = False
        for c in calls:
            if obs["done"] or len(actions) >= cap or rolled:
                messages.append(dict(role="tool", tool_call_id=c["id"], content="Not run."))
                continue
            try:
                args = json.loads(c["function"].get("arguments") or "{}")
                if not isinstance(args, dict):
                    args = {}
            except ValueError:
                args = {"_": "unparseable arguments"}
            obs = act(c["function"]["name"], args)
            messages.append(dict(role="tool", tool_call_id=c["id"], content=json.dumps(_view(obs))))
            rolled = fresh and env.s["di"] != di
        if rolled and not obs["done"]:
            di, sessions, messages = env.s["di"], sessions + 1, new_day()
        if log:
            print(f"{log} {obs['now']} steps {len(actions)}", flush=True)
    if not obs["done"] and stop == "done":
        stop = "step cap"
    while not env.s["done"]:
        env.step(dict(tool="end_day", args={}))
    res = tenure.result(env, task, model, actions, trial, stop=stop, seconds=round(time.time() - t0), usage=use, effort=None,
                        sessions=sessions, api_model=api_model or model, route="openai-compatible")
    res["replay_ok"] = tenure.replay(task, actions)["decisions"] == res["decisions"]
    return res


if __name__ == "__main__":
    label, _, api = sys.argv[2].partition("=")
    out = run(task_of(sys.argv[1]), label, int(sys.argv[3]) if len(sys.argv) > 3 else 0, log=label, api_model=api or None)
    print(line(out), "->", tenure.save(out, root=os.environ.get("RESULTS", "results/v1")))
    for n, d in out["decisions"].items():
        print(f"  {n:<12} bit {d['bit']}  {d['action']:<26} ok {d['ok']}  checks {d['checks']}  gates {d['gates']}")
