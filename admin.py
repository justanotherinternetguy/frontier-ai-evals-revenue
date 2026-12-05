import json
import sys
import urllib.request

port, token, cmd = sys.argv[1], sys.argv[2], sys.argv[3]


def call(path, body):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "X-Admin": token})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


if cmd == "reset":
    out = call("/reset", dict(seed=int(sys.argv[4]), load=int(sys.argv[5])))
    print("reset", port, "at", out["obs"]["now"])
else:
    a = call("/admin", {})
    print(f"port {port}  score {a['score']}  steps {a['steps']}  clock {a['now'] // 60:02d}:{a['now'] % 60:02d}  done {a['done']}")
    for e in a["ledger"]:
        print(f"  {e['t'] // 60:02d}:{e['t'] % 60:02d}  {e['pts']:>6}  {e['key']:<20} {e['why']}")
    if cmd == "save":
        json.dump(a, open(sys.argv[4], "w"), indent=1)
