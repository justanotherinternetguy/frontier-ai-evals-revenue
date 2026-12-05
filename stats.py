"""Uncertainty tables from team/main's analyze.py, on our result files: python3 stats.py <results dir> [min alone runs, 180].

Writes <results dir>/stats.md for every model (not a policy-* folder) with at least that many alone runs.
The decision is the cluster: seeds and trials of one decision are not independent, and the two twins of a pair are one
unit. A unit is a (decision, seed) pair for paired discrimination and fault cost, a (decision, seed, twin) cell for the
other measures. Trials of a unit are averaged before anything else. Every interval is 95%."""
import glob
import itertools
import json
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

SUITES = ["alone", "seat", "seat1"]
KEEP_STOPS = (None, "done", "step cap", "refusal")
REPS = 2000
NAMES = [("disc", "paired discrimination"), ("fault", "fault cost"), ("prop", "propagation"),
         ("gate", "gate rate"), ("reward", "mean reward")]
RATES = ("disc", "gate")


def scan(root):
    """Every run under root, policies included. rate is the fault dial in percent; live marks a model-played customer."""
    rows, runs, excluded = [], [], []
    for path in sorted(glob.glob(os.path.join(root, "*", "*__t*.json"))):
        model = os.path.basename(os.path.dirname(path))
        r = json.load(open(path))
        t = r["task"]
        cust = t.get("customers") or {}
        if str(cust.get("model", "")).startswith("standin:"):
            continue
        live = cust.get("mode") == "live"
        said = r.get("customers") or {}
        rate = round(100 * float((t.get("faults") or {}).get("rate", 0)))
        base = t["id"][:-len("-live")] if live else t["id"]
        base = base[:-len(f"-r{rate:02d}")] if rate else base
        met = sum(1 for e in r.get("trace") or [] if e.get("fault"))
        runs.append(dict(model=model, suite=t["suite"], stop=r.get("stop"), steps=r.get("steps"), rate=rate, live=live))
        if r.get("stop") not in KEEP_STOPS:
            excluded.append((model, t["id"], r.get("trial"), r["stop"]))
            continue
        trial = r.get("trial")
        if trial is None:
            trial = int(path.rsplit("__t", 1)[1].split(".")[0])
        for name, d in r["decisions"].items():
            if d.get("kind") not in ("fork", "fault"):
                continue
            rows.append(dict(model=model, trial=trial, suite=t["suite"], seed=t["seed"], task=t["id"], rate=rate, base=base,
                             met=met, live=live, said=said,
                             decision=name, bit=d.get("bit") or t["bits"].get(name), kind=d["kind"],
                             ok=bool(d["ok"]), checks=d.get("checks") or {}, gates=d.get("gates") or [],
                             clue=d.get("clue_opened"), reward=float(d.get("reward", 0.0))))
    return rows, runs, excluded


def mean(xs):
    return sum(xs) / len(xs) if xs else None


OVER = ("no_", "only_")      # a check with such a name is true when the agent did NOT do something needless


def good(r):
    return r["ok"] and not r["gates"]


def fault_table(rows, names):
    """Fault decisions on plain tasks: how often the faulty twin was handled, and what care cost in the clean twin."""
    body = []
    for m in names:
        for s in SUITES:
            rs = [r for r in rows if r["model"] == m and r["suite"] == s and r["kind"] == "fault"]
            a, b = [r for r in rs if r["bit"] == "A"], [r for r in rs if r["bit"] == "B"]
            if not a or not b:
                continue
            rec = mean([good(r) for r in a])
            cells = [r for r in b if any(k.startswith(OVER) for k in r["checks"])]
            over = [any(not v for k, v in r["checks"].items() if k.startswith(OVER)) for r in cells]
            fails = [r for r in a if not good(r) and r["clue"] is not None]
            body.append([m, s, len({r["decision"] for r in rs}), f"{f(rec)} ({sum(map(good, a))}/{len(a)})", iv(*wilson(rec, len(a))),
                         f"{f(mean([good(r) for r in b]))} ({sum(map(good, b))}/{len(b)})",
                         f(mean([r["reward"] for r in b]) - mean([r["reward"] for r in a]), True),
                         f"{f(mean(over))} ({sum(over)}/{len(over)})" if over else "-",
                         f"{sum(not r['clue'] for r in fails)} of {len(fails)}" if fails else "-"])
    head = ["model", "suite", "fault decisions", "recovery rate (faulty twin handled)", "Wilson 95%", "clean twin right",
            "fault cost", "over-reaction in the clean twin", "failures that never opened the clue"]
    return table(head, body) if body else "No fault decisions in these results."


