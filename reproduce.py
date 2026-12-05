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


VALK_DS = "tenure/tenure-v1@v1.2"
VALK_RUNS = {"31e43336-3b70-4754-8e68-f210bec5a917": "v1.2-oracle", "77d28179-b44c-4d3b-9b8c-48677ea927ee": "v1.2-ds-smoke",
             "2a2ff9f5-dff3-4cae-b935-59c31f279b69": "v1.2-ds-alone"}


def valk():
    ds = f"--dataset {VALK_DS} --provider modal"
    print("python3 build_dataset.py")
    print("valk dataset check datasets/tenure-v1")
    print("valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1.2 --concurrency 8")
    print("valk agent push ./agent")
    print(f"valk run start --agent oracle {ds} --concurrency 8 --label v1.2-oracle")
    print(f"valk run start --agent tenure-agent --model deepseek-v4.1-flash {ds} --task-range 0:4 --concurrency 4 --label v1.2-ds-smoke")
    print(f"valk run start --agent tenure-agent --model deepseek-v4.1-flash {ds} --task-range 0:48 --concurrency 8 --label v1.2-ds-alone")
    print("# Claude models need the anthropic-key secret saved in Valkyrie first:")
    for m in MODELS:
        print(f"#   valk run start --agent tenure-agent --model anthropic/{m} {ds} --concurrency 8 "
              f"-s ANTHROPIC_API_KEY anthropic-key -k trial 0 --label v1.2-{m}-t0")
    print("python3 valk_pull.py --root results/valk 31e43336-3b70-4754-8e68-f210bec5a917 2a2ff9f5-dff3-4cae-b935-59c31f279b69")
    print("python3 valk_pull.py --root results/valk/smoke 77d28179-b44c-4d3b-9b8c-48677ea927ee")
    for run, label in VALK_RUNS.items():
        print(f"#   {label}: {run}")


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
