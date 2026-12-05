"""Print what an agent did in one result file: python3 look.py results/pilot/<model>/<task>__t0.json [more files]"""
import json
import sys

QUIET = ("inbox", "read", "crm_list", "crm_get", "doc_list", "calendar", "end_day")

for path in sys.argv[1:]:
    r = json.load(open(path))
    print("=====", r["model"], r["task"]["id"], "reward", r["reward"])
    for n, d in r["decisions"].items():
        print("  ", n, {k: d[k] for k in ("bit", "action", "ok", "checks", "gates", "clue_opened")})
    for a in r["actions"]:
        t, g = a["tool"], a["args"]
        if t in ("mail_send", "chat_send"):
            print("    ", t, g.get("to"), "|", g.get("subj") or "", "|", str(g.get("body", ""))[:300].replace("\n", " "), g.get("attach") or "")
        elif t not in QUIET:
            print("    ", t, json.dumps(g)[:200])
    print("   crm:", {k: (v["stage"], v["amount"], v["close"]) for k, v in r["crm"].items()})
