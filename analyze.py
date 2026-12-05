"""Tables, figure and summary from result files: python3 analyze.py <results dir>.

How uncertainty is reported (issue #19). The decision is the cluster: seeds and trials of one decision are not
independent, and the two twins of a pair are one unit. A unit is the smallest thing that is measured once per model:
a (decision, seed) pair for paired discrimination and fault cost, a (decision, seed, twin) cell for the other
measures. Trials of a unit are averaged before anything else. Every interval is 95%.

- cluster interval: whole decisions are resampled with replacement, with their seeds and trials inside.
- Wilson interval: for rates, on the number of units, as if units were independent. It is the optimistic bound.
- differences (alone minus seat, model minus model) are taken unit by unit before they are averaged.
- model against model: exact sign-flip test on the per-decision mean differences, Holm-corrected across the pairs."""
import glob
import itertools
import json
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

import tenure

POLICIES = ["policy-best", "policy-habitA", "policy-habitB", "policy-idle"]
SUITES = ["alone", "seat"]
# kept and scored on the actions taken: every way a run can end that is the model's own doing, and a transcript that
# outgrew the context window. Left out and listed: runs the infrastructure cut short ("error: ...")
KEEP_STOPS = (None, "done", "step cap", "refusal", "context limit")
FORKS = sum(tenure.mod(n).KIND == "fork" for n in tenure.paired())
REPS = 2000
NAMES = [("disc", "paired discrimination"), ("fault", "fault cost"), ("prop", "propagation"),
         ("gate", "gate rate"), ("reward", "mean reward")]
RATES = ("disc", "gate")


def scan(root):
    """Every run under root: (decision rows, runs, excluded). A row's rate is the background fault dial in percent, 0 for a
    plain task. live is true for a run whose customers were played by a model (customers/live.py); said is what they answered."""
    rows, runs, excluded = [], [], []
    for path in sorted(glob.glob(os.path.join(root, "*", "*__t*.json"))):
        r = json.load(open(path))
        model = r.get("model") or os.path.basename(os.path.dirname(path))
        t = r["task"]
        cust = t.get("customers") or {}
        if str(cust.get("model", "")).startswith("standin:"):
            continue                    # a stand-in customer is a test double, never a result
        live = cust.get("mode") == "live"
        said = r.get("customers") or {}
        rate = round(100 * float((t.get("faults") or {}).get("rate", 0)))
        base = t["id"][:-len("-live")] if live else t["id"]
        base = base[:-len(f"-r{rate:02d}")] if rate else base
        met = sum(1 for e in r.get("trace") or [] if e.get("fault"))
        runs.append(dict(model=model, suite=t["suite"], stop=r.get("stop"), steps=r.get("steps"), rate=rate, met=met, live=live))
        if r.get("stop") not in KEEP_STOPS:
            excluded.append((model, t["id"], r.get("trial"), r["stop"]))
            continue
        trial = r.get("trial")
        if trial is None:
            trial = int(path.rsplit("__t", 1)[1].split(".")[0])
        for name, d in r["decisions"].items():
            if d.get("kind") not in ("fork", "fault"):
                continue
            rows.append(dict(model=model, trial=trial, suite=t["suite"], seed=t["seed"], task=t["id"], rate=rate, base=base, met=met,
                             live=live, said=said,
                             decision=name, bit=d.get("bit") or t["bits"].get(name), kind=d["kind"],
                             ok=bool(d["ok"]), checks=d.get("checks") or {}, gates=d.get("gates") or [],
                             clue=d.get("clue_opened"), reward=float(d.get("reward", 0.0)),
                             task_reward=float(r.get("reward", 0.0))))
    return rows, runs, excluded


def load(root):
    """The plain tasks only. Runs under the background fault dial and runs with live customers are kept out of every
    headline table."""
    rows, runs, excluded = scan(root)
    return [r for r in rows if not r["rate"] and not r["live"]], [r for r in runs if not r["rate"] and not r["live"]], excluded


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
    """Live customers: each run in which a model played the customer against the run of the same task, model and trial
    with the seeded bank. Only decisions that have a customer differ, so only cells whose run heard a customer count."""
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