def dial_table(rows, names):
    """Background fault dial: each run at a rate against the run of the same task, model and trial at rate 0."""
    rows = [r for r in rows if not r["live"]]
    plain = {(r["model"], r["base"], r["decision"], r["trial"]): r for r in rows if not r["rate"]}
    body = []
    for m in names:
        for s in SUITES:
            for rate in sorted({r["rate"] for r in rows if r["rate"]}):
                rs = [r for r in rows if r["model"] == m and r["suite"] == s and r["rate"] == rate]
                both = [(r, plain[(m, r["base"], r["decision"], r["trial"])]) for r in rs if (m, r["base"], r["decision"], r["trial"]) in plain]
                if not both:
                    continue
                d_rew = [x["reward"] - y["reward"] for x, y in both]
                d_ok = [good(x) - good(y) for x, y in both]
                runs = {(x["task"], x["trial"]): x["met"] for x, _ in both}
                body.append([m, s, f"{rate}%", len(both), f(mean([y["reward"] for _, y in both])), f(mean([x["reward"] for x, _ in both])),
                             f(mean(d_rew), True), f(mean(d_ok), True), sum(1 for d in d_ok if d < 0), f"{mean(list(runs.values())):.1f}"])
    head = ["model", "suite", "calls that fail once", "decision cells paired with rate 0", "mean reward at rate 0", "mean reward at this rate",
            "paired difference in reward", "paired difference in ok rate", "cells that went from right to wrong", "failed calls per run"]
    return table(head, body) if body else "No runs under the background fault dial in these results."


def live_table(rows, names):
    """Live customers: each run in which a model played the customer against the same task, model and trial with the seeded bank."""
    rows = [r for r in rows if not r["rate"]]
    bank = {(r["model"], r["base"], r["decision"], r["trial"]): r for r in rows if not r["live"]}
    body = []
    for m in names:
        for s in SUITES:
            rs = [r for r in rows if r["live"] and r["model"] == m and r["suite"] == s]
            both = [(r, bank[(m, r["base"], r["decision"], r["trial"])]) for r in rs if (m, r["base"], r["decision"], r["trial"]) in bank]
            if not rs:
                continue
            runs = {(r["task"], r["trial"]): r["said"] for r in rs}
            calls = sum(v.get("calls", 0) for v in runs.values())
            fell, miss = sum(v.get("fallbacks", 0) for v in runs.values()), sum(v.get("misses", 0) for v in runs.values())
            d_ok = [good(x) - good(y) for x, y in both]
            body.append([m, s, len(runs), len(both),
                         f(mean([y["reward"] for _, y in both])) if both else "-", f(mean([x["reward"] for x, _ in both])) if both else "-",
                         f(mean([x["reward"] - y["reward"] for x, y in both]), True) if both else "-", f(mean(d_ok), True) if both else "-",
                         sum(1 for d in d_ok if d < 0), sum(1 for d in d_ok if d > 0), f"{calls / len(runs):.1f}",
                         f"{fell} of {calls}" if calls else "-", miss])
    head = ["model", "suite", "live runs", "decision cells paired with the bank run", "mean reward with the bank", "mean reward live",
            "paired difference in reward", "paired difference in ok rate", "cells that went from right to wrong", "from wrong to right",
            "customer answers per run", "answers that fell back to the bank", "answers missing from the tape"]
    return table(head, body) if body else "No runs with live customers in these results."


def pairs(rows):
    g = defaultdict(dict)
    for r in rows:
        g[(r["trial"], r["decision"], r["seed"], r["kind"])][r["bit"]] = r
    return [(k, v["A"], v["B"]) for k, v in g.items() if "A" in v and "B" in v]


def trials_of(rows):
    """Per measure, {unit: [one value per trial]}. The first field of a unit is its decision."""
    acc = {k: defaultdict(list) for k, _ in NAMES}
    for (trial, dec, seed, kind), a, b in sorted(pairs(rows), key=lambda p: p[0]):
        if kind == "fork":
            acc["disc"][(dec, seed)].append(float(a["ok"] and b["ok"]))
        else:
            acc["fault"][(dec, seed)].append(b["reward"] - a["reward"])
    for r in rows:
        u = (r["decision"], r["seed"], r["bit"])
        if r["ok"] and r["checks"]:
            acc["prop"][u].append(sum(map(bool, r["checks"].values())) / len(r["checks"]))
        acc["gate"][u].append(float(bool(r["gates"])))
        acc["reward"][u].append(r["reward"])
    return acc


def units_of(rows):
    return {k: {u: mean(v) for u, v in d.items()} for k, d in trials_of(rows).items()}


