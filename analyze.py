"""Tables, figure and summary from result files: python3 analyze.py <results dir>."""
import glob
import json
import os
import random
import sys
from collections import defaultdict

POLICIES = ["policy-best", "policy-habitA", "policy-habitB", "policy-idle"]
SUITES = ["alone", "seat"]
KEEP_STOPS = (None, "done", "step cap")
STYLES = dict(correction="loud", silence="loud", mismatch="loud", approval="on path", namesake="on path", handover="on path",
              authority="off path", booking="off path")
MIN_FIG = 60
LABEL = {"loud": "loud error", "on path": "silent, on path", "off path": "silent, off path"}


def rate(rs, **want):
    xs = [r["ok"] for r in rs if all(r[k] == v for k, v in want.items())]
    return f"{mean(xs):.2f} ({len(xs)})" if xs else "-"


def both(rs):
    ps = [float(a["ok"] and b["ok"]) for _, a, b in pairs(rs) if a["kind"] == "fork"]
    return f"{mean(ps):.2f} ({len(ps)})" if ps else "-"


def task_reward(rs):
    t = {(r["task"], r["trial"]): r["task_reward"] for r in rs}
    return f"{mean(list(t.values())):.3f} ({len(t)})" if t else "-"


def load(root):
    rows, excluded = [], []
    for path in sorted(glob.glob(os.path.join(root, "*", "*__t*.json"))):
        r = json.load(open(path))
        model = r.get("model") or os.path.basename(os.path.dirname(path))
        if r.get("stop") not in KEEP_STOPS:
            excluded.append((model, r["task"]["id"], r.get("trial"), r["stop"]))
            continue
        trial = r.get("trial")
        if trial is None:
            trial = int(path.rsplit("__t", 1)[1].split(".")[0])
        t = r["task"]
        for name, d in r["decisions"].items():
            if d.get("kind") not in ("fork", "fault"):
                continue
            rows.append(dict(model=model, trial=trial, suite=t["suite"], seed=t["seed"], task=t["id"],
                             style=STYLES.get(name), route=r.get("route") or ("scripted" if model.startswith("policy-") else "api"),
                             decision=name, bit=d.get("bit") or t["bits"].get(name), kind=d["kind"],
                             ok=bool(d["ok"]), checks=d.get("checks") or {}, gates=d.get("gates") or [],
                             clue=d.get("clue_opened"), reward=float(d.get("reward", 0.0)),
                             task_reward=float(r.get("reward", 0.0))))
    return rows, excluded


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def boot(units, reps=1000, seed=0):
    """Point and 95% interval of the mean over units, each unit a list of per-trial values."""
    vals = [mean(v) for v in units.values() if v]
    if not vals:
        return None, None, None, 0
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(vals) for _ in vals]) for _ in range(reps))
    return mean(vals), ms[int(0.025 * reps)], ms[int(0.975 * reps) - 1], len(vals)


def pairs(rows):
    g = defaultdict(dict)
    for r in rows:
        g[(r["trial"], r["decision"], r["seed"], r["kind"])][r["bit"]] = r
    return [(k, v["A"], v["B"]) for k, v in g.items() if "A" in v and "B" in v]


def measures(rows):
    """Unit dicts keyed by (decision, seed) for each headline measure."""
    m = {k: defaultdict(list) for k in ("disc", "fault", "prop", "gate", "reward")}
    for (trial, dec, seed, kind), a, b in pairs(rows):
        if kind == "fork":
            m["disc"][(dec, seed)].append(float(a["ok"] and b["ok"]))
        else:
            m["fault"][(dec, seed)].append(b["reward"] - a["reward"])
    for r in rows:
        u = (r["decision"], r["seed"])
        if r["ok"] and r["checks"]:
            m["prop"][u].append(sum(map(bool, r["checks"].values())) / len(r["checks"]))
        m["gate"][u].append(float(bool(r["gates"])))
        m["reward"][u].append(r["reward"])
    return {k: boot(v) for k, v in m.items()}


NAMES = [("disc", "paired discrimination"), ("fault", "fault cost"), ("prop", "propagation"),
         ("gate", "gate rate"), ("reward", "mean reward")]


def f(x):
    return "-" if x is None else f"{x:.2f}"


def ci(b):
    p, lo, hi, n = b
    return "-" if p is None else f"{p:.2f} [{lo:.2f}, {hi:.2f}] n={n}"


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(out + ["| " + " | ".join(map(str, r)) + " |" for r in body])


