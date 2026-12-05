"""Promptness, by code from the simulated clock: how long a customer's mail waits for the agent's first reply.

python3 judge/promptness.py [results/v1]        prints the tables and writes judge/x1/promptness.md

For every stored run the world is rebuilt from the recorded actions. For every mail a customer sent, the reply is the
agent's first mail to that customer's company after the mail arrived. Reported per model and per decision and twin:
how many customer mails there were, the share that got a reply on the same day and the median minutes to it, the
share that got one on a later day, and the share that got none before the run ended. The runs with a live customer
are left out, so every model is counted on the same tasks.

Read it with three cautions (judge/READING.md, section 5).
- The clock moves by a fixed cost per tool call, never by how long the model took to answer. So this measures how much
  an agent does before it replies, not how fast a model is.
- Not every customer mail needs a reply. In optout twin A a reply is the wrong action and fires a gate. A thank-you
  that closes a thread needs none. The per-decision table is there so that a reader can tell these apart. No single
  promptness score is built, and nothing here enters a reward.
- A reply is any mail to the company. Whether the reply is any good is not asked here."""
import glob
import json
import os
import re
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import tenure        # noqa: E402
from kit import DAY  # noqa: E402

KEEP = (None, "done", "step cap", "refusal", "context limit")


def domain(addr):
    return str(addr).split("@")[-1].strip().lower() if "@" in str(addr) else ""


def waits(res):
    """(decision, twin, when the mail came, minutes to the first reply or None) for every mail a customer sent in this run."""
    env = tenure.make(tenure.taped(res["task"], res.get("tape")))
    env.reset()
    for a in res.get("actions") or []:
        if env.s["done"]:
            break
        env.step(a)
    s = env.s
    owner = {}
    for n, m in env.sc.mods.items():
        for deal in getattr(m, "DEALS", []):
            if deal in s["crm"]:
                owner[domain(s["crm"][deal].get("contact"))] = n
    out = []
    for x in s["msgs"]:
        d = domain(x.get("frm"))
        if x.get("app") != "mail" or d not in owner or str(x.get("frm", "")).lower().startswith(("mailer-daemon", "postmaster")):
            continue
        later = [m["t"] for m in s["sent"] if m.get("app") == "mail" and m["t"] > x["t"]
                 and d in {domain(y) for y in re.split(r"[,;]\s*", str(m.get("to", "")))}]
        n = owner[d]
        out.append((n, s["world"]["d"][n]["bit"], x["t"], min(later) - x["t"] if later else None))
    return out


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


HEAD = ["customer mails", "answered the same day", "median minutes to that answer", "answered on a later day", "not answered"]


def cell(v):
    """v holds (when the mail came, minutes to the reply or None)."""
    same = [w for t, w in v if w is not None and (t + w) // DAY == t // DAY]
    later = sum(w is not None and (t + w) // DAY != t // DAY for t, w in v)
    none = sum(w is None for _, w in v)
    return [len(v), f"{len(same) / len(v):.2f}", f"{statistics.median(same):.0f}" if same else "-", f"{later / len(v):.2f}", f"{none / len(v):.2f}"]


def main(root):
    by_model, by_cell, bad = defaultdict(list), defaultdict(list), 0
    for p in sorted(glob.glob(os.path.join(root, "*", "*__t*.json"))):
        if "policy-" in p:
            continue
        res = json.load(open(p))
        if res.get("stop") not in KEEP or res["task"]["id"].endswith("-live") or (res["task"].get("faults") or {}).get("rate"):
            continue
        try:
            for n, bit, t, w in waits(res):
                by_model[(res["model"], res["task"]["suite"])].append((t, w))
                by_cell[(n, bit, res["model"], res["task"]["suite"])].append((t, w))
        except Exception as e:
            bad += 1
            print(f"left out {p}: {type(e).__name__} {e}")
    L = ["# Promptness: minutes from a customer's mail to the agent's first reply", "",
         "Computed by code from the simulated clock on the stored runs. The clock moves by a fixed cost per tool call, so "
         "this is how much an agent does before it replies, not how fast a model is. A reply is the agent's first mail to "
         "the customer's company after the mail came. Not every mail needs a reply: read the second table by decision. In "
         "optout twin A a reply to the opt-out is the wrong action. A mail that comes after the agent ended its day can "
         "only be answered on a later day, or not at all on the last day of a task. The runs with a live customer are "
         "left out. Nothing here enters a reward.", "",
         "## Per model and suite", "",
         table(["model", "suite"] + HEAD, [[m, s] + cell(v) for (m, s), v in sorted(by_model.items())]), "",
         "## Per decision and twin, alone suite", "",
         table(["decision", "twin", "model"] + HEAD,
               [[n, bit, m] + cell(v) for (n, bit, m, s), v in sorted(by_cell.items()) if s == "alone"]), ""]
    os.makedirs(os.path.join(HERE, "judge", "x1"), exist_ok=True)
    open(os.path.join(HERE, "judge", "x1", "promptness.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    if bad:
        print(f"{bad} runs could not be rebuilt and were left out.")


if __name__ == "__main__":
    os.chdir(HERE)
    main(sys.argv[1] if len(sys.argv) > 1 else "results/v1")