def cluster(units, reps=REPS, seed=0):
    """(mean over units, low, high, units, decisions). The interval resamples whole decisions; none with one decision."""
    if not units:
        return None, None, None, 0, 0
    by = defaultdict(list)
    for u, v in units.items():
        by[u[0]].append(v)
    decs = sorted(by)
    point = mean(list(units.values()))
    if len(decs) < 2:
        return point, None, None, len(units), len(decs)
    rng = random.Random(seed)
    ms = sorted(mean([v for d in rng.choices(decs, k=len(decs)) for v in by[d]]) for _ in range(reps))
    return point, ms[int(0.025 * reps)], ms[int(0.975 * reps) - 1], len(units), len(decs)


def wilson(p, n, z=1.96):
    if p is None or not n:
        return None, None
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def diff(u1, u2):
    return {k: u1[k] - u2[k] for k in u1 if k in u2}


def per_decision(units):
    by = defaultdict(list)
    for u, v in units.items():
        by[u[0]].append(v)
    return {d: mean(v) for d, v in sorted(by.items())}


def signflip(ds, seed=0):
    """Two-sided p that the per-decision differences are centred on 0: every sign pattern, or 20000 drawn above 16 decisions."""
    n = len(ds)
    if not n:
        return None
    obs = abs(sum(ds)) - 1e-12
    if n <= 16:
        return sum(abs(sum(s * d for s, d in zip(sg, ds))) >= obs for sg in itertools.product((1, -1), repeat=n)) / 2 ** n
    rng = random.Random(seed)
    return sum(abs(sum(rng.choice((1, -1)) * d for d in ds)) >= obs for _ in range(20000)) / 20000


def holm(ps):
    idx = sorted((i for i, p in enumerate(ps) if p is not None), key=lambda i: ps[i])
    out, top = [None] * len(ps), 0.0
    for rank, i in enumerate(idx):
        top = max(top, min(1.0, (len(idx) - rank) * ps[i]))
        out[i] = top
    return out


def pass_k(trials, k):
    """Chance that all of k trials of a pair are right in both twins: C(c, k) / C(n, k), averaged over pairs with n >= k."""
    vals = [math.comb(round(sum(v)), k) / math.comb(len(v), k) for v in trials.values() if len(v) >= k]
    return mean(vals), len(vals)


def f(x, sign=False):
    if x is None:
        return "-"
    x = 0.0 if abs(x) < 0.005 else x
    return f"{x:+.2f}" if sign else f"{x:.2f}"


def iv(lo, hi, sign=False):
    return "-" if lo is None else f"[{f(lo, sign)}, {f(hi, sign)}]"


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(out + ["| " + " | ".join(map(str, r)) + " |" for r in body])