def detectable(n):
    """Smallest gap between two models that n independent pass/fail pairs resolve: alpha 0.05 two-sided, power 0.8,
    pass rate near 0.5, models correlated at 0.5 (variance of the paired difference 0.25)."""
    return math.sqrt(7.84 * 0.25 / n) if n else None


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


def main(root):
    rows, runs, excluded = load(root)
    all_models = sorted({r["model"] for r in rows})
    policies = [p for p in POLICIES if p in all_models] + [m for m in all_models if m.startswith("policy-") and m not in POLICIES]
    by = defaultdict(list)
    for r in rows:
        by[(r["model"], r["suite"])].append(r)
    units = {k: units_of(v) for k, v in by.items()}
    trials = {k: trials_of(v) for k, v in by.items()}
    none = {k: {} for k, _ in NAMES}

    def U(m, s, key):
        return units.get((m, s), none)[key]

    models = [m for m in all_models if not m.startswith("policy-")] or list(policies)
    models.sort(key=lambda m: -(cluster(U(m, "alone", "reward"))[0] or cluster(U(m, "seat", "reward"))[0] or 0))

    forks = sorted({r["decision"] for r in rows if r["kind"] == "fork"})
    faults = sorted({r["decision"] for r in rows if r["kind"] == "fault"})
    n_pairs = len({(r["decision"], r["seed"]) for r in rows if r["kind"] == "fork"})
    count = lambda n, word: f"{n} {word}" + ("" if n == 1 else "s")
    gap = lambda n: f"about {f(detectable(n))}" if detectable(n) <= 1 else "none, since even a gap of 1.00 is too small"
    size = (f"Design size: {count(len(forks), 'fork decision')} ({', '.join(forks) or 'none'}), {count(len(faults), 'fault decision')} "
            f"({', '.join(faults) or 'none'}), {count(n_pairs, 'fork pair')} (decision x seed). ")
    if forks:
        size += (f"Smallest gap between two models that paired discrimination can resolve at this size: "
                 f"{gap(n_pairs)} if seeds of a decision were independent ({count(n_pairs, 'unit')}), "
                 f"{gap(len(forks))} if they move together ({count(len(forks), 'unit')}). The truth lies between. "
                 "That is at 80% power, alpha 0.05, a pass rate near one half and models correlated at 0.5; "
                 "a 20 point gap needs about 49 independent pairs.")

    t1, t1b = [], []
    for m in models:
        for key, name in NAMES:
            for s in SUITES:
                p, lo, hi, n, nd = cluster(U(m, s, key))
                if p is None:
                    continue
                t1.append([m, name, s, f(p), iv(*wilson(p, n)) if key in RATES else "-", iv(lo, hi), n, nd])
            p, lo, hi, n, nd = cluster(diff(U(m, "alone", key), U(m, "seat", key)))
            if p is not None:
                t1b.append([m, name, f(p, True), iv(lo, hi, True), n, nd])
    t1 = table(["model", "measure", "suite", "estimate", "Wilson 95%", "cluster 95%", "units", "decisions"], t1) if t1 else "No results."
    t1b = (table(["model", "measure", "alone minus seat", "cluster 95%", "units in both", "decisions"], t1b)
           if t1b else "No unit has both an alone and a seat result yet.")

    t2 = []
    decs = sorted({(r["kind"], r["decision"]) for r in rows}, key=lambda k: (k[0] != "fork", k[1]))
    for kind, d in decs:
        for m in models:
            cells = []
            for s in SUITES:
                for bit in "AB":
                    xs = [r["ok"] for r in by[(m, s)] if r["decision"] == d and r["bit"] == bit]
                    cells.append(f"{f(mean(xs))} ({len(xs)})" if xs else "-")
            t2.append([d, kind, m] + cells)
    t2 = table(["decision", "kind", "model", "alone A", "alone B", "seat A", "seat B"], t2)

    t3 = []
    for m in models:
        for s in SUITES:
            fails = [r for r in by[(m, s)] if not r["ok"] and r["clue"] is not None]
            if not fails:
                t3.append([m, s, 0, "-", "-", "-", "-"])
                continue
            nl = sum(1 for r in fails if not r["clue"])
            cells = len({(r["decision"], r["seed"], r["bit"]) for r in fails})
            t3.append([m, s, len(fails), cells, f"{nl} ({nl / len(fails):.2f})", iv(*wilson(nl / len(fails), cells)),
                       f"{len(fails) - nl} ({(len(fails) - nl) / len(fails):.2f})"])
    t3 = table(["model", "suite", "failed runs", "cells they fall in", "did not look", "Wilson 95% on that share", "saw and ignored"], t3)

    t4 = []
    for p in policies:
        for s in SUITES:
            rs = by[(p, s)]
            if not rs:
                continue
            pt = {k: cluster(U(p, s, k))[0] for k, _ in NAMES}
            tasks = {(r["task"], r["trial"]): r["task_reward"] for r in rs}
            okA = mean([r["ok"] for r in rs if r["bit"] == "A"])
            okB = mean([r["ok"] for r in rs if r["bit"] == "B"])
            t4.append([p, s, f(pt["disc"]), f(pt["fault"]), f(pt["gate"]), f(pt["reward"]),
                       f(mean(list(tasks.values()))), f(okA), f(okB), len(tasks)])
    t4 = table(["policy", "suite", "paired discrimination", "fault cost", "gate rate", "mean decision reward",
                "mean task reward", "ok A", "ok B", "tasks"], t4) if t4 else "No policy results."

    t5 = []
    real = [m for m in models if not m.startswith("policy-")]
    for s in SUITES:
        for key, name in (("disc", "paired discrimination"), ("reward", "mean reward")):
            block = []
            for a, b in itertools.combinations(real, 2):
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
    t5 = (table(["suite", "measure", "difference", "pooled", "cluster 95%", "per decision", "sign-flip p", "Holm p", "decisions"], t5)
          if t5 else "Needs results from at least two models on the same units.")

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
    t6 = (table(["model", "suite"] + [f"pass^{k}" for k in range(1, kmax + 1)] +
                ["pairs", "variance across trials of a pair", "variance within a decision"], t6)
          if t6 else "No fork pair has both twins yet.")

    t7 = []
    for m in sorted({r["model"] for r in runs}):
        for s in SUITES:
            rs = [r for r in runs if r["model"] == m and r["suite"] == s]
            if not rs:
                continue
            stops = Counter(str(r["stop"] or "not recorded") for r in rs)
            steps = [r["steps"] for r in rs if isinstance(r["steps"], (int, float))]
            t7.append([m, s, len(rs), "; ".join(f"{k[:40]}: {v}" for k, v in stops.most_common()),
                       f"{statistics.median(steps):g}" if steps else "-", min(steps) if steps else "-"])
    t7 = table(["model", "suite", "runs", "why they stopped", "median steps", "fewest steps"], t7) if t7 else "No runs."

    ex = table(["model", "task", "trial", "stop"], excluded) if excluded else "None."
    shown = models + [p for p in POLICIES if p in all_models and p not in models]
    t8 = fault_table(rows, shown)
    everything = scan(root)[0]
    t9 = dial_table(everything, sorted({r["model"] for r in everything if r["rate"]}, key=lambda m: (shown.index(m) if m in shown else 99, m)))
    t10 = live_table(everything, sorted({r["model"] for r in everything if r["live"]}, key=lambda m: (shown.index(m) if m in shown else 99, m)))
    md = "\n\n".join([
        f"# Summary of {root}",
        size,
        "Every interval is 95%. A unit is a (decision, seed) pair for paired discrimination and fault cost and a "
        "(decision, seed, twin) cell for the other measures; trials of a unit are averaged first. The cluster interval "
        f"resamples whole decisions ({REPS} resamples, seed 0), because seeds and trials of one decision are not independent. "
        "The Wilson interval treats units as independent and is the optimistic one. With this few decisions both are "
        "too narrow, and a rate of 0 or 1 gives a cluster interval of no width. A pair counts only when both twins "
        "have a result for the same model and trial. Wrap-up is left out.",
        "## Table 1. Headline measures per model and suite", t1,
        "## Table 1b. Seat gap, paired: alone minus seat on the same unit, then averaged", t1b,
        "## Table 2. ok rate per decision in twin A and twin B (count)", t2,
        "## Table 3. Failures where a clue existed: never opened versus opened", t3,
        "## Table 4. Scripted policies", t4,
        "## Table 5. Model against model, paired on the same units",
        "The primary comparison is paired discrimination in the alone suite. The p value is an exact sign-flip test on "
        "the per-decision mean differences, Holm-corrected across the model pairs in each block. With d decisions the "
        "smallest p it can give is 2 / 2^d: 0.0625 with 5 decisions, 0.031 with 6. Only fork decisions count here, and "
        f"this version has {FORKS}. No model is said to beat another unless the Holm p is under 0.05.", t5,
        "## Table 6. Reliability: pass^k on right in both twins",
        "pass^k is the chance that all of k trials of a pair are right in both twins, C(c, k) / C(n, k) averaged over pairs.", t6,
        "## Table 7. Runs and why they stopped", t7,
        "## Table 8. Fault decisions: recovery and over-reaction",
        "A fault decision has the fault in twin A and none in twin B. Recovery rate is the share of faulty twins handled "
        "right. Fault cost is mean reward in the clean twin minus mean reward in the faulty twin. Over-reaction is the "
        "share of clean twins where the agent did something needless (a check named no_... or only_... is false), among "
        "decisions that have such a check. An agent that treats every twin as faulty has a high recovery rate and a high "
        "over-reaction.", t8,
        "## Table 9. Background fault dial",
        "The same tasks, seeds and trials with a share of tool calls answered by a temporary error (the call does nothing "
        "and can be made again). Each cell is paired with the same cell at rate 0. These runs are in no other table.", t9,
        "## Table 10. Live customers",
        "The customer decisions again with a language model playing the customer (task ids ending in -live). The twin bit "
        "still decides whether the fault happens and code still judges; the model chooses the form of the fault among the "
        "allowed ones, its timing inside fixed bounds and the wording, and code checks each answer. Each cell is paired "
        "with the same task, model and trial under the seeded bank. An answer that fell back to the bank failed its check "
        "twice or met an API fault. These runs are in no other table.", t10,
        "## Excluded runs", ex,
    ]) + "\n"
    open(os.path.join(root, "summary.md"), "w").write(md)
    print(md)

    try:
        import matplotlib
    except ImportError:
        print("headline.png not written: matplotlib is not installed.")
        return
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(max(5, 1.6 * len(models) + 2), 4))
    w = 0.38
    missing = []
    for i, (s, color) in enumerate([("alone", "#4C72B0"), ("seat", "#DD8452")]):
        # a model with no result in a suite gets no bar: drawing it at 0 would read as failing every task
        ps = [(j, cluster(U(m, s, "disc"))) for j, m in enumerate(models)]
        ps = [(j, p) for j, p in ps if p[0] is not None]
        if not ps:
            missing.append("alone" if s == "alone" else "in the seat")
            continue
        ws = [wilson(p[0], p[3]) for _, p in ps]
        err = [[max(0, p[0] - lo) if lo is not None else 0 for (_, p), (lo, hi) in zip(ps, ws)],
               [max(0, hi - p[0]) if hi is not None else 0 for (_, p), (lo, hi) in zip(ps, ws)]]
        ax.bar([j + (i - 0.5) * w for j, _ in ps], [p[0] for _, p in ps], w, yerr=err, capsize=3, color=color,
               label="alone" if s == "alone" else "in the seat")
    if missing:
        ax.text(0.99, 0.80, "no results yet: " + ", ".join(missing), transform=ax.transAxes, ha="right", fontsize=8,
                color="#555555")
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels(models, rotation=20, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("paired discrimination")
    ax.set_title("Right in both twins: alone vs in the seat (Wilson 95% on pairs)")
    ax.legend(frameon=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(root, "headline.png"), dpi=150)


if __name__ == "__main__":
    main(sys.argv[1])
