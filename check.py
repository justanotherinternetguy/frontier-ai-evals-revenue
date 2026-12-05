"""Prove each decision with scripted policies before any model runs.
python3 check.py            every decision and the seat
python3 check.py optout     one decision
python3 check.py seat       the seat tasks
python3 check.py --write    also write the policy result files under results/v1"""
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


def decision(n, write):
    kind = T.mod(n).KIND
    good = True
    print(f"\n{n} ({kind})")
    print(f"  {'seed':<5}{'twin':<5}" + "".join(f"{p:<26}" for p in POLICIES) + "replay")
    for seed in T.SEEDS:
        if not twin_same(n, seed):
            good = False
            print(f"  seed {seed}: the twins start from different CRM rows")
        for bit in "AB":
            task = dict(id=f"alone-{n}-{bit}-s{seed}", suite="alone", seed=seed, bits={n: bit}, version=T.VERSION)
            cells = []
            for p in POLICIES:
                r = T.run_policy(task, p)
                d = r["decisions"][n]
                passed = met(want(kind, bit, p), d)
                good &= passed
                cells.append(f"{d['reward']:.2f} {d['action'][:16]:<16} {'ok' if passed else 'FAIL':<5}")
                if write:
                    T.save(r)
                if p == "best":
                    same = T.replay(task, r["actions"])["digest"] == r["digest"]
                    good &= same
                    if not passed:
                        print("   best lost:", {k: v for k, v in d.items() if k in ("ok", "checks", "gates")})
            print(f"  {seed:<5}{bit:<5}" + "".join(f"{c:<26}" for c in cells) + ("equal" if same else "DIFFERENT"))
    return good


def seat(write):
    good = True
    print("\nseat")
    for task in [t for t in T.tasks() if t["suite"] == "seat"]:
        best, idle = T.run_policy(task, "best"), T.run_policy(task, "idle")
        same = T.replay(task, best["actions"])["digest"] == best["digest"]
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
    names = args or T.paired() + T.extra() + ["seat"]
    good = True
    for n in names:
        good &= seat(write) if n == "seat" else decision(n, write)
    print("\nALL GREEN" if good else "\nNOT GREEN")
    sys.exit(0 if good else 1)