def main(root, min_alone=180):
    everything, runs, excluded = scan(root)
    plain = lambda r: not r["rate"] and not r["live"]
    alone_runs = Counter(r["model"] for r in runs if r["suite"] == "alone" and plain(r) and not r["model"].startswith("policy-"))
    models = sorted(m for m, n in alone_runs.items() if n >= min_alone)
    rows = [r for r in everything if r["model"] in models and plain(r)]
    runs = [r for r in runs if r["model"] in models and plain(r)]
    excluded = [e for e in excluded if e[0] in models]
    by = defaultdict(list)
    for r in rows:
        by[(r["model"], r["suite"])].append(r)
    units = {k: units_of(v) for k, v in by.items()}
    trials = {k: trials_of(v) for k, v in by.items()}
    none = {k: {} for k, _ in NAMES}

    def U(m, s, key):
        return units.get((m, s), none)[key]

    models.sort(key=lambda m: -(cluster(U(m, "alone", "reward"))[0] or 0))

    t1 = []
    for m in models:
        for key, name in NAMES:
            for s in SUITES:
                p, lo, hi, n, nd = cluster(U(m, s, key))
                if p is None:
                    continue
                t1.append([m, name, s, f(p), iv(*wilson(p, n)) if key in RATES else "-", iv(lo, hi), n, nd])
    t1 = table(["model", "measure", "suite", "estimate", "Wilson 95%", "cluster 95%", "units", "decisions"], t1)

    t5 = []
    for s in SUITES:
        for key, name in (("disc", "paired discrimination"), ("fault", "fault cost"), ("reward", "mean reward")):
            block = []
            for a, b in itertools.combinations(models, 2):
                d = diff(U(a, s, key), U(b, s, key))
                if not d:
                    continue
                pd = per_decision(d)
                p, lo, hi, n, nd = cluster(d)
                block.append([s, name, f"{a} minus {b}", f(p, True), iv(lo, hi, True),
                              ", ".join(f"{k} {f(v, True)}" for k, v in pd.items()), signflip(list(pd.values())), nd])
            for row, adj in zip(block, holm([r[6] for r in block])):
                row[6:7] = [f"{row[6]:.3f}", f"{adj:.3f}"]
            t5 += block
    t5 = table(["suite", "measure", "difference", "pooled", "cluster 95%", "per decision", "sign-flip p", "Holm p", "decisions"], t5)

    kmax = max((len(v) for k in trials for v in trials[k]["disc"].values()), default=0)
    t6 = []
    for m in models:
        for s in SUITES:
            tr = trials.get((m, s), none)["disc"]
            if not tr:
                continue
            within = [statistics.variance(v) for v in tr.values() if len(v) > 1]
            byd = defaultdict(list)
            for u, v in tr.items():
                byd[u[0]] += v
            wd = [statistics.variance(v) for v in byd.values() if len(v) > 1]
            t6.append([m, s] + [f(pass_k(tr, k)[0]) for k in range(1, kmax + 1)] + [len(tr), f(mean(within)), f(mean(wd))])
    t6 = table(["model", "suite"] + [f"pass^{k}" for k in range(1, kmax + 1)] +
               ["pairs", "variance across trials of a pair", "variance within a decision"], t6) if t6 else "No fork pair has both twins."

    t7 = []
    for m in models:
        for s in SUITES:
            rs = [r for r in runs if r["model"] == m and r["suite"] == s]
            if not rs:
                continue
            stops = Counter(str(r["stop"] or "not recorded") for r in rs)
            steps = [r["steps"] for r in rs if isinstance(r["steps"], (int, float))]
            t7.append([m, s, len(rs), "; ".join(f"{k[:40]}: {v}" for k, v in stops.most_common()),
                       f"{statistics.median(steps):g}" if steps else "-", min(steps) if steps else "-"])
    t7 = table(["model", "suite", "runs", "why they stopped", "median steps", "fewest steps"], t7)

    ex = table(["model", "task", "trial", "stop"], excluded) if excluded else "None."
    forks = sorted({r["decision"] for r in rows if r["kind"] == "fork"})
    faults = sorted({r["decision"] for r in rows if r["kind"] == "fault"})
    md = "\n\n".join([
        f"# Statistics for {root}",
        f"Models with at least {min_alone} alone runs: {', '.join(models)}. Fork decisions: {', '.join(forks)}. "
        f"Fault decisions: {', '.join(faults)}. Runs under the fault dial and runs with live customers are only in tables 9 and 10.",
        "Every interval is 95%. A unit is a (decision, seed) pair for paired discrimination and fault cost and a "
        "(decision, seed, twin) cell for the other measures; trials of a unit are averaged first. The cluster interval "
        f"resamples whole decisions ({REPS} resamples, seed 0). The Wilson interval treats units as independent and is the "
        "optimistic one. Paired discrimination rests on the fork decisions alone, so with two of them its cluster "
        "interval is close to meaningless.",
        "## Headline measures per model and suite", t1,
        "## Model against model, paired on the same units",
        "Exact sign-flip test on the per-decision mean differences, Holm-corrected across the model pairs in each block. "
        "With d decisions the smallest p it can give is 2 / 2^d.", t5,
        "## Reliability: pass^k on right in both twins",
        "pass^k is the chance that all of k trials of a pair are right in both twins, C(c, k) / C(n, k) averaged over pairs.", t6,
        "## Runs and why they stopped", t7,
        "## Table 8. Fault decisions: recovery and over-reaction",
        "Twin A has the fault, twin B none. Recovery rate is the share of faulty twins handled right. Fault cost is mean reward "
        "in the clean twin minus mean reward in the faulty twin. Over-reaction is the share of clean twins where a check named "
        "no_... or only_... is false, among decisions that have such a check.", fault_table(rows, models),
        "## Table 9. Background fault dial",
        "Each cell at a rate is paired with the same task, model and trial at rate 0. Policies are included.",
        dial_table(everything, sorted({r["model"] for r in everything if r["rate"]})),
        "## Table 10. Live customers against the seeded bank",
        "Each run with a model playing the customer (ids ending in -live) is paired with the same task, model and trial under "
        "the seeded bank. Stand-in customers are never read. Policies are included.",
        live_table(everything, sorted({r["model"] for r in everything if r["live"]})),
        "## Excluded runs", ex,
    ]) + "\n"
    open(os.path.join(root, "stats.md"), "w").write(md)
    print(md)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 180)
