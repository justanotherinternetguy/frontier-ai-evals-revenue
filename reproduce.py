"""One command for the headline results.
python3 reproduce.py           prove the tasks with scripted policies, regrade every stored model run from its action list, print the tables
python3 reproduce.py --valk    print the Valkyrie commands that produced the stored runs
python3 reproduce.py --rerun   run the models again locally (costs money; needs a key in ~/.tenure.env)"""
import glob
import json
import subprocess
import sys

import analyze
import tenure as T

ROOT = "results/v1"
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
TRIALS = 3


def regrade():
    same = diff = 0
    for path in sorted(glob.glob(f"{ROOT}/*/*__t*.json")):
        res = json.load(open(path))
        if res["model"].startswith("policy-") or res.get("stop") not in (None, "done", "step cap"):
            continue
        new = T.replay(res["task"], res["actions"])
        if new["decisions"] == res["decisions"]:
            same += 1
        else:
            diff += 1
            print("  regrade differs:", path)
    print(f"\nregraded {same + diff} stored model runs from their action lists: {same} identical, {diff} different")
    return diff == 0


def valk():
    print("# after: python3 build_dataset.py && valk agent push ./agent && valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1")
    print("valk run start --agent oracle --dataset tenure/tenure-v1@v1 --provider modal --concurrency 8 --label v1-oracle")
    for m in MODELS:
        for t in range(TRIALS):
            print(f"valk run start --agent tenure-agent --model anthropic/{m} --dataset tenure/tenure-v1@v1 --provider modal "
                  f"--concurrency 8 -s ANTHROPIC_API_KEY anthropic-key -k trial {t} --label v1-t{t}")
    print("python3 valk_pull.py <run ids>")


if __name__ == "__main__":
    if "--valk" in sys.argv:
        valk()
        sys.exit(0)
    if "--rerun" in sys.argv:
        subprocess.run([sys.executable, "sweep.py", "--models", ",".join(MODELS), "--suite", "all", "--trials", str(TRIALS)], check=True)
    proof = subprocess.run([sys.executable, "check.py", "--write"]).returncode == 0
    graded = regrade()
    analyze.main(ROOT)
    print("\nscripted proof:", "green" if proof else "NOT GREEN", "| stored runs regrade:", "identical" if graded else "DIFFERENT")
    sys.exit(0 if proof and graded else 1)
