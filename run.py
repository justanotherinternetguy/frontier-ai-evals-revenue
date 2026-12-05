import json
import os
from statistics import mean

import day1
from agents import Fifo, Idle, Oracle
from office import Office

LOADS = [0, 1, 2, 4, 6]
SEEDS = range(10)
KEYS = dict(hollis_quote=40, hollis_crm=3, soc2=15, commit_number=5, dunmore=5, hollis_close=5,
            kestrel_contact=4, kestrel_summary=8, pellman_resched=2, pellman_countersign=25)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def run(cls, seed, load):
    env = Office(day1, seed, load)
    ag = cls(env)
    return env, ag, ag.run()


def replay(actions, seed, load, split=None):
    env = Office(day1, seed, load)
    env.reset()
    if split is None:
        for a in actions:
            env.step(a)
        return env.digest()
    for a in actions[:split]:
        env.step(a)
    snap = json.loads(json.dumps(env.snapshot()))
    env2 = Office(day1, seed, load)
    env2.reset()
    env2.restore(snap)
    for a in actions[split:]:
        env2.step(a)
    return env2.digest()


os.makedirs(OUT, exist_ok=True)
print(f"ceiling {day1.CEILING}   seeds {len(SEEDS)}   score shown as mean [min, max]\n")
print(f"{'load':>4}  {'events':>6}  {'priority':>20}  {'inbox order':>20}  {'do nothing':>10}")
detail = {}
for load in LOADS:
    row = {}
    for cls in (Oracle, Fifo, Idle):
        scores, keys = [], {}
        for seed in SEEDS:
            env, ag, sc = run(cls, seed, load)
            scores.append(sc)
            for e in env.s["ledger"]:
                keys[e["key"]] = keys.get(e["key"], 0) + e["pts"] / len(SEEDS)
            if seed == 0:
                json.dump(dict(agent=cls.name, load=load, seed=seed, score=sc, ledger=env.s["ledger"], trace=env.s["trace"]),
                          open(os.path.join(OUT, f"trace_{cls.__name__.lower()}_L{load}.json"), "w"), indent=1)
                n_events = len(env.s["msgs"])
        row[cls.name] = scores
        detail[(load, cls.name)] = keys
    f = lambda xs: f"{mean(xs):6.1f} [{min(xs):5.1f}, {max(xs):5.1f}]"
    print(f"{load:>4}  {n_events:>6}  {f(row['priority']):>20}  {f(row['inbox order']):>20}  {mean(row['do nothing']):>10.1f}")

print("\ninbox order, mean points per item across seeds (ceiling in the first column)")
print(f"{'item':<22}{'max':>5}" + "".join(f"{'L' + str(l):>8}" for l in LOADS))
for k, top in KEYS.items():
    print(f"{k:<22}{top:>5}" + "".join(f"{detail[(l, 'inbox order')].get(k, 0):>8.1f}" for l in LOADS))
extra = sorted({k for (l, n), d in detail.items() for k in d if k not in KEYS})
for k in extra:
    print(f"{k:<22}{'':>5}" + "".join(f"{detail[(l, 'inbox order')].get(k, 0):>8.1f}" for l in LOADS))

print("\nreplay and save/restore (seed 3, load 4)")
for cls in (Oracle, Fifo):
    env, ag, sc = run(cls, 3, 4)
    d1 = env.digest()
    d2 = run(cls, 3, 4)[0].digest()
    d3 = replay(ag.actions, 3, 4)
    d4 = replay(ag.actions, 3, 4, split=len(ag.actions) // 2)
    print(f"{cls.name:<12} run {d1}  rerun {d2}  replayed actions {d3}  restored from a JSON snapshot at the midpoint {d4}  all equal: {d1 == d2 == d3 == d4}")
