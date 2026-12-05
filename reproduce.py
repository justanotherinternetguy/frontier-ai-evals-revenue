"""One command for the headline.

python3 reproduce.py           regrade every stored run from its action list, rebuild the tables, compare with the committed summary
python3 reproduce.py --docs    also copy the tables into README.md and writeup/submission.md, between their markers
python3 reproduce.py --rerun   run the models again first. This costs money. See RERUN below.

Regrading is free and exact. A result file holds the list of actions the model took; the grader rebuilds the world
from the task spec and replays them. Nothing a run reported about itself is trusted."""
import difflib
import glob
import json
import os
import re
import shutil
import subprocess
import sys

import analyze
import tenure

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "results", "v1")
OUT = os.path.join(HERE, "out", "reproduce")
DOCS = ["README.md", os.path.join("writeup", "submission.md")]
KEEP = ("stop", "seconds", "usage", "effort", "run_id", "endpoint_model", "prompt")
MODELS = "claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5"
# RERUN. SPEC.md names Valkyrie as the run path and sweep.py as the fallback when Valkyrie is blocked. The Valkyrie
# bundle (build_dataset.py, agent/) still drives the earlier one-day scenarios and not the v1 tasks (issue #23), so
# --rerun uses sweep.py: the same worlds and the same grader, run from this folder. Finished runs are kept.
RERUN = [sys.executable, "sweep.py", "--models", MODELS, "--suite", "all", "--trials", "3", "--workers", "8"]


def regrade():
    """Replays every stored action list into OUT. Returns (files, files whose verdict changed, files with no action list)."""
    shutil.rmtree(OUT, ignore_errors=True)
    paths = sorted(glob.glob(os.path.join(SRC, "*", "*__t*.json")))
    changed, bare = [], []
    for p in paths:
        r = json.load(open(p))
        if not isinstance(r.get("actions"), list):
            bare.append(p)
            continue
        new = tenure.replay(r["task"], r["actions"], model=r["model"], trial=r.get("trial", 0), tape=r.get("tape"), **{k: r[k] for k in KEEP if k in r})
        if new["reward"] != r.get("reward") or new["decisions"] != r.get("decisions"):
            changed.append((p, r.get("reward"), new["reward"]))
        tenure.save(new, OUT)
    return paths, changed, bare


def policies():
    for task in tenure.tasks():
        for p in ("best", "habitA", "habitB", "idle"):
            tenure.save(tenure.run_policy(task, p), OUT)


def sections(md):
    out, key = {"intro": []}, "intro"
    for line in md.splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = []
        else:
            out[key].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def blocks(summary):
    """What the documents may quote, by marker name. Every number in the documents comes from here."""
    sec = sections(summary)
    out = {}
    paras = [p for p in sec["intro"].split("\n\n") if p.strip() and not p.startswith("# ")]
    if paras:
        out["size"] = paras[0]
    for k, v in sec.items():
        m = re.match(r"Table (\w+)\.", k)
        if m and v:
            out["table" + m.group(1)] = v
    if "Excluded runs" in sec:
        out["excluded"] = sec["Excluded runs"]
    agree = os.path.join(HERE, "labels", "agreement.md")
    if os.path.exists(agree):
        out["agreement"] = open(agree).read().split("## Disagreements")[0].replace("# Grader against human labels", "").strip()
    ids = sorted({(r.get("model"), r["run_id"]) for p in glob.glob(os.path.join(SRC, "*", "*__t*.json"))
                  for r in [json.load(open(p))] if r.get("run_id")})
    if ids:
        out["runs"] = "\n".join(f"- {m}: `{i}`" for m, i in ids)
    return out


def fill(path, bl):
    text = open(path).read()
    done = []
    for name, body in bl.items():
        pat = re.compile(rf"(<!-- {name} -->\n).*?(\n<!-- /{name} -->)", re.S)
        if pat.search(text):
            text = pat.sub(lambda m: m.group(1) + body + m.group(2), text)
            done.append(name)
    open(path, "w").write(text)
    return done


def main(args):
    os.chdir(HERE)
    if "--rerun" in args:
        print("Running the models again:", " ".join(RERUN), flush=True)
        subprocess.run(RERUN, check=True)
    paths, changed, bare = regrade()
    stored = [p for p in paths if "policy-" not in p]
    if not any("policy-" in p for p in paths):
        policies()
    print(f"Regraded {len(paths) - len(bare)} stored runs from their action lists ({len(stored)} of them model runs)."
          + (" The scripted policies were run fresh, since none are stored." if not any("policy-" in p for p in paths) else ""))
    if bare:
        print(f"{len(bare)} files hold no action list and were left out, for example {os.path.relpath(bare[0], HERE)}.")
    if changed:
        print(f"{len(changed)} runs grade differently now than when they were stored. The tasks or the grader changed since:")
        for p, old, new in changed[:10]:
            print(f"  {os.path.relpath(p, HERE)}: stored reward {old}, now {new}")
    else:
        print("Every regraded run gives the verdict that is stored with it.")
    if not stored:
        print("There are no model runs under results/v1 yet, so the tables below show the scripted policies only.")
    print()
    analyze.main(OUT)
    new = open(os.path.join(OUT, "summary.md")).read()
    old_path = os.path.join(SRC, "summary.md")
    same = None
    if os.path.exists(old_path):
        a, b = open(old_path).read().splitlines()[1:], new.splitlines()[1:]
        same = a == b
        if same:
            print("The tables above are identical to the committed results/v1/summary.md.")
        else:
            print("The tables above DIFFER from the committed results/v1/summary.md:")
            print("\n".join(list(difflib.unified_diff(a, b, "committed", "regraded", lineterm="", n=0))[:40]))
    else:
        print("No committed results/v1/summary.md to compare with.")
    if "--docs" in args:
        bl = blocks(new)
        for d in DOCS:
            if os.path.exists(d):
                print(f"{d}: filled {', '.join(fill(d, bl)) or 'nothing'}")
    return 0 if not changed and same is not False else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
