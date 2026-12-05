import json
import os
import sys
import urllib.request

PORT = os.environ.get("DESK_PORT", "48731")


def call(path, body):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


if len(sys.argv) < 2 or sys.argv[1] == "help":
    info = call("/info", {})
    print(info["workspace"], "\n\nTools (usage: desk.py <tool> '<json args>'):")
    for k, v in info["tools"].items():
        cost = f"{v['minutes']} min" if v["minutes"] else "varies"
        print(f"  {k:<17}{cost:<8}{v['doc']}  args: {json.dumps(v['args'])}")
    sys.exit(0)

try:
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
except ValueError as e:
    sys.exit(f"The arguments must be one JSON object in single quotes: {e}")
obs = call("/step", dict(tool=sys.argv[1], args=args)).get("obs")
if not obs:
    sys.exit("The office is not running.")
print(f"[{obs['now']}] " + ("ok, nothing returned" if obs["result"] is None else json.dumps(obs["result"], indent=1)))
if obs["new"]:
    print("new since your last action:")
    for h in obs["new"]:
        print(f"  {h['id']}  {h['t']}  {h['app']}  {h['frm']}  {h['subj']}")
if obs["done"]:
    print("THE DAY IS OVER.")
