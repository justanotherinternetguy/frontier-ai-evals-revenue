"""Drive the office with any model behind an OpenAI-compatible chat endpoint (vLLM, Modal, a provider)."""
import json
import os
import sys
import urllib.request

import day1
from office import TOOLS, Office

ENV = os.path.expanduser("~/.tenure.env")
if os.path.exists(ENV):
    for line in open(ENV):
        k, sep, v = line.strip().partition("=")
        if sep and k and not k.startswith("#"):
            os.environ.setdefault(k, v.strip().strip('"'))

S, I, N, O, A ={"type": "string"}, {"type": "integer"}, {"type": "number"}, {"type": "object"}, {"type": "array", "items": {"type": "string"}}
PROPS = dict(
    inbox=({}, []), read=({"id": S}, ["id"]),
    mail_send=({"to": S, "subj": S, "body": S, "attach": A}, ["to", "subj", "body"]),
    chat_send=({"to": S, "body": S}, ["to", "body"]),
    crm_list=({}, []), crm_get=({"deal": S}, ["deal"]), crm_update=({"deal": S, "fields": O}, ["deal", "fields"]),
    quote_create=({"deal": S, "seats": I, "discount": N}, ["deal", "seats", "discount"]),
    approval_request=({"deal": S, "level": S, "discount": N}, ["deal", "level", "discount"]),
    doc_list=({}, []), doc_read=({"name": S}, ["name"]), calendar=({}, []),
    meeting_attend=({"id": S, "questions": A}, ["id"]), wait=({"minutes": I}, ["minutes"]), end_day=({}, []),
)
SPEC = [dict(type="function", function=dict(name=k, description=TOOLS[k]["doc"],
                                            parameters=dict(type="object", properties=p, required=r)))
        for k, (p, r) in PROPS.items()]


def chat(messages):
    body = dict(model=os.environ["LLM_MODEL"], messages=messages, tools=SPEC, temperature=0)
    req = urllib.request.Request(os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "none")})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["choices"][0]["message"]


def run(seed, load, max_steps=400):
    env = Office(day1, seed, load)
    obs = env.reset()
    messages = [dict(role="system", content=day1.WORKSPACE + "\nUse the tools. Each tool result shows the time and what has newly arrived."),
                dict(role="user", content="It is 08:00. " + json.dumps(obs["new"]))]
    steps = 0
    while not obs["done"] and steps < max_steps:
        m = chat(messages)
        messages.append(m)
        calls = m.get("tool_calls") or []
        if not calls:
            messages.append(dict(role="user", content="The day is not over. Use a tool, or end_day."))
            steps += 1
            continue
        for c in calls:
            try:
                args = json.loads(c["function"]["arguments"] or "{}")
            except ValueError:
                args = {"_": "unparseable"}
            obs, _, _, _ = env.step(dict(tool=c["function"]["name"], args=args))
            steps += 1
            messages.append(dict(role="tool", tool_call_id=c["id"], content=json.dumps(dict(now=obs["now"], result=obs["result"], new=obs["new"], done=obs["done"]))))
    return env, steps


if __name__ == "__main__":
    seed, load = int(sys.argv[1]), int(sys.argv[2])
    env, steps = run(seed, load)
    print(f"model {os.environ['LLM_MODEL']}  seed {seed}  load {load}  score {env.score()} of {day1.CEILING}  steps {steps}  clock {env.s['now']}")
    for e in env.s["ledger"]:
        print(f"  {e['t'] // 60:02d}:{e['t'] % 60:02d}  {e['pts']:>6}  {e['key']:<20} {e['why']}")
