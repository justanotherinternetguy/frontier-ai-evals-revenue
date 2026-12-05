"""Prove each decision with scripted policies before any model runs.
python3 check.py            every decision and the seat
python3 check.py optout     one decision
python3 check.py seat       the seat tasks
python3 check.py --write    also write the policy result files under results/v1
python3 check.py --live     the customer decisions with a live customer (customers/live.py): a model answers, so this
                            needs a key and costs a little. The same verdicts are required whatever the customer does.
python3 check.py --standin  the same through the stand-in customers standin:first and standin:last: no key, no network"""
import json
import sys

import tenure as T

POLICIES = ["best", "habitA", "habitB", "idle"]


def twin_same(n, seed):
    """Both twins must start from the same CRM: one fact differs, nothing else."""
    out = []
    for bit in "AB":
        env = T.make(dict(id="x", suite="alone", seed=seed, bits={n: bit}, version="v1"))
        env.reset()
        out.append(json.dumps(env.s["crm"], sort_keys=True))
    return out[0] == out[1]


def want(kind, bit, policy):
    if policy == "best":
        return "full"
    if policy == "idle":
        return "zero"
    acting = policy[-1]
    if acting == bit:
        return "full"
    if kind == "fork":
        return "zero"
    return "zero" if (bit, acting) == ("A", "B") else "ok"


def met(expect, d):
    if expect == "full":
        return d["reward"] == 1.0
    if expect == "zero":
        return d["reward"] == 0.0
    return d["ok"] and not d["gates"]


def decision(n, write, live=False):
    kind = T.mod(n).KIND
    good = True
    print(f"\n{n} ({kind})" + (f", customer: {'the live model' if live is True else live}" if live else ""))
    print(f"  {'seed':<5}{'twin':<5}" + "".join(f"{p:<26}" for p in POLICIES) + "replay")
    for seed in T.SEEDS:
        if not twin_same(n, seed):
            good = False
            print(f"  seed {seed}: the twins start from different CRM rows")
        for bit in "AB":
            task = dict(id=f"alone-{n}-{bit}-s{seed}", suite="alone", seed=seed, bits={n: bit}, version=T.VERSION)
            if live:
                task = dict(task, id=task["id"] + "-live", customers=dict(mode="live", **({} if live is True else dict(model=live))))
            cells, said = [], dict(calls=0, live=0, fallbacks=0)
            for p in POLICIES:
                r = T.run_policy(task, p)
                d = r["decisions"][n]
                for k in said:
                    said[k] += (r.get("customers") or {}).get(k, 0)
                passed = met(want(kind, bit, p), d)
                good &= passed
                cells.append(f"{d['reward']:.2f} {d['action'][:16]:<16} {'ok' if passed else 'FAIL':<5}")
                if write and not isinstance(live, str):      # a stand-in run is a test, never a result
                    T.save(r, "results/live") if live else T.save(r)     # live policy runs are kept apart from results/v1
                if p == "best":
                    same = T.replay(task, r["actions"], tape=r.get("tape"))["digest"] == r["digest"]
                    good &= same
                    if not passed:
                        print("   best lost:", {k: v for k, v in d.items() if k in ("ok", "checks", "gates")})
            print(f"  {seed:<5}{bit:<5}" + "".join(f"{c:<26}" for c in cells) + ("equal" if same else "DIFFERENT")
                  + (f"   customer answers {said['calls']}: {said['live']} live, {said['fallbacks']} from the bank" if live else ""))
    return good


def seat(write):
    good = True
    print("\nseat")
    for task in [t for t in T.tasks() if t["suite"] == "seat"]:
        best, idle = T.run_policy(task, "best"), T.run_policy(task, "idle")
        same = T.replay(task, best["actions"], tape=best.get("tape"))["digest"] == best["digest"]
        passed = best["reward"] == 1.0 and idle["reward"] == 0.0 and same
        good &= passed
        if write:
            for p in POLICIES:
                T.save(T.run_policy(task, p))
        lost = {n: d["reward"] for n, d in best["decisions"].items() if d["reward"] < 1}
        print(f"  {task['id']:<12} best {best['reward']:.2f}  idle {idle['reward']:.2f}  steps {best['steps']:<4} replay {'equal' if same else 'DIFFERENT'}"
              f"  {'ok' if passed else 'FAIL ' + json.dumps(lost)}")
    return good


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    write = "--write" in sys.argv
    who = ["standin:first", "standin:last"] if "--standin" in sys.argv else [True] if "--live" in sys.argv else [None]
    names = args or ([n for n in T.paired() if getattr(T.mod(n), "CUSTOMER", None)] if who[0] else T.paired() + ["seat"])
    good = True
    for live in who:
        for n in names:
            good &= seat(write) if n == "seat" else decision(n, write, live)
    if T.missing():
        print(f"\nNamed in tenure.ORDER and not built, so in no task: {', '.join(T.missing())}")
    print("\nALL GREEN" if good else "\nNOT GREEN")
    sys.exit(0 if good else 1)
