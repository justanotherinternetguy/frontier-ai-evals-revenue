"""Regrade stored model runs from their action lists with the current grader: python3 regrade.py <results dir> [--write]."""
import glob
import json
import os
import sys

import tenure


def main(root, write):
    changed = total = 0
    stale = []
    for path in sorted(glob.glob(os.path.join(root, "*", "*__t*.json"))):
        if os.path.basename(os.path.dirname(path)).startswith("policy-"):
            continue
        r = json.load(open(path))
        new = tenure.replay(r["task"], r["actions"], tape=r.get("tape"))
        total += 1
        if new["digest"] != r.get("digest"):
            stale.append(path)
            continue
        if new["decisions"] == r["decisions"]:
            continue
        changed += 1
        diff = [n for n in new["decisions"] if new["decisions"][n] != r["decisions"].get(n)]
        print(f"{path}: {r['reward']} -> {new['reward']}  {', '.join(diff)}")
        if write:
            r.update(decisions=new["decisions"], reward=new["reward"], regraded=True)
            json.dump(r, open(path, "w"), indent=1)
    print(f"{changed} of {total} runs grade differently" + (" (rewritten)" if write else ""))
    print(f"{len(stale)} runs no longer replay to the same world (the world changed under them; rerun these):")
    for p in stale:
        print("  " + p)
    if "--drop-stale" in sys.argv:
        out = root.rstrip("/") + "_stale"
        os.makedirs(out, exist_ok=True)
        for p in stale:
            os.rename(p, os.path.join(out, os.path.basename(os.path.dirname(p)) + "__" + os.path.basename(p)))


if __name__ == "__main__":
    main(sys.argv[1], "--write" in sys.argv)