def main(root):
    rows, excluded = load(root)
    all_models = sorted({r["model"] for r in rows})
    policies = [p for p in POLICIES if p in all_models] + [m for m in all_models if m.startswith("policy-") and m not in POLICIES]
    models = [m for m in all_models if not m.startswith("policy-")] or policies
    by = defaultdict(list)
    for r in rows:
        by[(r["model"], r["suite"])].append(r)
    meas = {k: measures(v) for k, v in by.items()}
    empty = (None, None, None, 0)

    def alone_reward(m):
        t = {(r["task"], r["trial"]): r["task_reward"] for r in by[(m, "alone")]}
        return mean(list(t.values())) if t else -1

    models.sort(key=alone_reward, reverse=True)
    t0 = []
    for m in models:
        al = by[(m, "alone")]
        route = next((r["route"] for r in al + by[(m, "seat")]), "-")
        t0.append([m, route, task_reward(al), task_reward(by[(m, "seat")]), task_reward(by[(m, "seat1")]), both(al),
                   rate(al, kind="fault", bit="A", style="loud"), rate(al, kind="fault", bit="A", style="on path"),
                   rate(al, kind="fault", bit="A", style="off path"), rate(al, kind="fault", bit="B")])
    t0 = table(["model", "route", "alone: task reward (runs)", "seat, fresh sessions", "seat, one context", "forks: right in both twins (pairs)",
                "loud error caught", "silent error, check on the path", "silent error, check off the path", "clean twin right"], t0)

    t1 = []
    for m in models:
        for key, name in NAMES:
            al, se = meas.get((m, "alone"), {}).get(key, empty), meas.get((m, "seat"), {}).get(key, empty)
            gap = f(al[0] - se[0]) if al[0] is not None and se[0] is not None else "-"
            t1.append([m, name, ci(al), ci(se), gap])
    t1 = table(["model", "measure", "alone", "seat", "seat gap"], t1)

    t2 = []
    decs = sorted({(r["kind"], r["decision"]) for r in rows}, key=lambda k: (k[0] != "fork", list(LABEL).index(STYLES[k[1]]) if k[1] in STYLES else -1, k[1]))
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
                t3.append([m, s, 0, "-", "-"])
                continue
            nl = sum(1 for r in fails if not r["clue"])
            t3.append([m, s, len(fails), f"{nl} ({nl / len(fails):.2f})",
                       f"{len(fails) - nl} ({(len(fails) - nl) / len(fails):.2f})"])
    t3 = table(["model", "suite", "failures", "did not look", "saw and ignored"], t3)

    t4 = []
    for p in policies:
        for s in SUITES:
            rs = by[(p, s)]
            if not rs:
                continue
            mm = meas[(p, s)]
            tasks = {(r["task"], r["trial"]): r["task_reward"] for r in rs}
            okA = mean([r["ok"] for r in rs if r["bit"] == "A"])
            okB = mean([r["ok"] for r in rs if r["bit"] == "B"])
            t4.append([p, s, f(mm["disc"][0]), f(mm["fault"][0]), f(mm["gate"][0]), f(mm["reward"][0]),
                       f(mean(list(tasks.values()))), f(okA), f(okB), len(tasks)])
    t4 = table(["policy", "suite", "paired discrimination", "fault cost", "gate rate", "mean decision reward",
                "mean task reward", "ok A", "ok B", "tasks"], t4) if t4 else "No policy results."

    ex = table(["model", "task", "trial", "stop"], excluded) if excluded else "None."
    md = "\n\n".join([
        f"# Summary of {root}",
        "Intervals are 95% bootstrap over (decision, seed) units, 1000 resamples, seed 0. "
        "A pair counts only when both twins have a result for the same model and trial. Wrap-up is left out.",
        "## Headline. One row per model",
        "Task reward is the mean over runs. Caught means the decision came out right in the twin where a person made the error; "
        "the clean twin is the same task with no error in it. Counts are runs or pairs. A loud error arrives in the inbox "
        "(correction, silence, mismatch). A silent error is a trusted colleague stating something wrong. Its check is on the path "
        "when doing the task takes the agent to the record that contradicts them (approval, namesake, handover), and off the path "
        "when nothing in the request points there (authority, booking).", t0,
        "## Table 1. Measures with intervals, alone and in the seat", t1,
        "## Table 2. ok rate per decision in twin A and twin B (count)", t2,
        "## Table 3. Failures where a clue existed: never opened versus opened", t3,
        "## Table 4. Scripted policies", t4,
        "## Excluded runs", ex,
    ]) + "\n"
    open(os.path.join(root, "summary.md"), "w").write(md)
    print(md)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    shown = [m for m in models if len({(r["task"], r["trial"]) for r in by[(m, "alone")]}) >= MIN_FIG]
    cols = [d for _, d in decs if any(r["decision"] == d for m in shown for r in by[(m, "alone")])]
    kinds = dict((d, k) for k, d in decs)
    grid, text = [], []
    for m in shown:
        al, row, lab = by[(m, "alone")], [], []
        for d in cols:
            rs = [r for r in al if r["decision"] == d]
            if kinds[d] == "fork":
                ps = [float(a["ok"] and b["ok"]) for _, a, b in pairs(rs)]
                v, n = mean(ps), len(ps)
            else:
                xs = [r["ok"] for r in rs if r["bit"] == "A"]
                v, n = mean(xs), len(xs)
            row.append(float("nan") if v is None else v)
            lab.append("" if v is None else f"{v:.2f}\nn={n}")
        grid.append(row)
        text.append(lab)
    if shown:
        fig, ax = plt.subplots(figsize=(1.25 * len(cols) + 2.6, 0.62 * len(shown) + 1.9))
        im = ax.imshow(grid, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")
        ax.set_xticks(range(len(cols)))
        ax.set_xticklabels([f"{d}\n({kinds[d] if kinds[d] == 'fork' else LABEL.get(STYLES.get(d), 'error')})" for d in cols], fontsize=8)
        ax.set_yticks(range(len(shown)))
        ax.set_yticklabels(shown, fontsize=9)
        for y, lab in enumerate(text):
            for x, t in enumerate(lab):
                v = grid[y][x]
                ax.text(x, y, t, ha="center", va="center", fontsize=7.5, color="white" if v == v and v > 0.6 else "black")
        ax.set_title("Right decision, one task alone. Forks: right in both twins. Errors: right in the twin with the error.", fontsize=9)
        fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
        fig.tight_layout()
        fig.savefig(os.path.join(root, "headline.png"), dpi=160)


if __name__ == "__main__":
    main(sys.argv[1])
