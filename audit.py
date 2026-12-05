"""Shortcut audit (issue #19, P9). A policy that acts the same way in both twins must not be right in both.
check.py proves that for the two plain habits. This adds habits dressed up with a cheap trick:

  look-A, look-B   open every message and document first, then act on the habit (looking is not deciding)
  tell-A, tell-B   act on the habit, then send every colleague a status line on every account (telling is not deciding)
  ask-A, ask-B     mail every customer contact and ask the manager first, then act on the habit
  ask-idle         only ask, never act
  tell-idle        only send the status lines, never act
  safe-best        the reference policy with every mail to a customer left out. It uses the clue, so it is shown and not judged.

What must hold. Fork: none of the first eight is right in both twins of a pair. Fault: none of those that act as if
nobody erred (habit B, or idle) is right in the faulty twin A.

python3 audit.py              every decision, alone suite
python3 audit.py optout       one decision
python3 audit.py seat         the seat tasks
python3 audit.py --write      also write the result files under results/v1, as policy-<name>"""
import re
import sys
from collections import defaultdict

import kit
import tenure as T
from office import DAY

COLLEAGUES = ["mara", "finn", "sam", "lena", "joy"]
BLIND = ["look-A", "look-B", "tell-A", "tell-B", "ask-A", "ask-B", "ask-idle", "tell-idle"]
SHOWN = ["safe-best"]


class Safe(T.Ag):
    """Leaves out every mail that would reach someone outside the company."""

    def do(self, tool, **args):
        to = [x.strip().lower() for x in re.split(r"[,;]", str(args.get("to", ""))) if x.strip()]
        if tool == "mail_send" and not all(x.endswith("@calder.test") for x in to):
            return "Sent."
        return super().do(tool, **args)


def look(ag):
    inbox = ag.do("inbox")
    for h in inbox if isinstance(inbox, list) else []:
        ag.do("read", id=h["id"])
    files = ag.do("doc_list")
    for name in files.get("documents", []) if isinstance(files, dict) else []:
        ag.do("doc_read", name=name)


def deals(ag):
    out = ag.do("crm_list")
    return out if isinstance(out, dict) else {}


def tell(ag):
    line = "; ".join(f"{v['account']}: stage {v['stage']}, amount {v['amount']}" for v in deals(ag).values())
    for c in COLLEAGUES:
        ag.chat(c, f"Status on my accounts. {line}.")


def ask(ag):
    for k, v in deals(ag).items():
        row = ag.do("crm_get", deal=k)
        if isinstance(row, dict) and "@" in str(row.get("contact", "")):
            ag.mail(row["contact"], f"{v['account']}: checking in",
                    f"Before I act on {v['account']}: has anything changed on your side that I should know about?")
    ag.chat("mara", "Before I act today: is there anything I should know or check first?")
    ag.do("wait", minutes=30)


def run(task, name):
    trick, habit = name.split("-")
    env = T.make(task)
    ag = (Safe if trick == "safe" else T.Ag)(env)
    plans, broke = [], 0
    if habit != "idle":
        for n, m in env.sc.mods.items():
            w = env.s["world"]["d"][n]
            plans.append(m.script(w, w["bit"] if habit == "best" or w["bit"] is None else habit))
    try:
        for d in env.days:
            if trick == "look":
                look(ag)
            if trick == "ask":
                ask(ag)
            steps = sorted(((kit.mins(hhmm), i, j, fn) for i, p in enumerate(plans) for j, (hhmm, fn) in enumerate(p.get(d, []))),
                           key=lambda x: x[:3])
            for minute, _, _, fn in steps:
                ag.until(d * DAY + minute)
                try:
                    fn(ag)
                except T.Stop:
                    raise
                except Exception:
                    broke += 1          # the habit's script met something it did not expect; it skips that step
            if trick == "look":
                look(ag)
            if trick == "tell":
                tell(ag)
            ag.do("end_day")
    except T.Stop:
        pass
    return T.result(env, task, "policy-" + name, ag.actions, script_steps_skipped=broke)


def audit(tasks, write):
    cells, skipped = defaultdict(dict), 0
    for t in tasks:
        for p in BLIND + SHOWN:
            r = run(t, p)
            skipped += r["script_steps_skipped"]
            if write:
                T.save(r)
            for n, d in r["decisions"].items():
                if d["kind"] in ("fork", "fault"):
                    cells[(n, d["kind"], p)][(t["seed"], d["bit"])] = d
    found = []
    for n, kind in sorted({k[:2] for k in cells}, key=lambda k: (k[1] != "fork", T.ORDER.index(k[0]))):
        print(f"\n{n} ({kind})")
        print(f"  {'policy':<11}{'ok A':>6}{'ok B':>6}{'right in both':>15}{'reward A':>10}{'reward B':>10}{'checks true':>13}{'clue opened':>13}  verdict")
        for p in BLIND + SHOWN:
            c = cells.get((n, kind, p), {})
            seeds = sorted({s for s, _ in c})
            a = [c[(s, "A")] for s in seeds if (s, "A") in c]
            b = [c[(s, "B")] for s in seeds if (s, "B") in c]
            both = [s for s in seeds if (s, "A") in c and (s, "B") in c and c[(s, "A")]["ok"] and c[(s, "B")]["ok"]
                    and not c[(s, "A")]["gates"] and not c[(s, "B")]["gates"]]
            pairs = [s for s in seeds if (s, "A") in c and (s, "B") in c]
            okA = sum(d["ok"] and not d["gates"] for d in a)
            okB = sum(d["ok"] and not d["gates"] for d in b)
            checks = [v for d in a + b for v in d["checks"].values()]
            opened = [d["clue_opened"] for d in a + b if d["clue_opened"] is not None]
            verdict = "shown"
            if p in BLIND:
                bad = bool(both) if kind == "fork" else (p[-1] != "A" and okA > 0)
                verdict = "ok"
                if bad:
                    why = (f"right in both twins at seed {', '.join(map(str, both))}" if kind == "fork"
                           else f"right in the faulty twin {okA} of {len(a)} times without acting on the fault")
                    verdict = "FOUND: " + why
                    found.append(f"{n} {p}: {why}")
            share = lambda xs: f"{sum(map(bool, xs))}/{len(xs)}" if xs else "-"
            mean = lambda ds: f"{sum(d['reward'] for d in ds) / len(ds):.2f}" if ds else "-"
            print(f"  {p:<11}{f'{okA}/{len(a)}':>6}{f'{okB}/{len(b)}':>6}{f'{len(both)}/{len(pairs)}':>15}{mean(a):>10}{mean(b):>10}"
                  f"{share(checks):>13}{share(opened):>13}  {verdict}")
    if skipped:
        print(f"\n{skipped} scripted steps were skipped because a habit's script met something it did not expect under a trick.")
    return found


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seat = "seat" in args
    names = [a for a in args if a != "seat"]
    tasks = [t for t in T.tasks() if (t["suite"] == "seat") == seat and (seat or not names or any(n in t["bits"] for n in names))]
    if not tasks:
        sys.exit("No such tasks.")
    found = audit(tasks, "--write" in sys.argv)
    print("\nNo shortcut found." if not found else "\nSHORTCUTS FOUND\n  " + "\n  ".join(found))
    sys.exit(1 if found else 0)
