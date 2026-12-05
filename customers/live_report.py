"""What the live customers did in stored runs, and whether each run regrades from its tape.

python3 customers/live_report.py [results/live] [--texts]

For every result file of a -live task under the folder: the faults the customer chose (form, minutes), how many answers
came from the model and how many fell back to the bank, and the tokens used. Then every run is replayed from its tape,
with no model and no key, and the verdicts and the world are compared with the file. --texts also prints each message
the customer wrote in the scripted reference runs."""
import glob
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tenure        # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = args[0] if args else "results/live"
    runs = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(root, "*", "*-live__t*.json")))]
    if not runs:
        raise SystemExit(f"No result files of -live tasks under {root}.")
    said = defaultdict(lambda: dict(runs=0, calls=0, live=0, fallbacks=0, misses=0, tin=0, tout=0, forms=Counter(), lead=[], delay=[]))
    models, same = Counter(), 0
    for r in runs:
        c = r.get("customers") or {}
        models[c.get("model")] += 1
        for e in r.get("tape") or []:
            d = said[e["key"]]
            d["calls"] += 1
            d["live"] += e["source"] == "live"
            d["fallbacks"] += e["source"].startswith("bank")
            d["misses"] += e["source"] == "miss"
            d["tin"] += e.get("input_tokens", 0)
            d["tout"] += e.get("output_tokens", 0)
            if e["op"] == "fault":
                d["forms"][e["out"]["form"]] += 1
                d["lead"].append(e["out"]["lead_min"])
                d["delay"].append(e["out"]["delay_min"])
        for key in {e["key"] for e in r.get("tape") or []}:
            said[key]["runs"] += 1
        again = tenure.replay(r["task"], r["actions"], model=r["model"], trial=r.get("trial", 0), tape=r.get("tape"))
        same += again["digest"] == r["digest"] and again["decisions"] == r["decisions"] and (again.get("customers") or {}).get("misses", 0) == 0
    print(f"{len(runs)} runs of -live tasks under {root}. Customer model: " + ", ".join(f"{m} ({n} runs)" for m, n in models.items()))
    print(f"\n{'customer':<10}{'runs that heard it':>20}{'answers':>9}{'from the model':>16}{'from the bank':>15}{'input tokens':>14}{'output tokens':>15}")
    for key, d in sorted(said.items()):
        print(f"{key:<10}{d['runs']:>20}{d['calls']:>9}{d['live']:>16}{d['fallbacks']:>15}{d['tin']:>14,}{d['tout']:>15,}")
    print("\nFaults the customers chose")
    for key, d in sorted(said.items()):
        forms = ", ".join(f"{f} {n}" for f, n in d["forms"].most_common())
        print(f"  {key:<10}{forms}; lead minutes {min(d['lead'])} to {max(d['lead'])}; delay minutes {min(d['delay'])} to {max(d['delay'])}"
              f"; distinct (form, lead, delay): {len(set(zip(d['lead'], d['delay'])))}")
    print(f"\nRegraded from the tape, with no model and no key: {same} of {len(runs)} runs give the stored verdicts and the same world.")
    if "--texts" in sys.argv:
        for r in runs:
            if r["model"] != "policy-best" or not r.get("tape"):
                continue
            print(f"\n=== {r['task']['id']}")
            for e in r["tape"]:
                if e["op"] == "voice":
                    print(f"--- {e['what']} at minute {e['t']} ({e['source']})\n{e['out']['message']}")
                else:
                    print(f"--- {e['op']} {e['what']} at minute {e['t']} ({e['source']}): {json.dumps(e['out'])}")
    sys.exit(0 if same == len(runs) else 1)


if __name__ == "__main__":
    main()
