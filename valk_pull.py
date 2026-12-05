"""Turn Valkyrie run outputs into result files: results/v1/<model>/<task id>__t<trial>.json."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile


def find(obj, key):
    """First value under key anywhere in a JSON tree."""
    if isinstance(obj, dict):
        if obj.get(key) not in (None, ""):
            return obj[key]
        vals = obj.values()
    elif isinstance(obj, list):
        vals = obj
    else:
        return None
    for v in vals:
        r = find(v, key)
        if r not in (None, ""):
            return r
    return None


def load(path):
    try:
        return json.load(open(path))
    except Exception:
        return None


def task_id(doc, path):
    t = doc.get("task") if isinstance(doc, dict) else None
    if t is None and isinstance(doc, dict) and isinstance(doc.get("metadata"), dict):
        t = doc["metadata"].get("task")
    if isinstance(t, dict) and t.get("id"):
        return t["id"]
    for part in reversed(path.split(os.sep)):
        if re.fullmatch(r"(alone-\w+-[AB]-s\d+|seat-s\d+-[xy])", part):
            return part
    return None


def pull(run, root):
    info = {}
    r = subprocess.run(["valk", "run", "show", run, "--json"], capture_output=True, text=True)
    if r.returncode == 0:
        try:
            info = json.loads(r.stdout)
        except ValueError:
            pass
    label = find(info, "label") or ""
    m = re.search(r"-t(\d+)$", label)
    trial = int(m[1]) if m else 0
    contract = ((info.get("metadata") or {}).get("benchmark_arguments") or {}).get("contract") or {}
    run_model = str(contract.get("model") or find(info, "model") or "").split("/")[-1]
    if not run_model and (contract.get("name") or find(info, "agent_name")) == "oracle":
        run_model = "valkyrie-oracle"
    tmp = tempfile.mkdtemp(prefix=f"valk-{run[:8]}-")
    out = os.path.join(tmp, "out")
    subprocess.run(["valk", "run", "download", run, "-o", out], check=True)
    found = {}
    for d, _, files in os.walk(out):
        for f in files:
            if f in ("grade.json", "details.json", "record.json", "reward.json", "usage.json"):
                p = os.path.join(d, f)
                doc = load(p)
                tid = task_id(doc, p)
                if tid:
                    found.setdefault(tid, {})[f] = doc
    written = []
    for tid, docs in sorted(found.items()):
        g, rec = docs.get("grade.json") or {}, docs.get("record.json") or {}
        rew = docs.get("reward.json") or {}
        meta = (docs.get("details.json") or {}).get("metadata") or {}
        if not g and meta.get("decisions") is not None:
            g = dict(meta, actions=rec.get("actions", []), sent=[])
        if not g and "reward" not in rew:
            print(f"{run} {tid}: no grade.json or reward.json, skipped", file=sys.stderr)
            continue
        model = run_model or str(rec.get("model") or g.get("model") or "unknown").split("/")[-1]
        res = dict(g) if g else dict(task=rec.get("task", dict(id=tid)), reward=rew["reward"], steps=len(rec.get("actions", [])),
                                     decisions={}, actions=rec.get("actions", []), sent=[])
        res["model"], res["trial"] = model, trial
        for k in ("usage", "effort", "stop", "seconds"):
            if k in rec and res.get(k) is None:
                res[k] = rec[k]
        if res.get("seconds") is None and docs.get("usage.json"):
            res["seconds"] = docs["usage.json"].get("seconds")
        res["valkyrie_run"] = run
        res["valkyrie_label"] = label
        d = os.path.join(root, model)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, f"{tid}__t{trial}.json")
        json.dump(res, open(path, "w"), indent=1)
        written.append(path)
        print(f"{run[:8]} {model:<20} {tid:<24} t{trial} reward {res['reward']}")
    print(f"{run}: {len(written)} result files under {root}; raw outputs in {out}")
    return written


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("runs", nargs="+")
    p.add_argument("--root", default="results/v1")
    a = p.parse_args()
    for run in a.runs:
        pull(run, a.root)
