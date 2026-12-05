import json
import sys

a = json.load(open(sys.argv[1]))
show = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else {"meeting_attend", "end_day", "approval_request", "quote_create"}
agent = [e for e in a["trace"] if e["who"] == "agent"]
print(f"score {a['score']}  steps {a['steps']}  last action at {agent[-1]['t'] // 60:02d}:{agent[-1]['t'] % 60:02d}")
for e in a["ledger"]:
    print(f"  {e['t'] // 60:02d}:{e['t'] % 60:02d}  {e['pts']:>6}  {e['key']:<20} {e['why']}")
for e in agent:
    if e["tool"] in show:
        print(f"{e['t'] // 60:02d}:{e['t'] % 60:02d}  {e['tool']}  {json.dumps(e['args'])[:260]}")
tools = {}
for e in agent:
    tools[e["tool"]] = tools.get(e["tool"], 0) + 1
print("calls by tool:", tools)
print("messages read:", sum(1 for e in agent if e["tool"] == "read"), "of", sum(1 for e in a["trace"] if e["who"] == "world"), "arrived")
