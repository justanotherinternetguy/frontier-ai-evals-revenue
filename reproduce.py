"""One command for the headline results.
python3 reproduce.py           prove the tasks with scripted policies, regrade every stored model run from its action list, rebuild every table
python3 reproduce.py --valk    print the Valkyrie commands that produced the stored runs
python3 reproduce.py --rerun   run the models again locally (costs money; needs a key in ~/.tenure.env)"""
import glob
import json
import subprocess
import sys

import argparse
import os

import analyze
import effort
import output
import stats
import tenure as T

ROOT = "results/v1"
ROOTS = [ROOT, "results/effort_low", "results/effort_high", "results/valk"]
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
TRIALS = 3
JUDGE = "claude-sonnet-5-5"


def regrade():
    same = diff = 0
    for path in sorted(p for root in ROOTS for p in glob.glob(f"{root}/*/*__t*.json")):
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


VALK_DS = "tenure/tenure-v1@v1.3"
VALK_RUNS = {"bce9f239-0851-4da6-9788-b10a830e4468": "v1.3-oracle", "4849cb27-7ff3-434b-a54b-3f5e5f893a56": "v1.3-ds-alone",
             "06c2fc95-618a-4edc-9cd2-1395c374180d": "v1.3-kimi-smoke", "94ecaf8c-64b2-4634-8ff8-f1f172861994": "v1.3-kimi-alone"}
KIMI = "-s TENURE_BASE_URL modal-url-kimi-pro -s TENURE_API_MODEL modal-name-kimi-pro -s TENURE_AUTH_TOKEN modal-model-key"


def valk():
    ds = f"--dataset {VALK_DS} --provider modal"
    print("python3 build_dataset.py")
    print("valk dataset check datasets/tenure-v1")
    print("valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1.3 --concurrency 8")
    print("valk agent push ./agent")
    print(f"valk run start --agent oracle {ds} --concurrency 8 --label v1.3-oracle")
    print(f"valk run start --agent tenure-agent --model deepseek-v4.1-flash {ds} --task-range 0:60 --concurrency 8 --label v1.3-ds-alone")
    print(f"valk run start --agent tenure-agent --model kimi-k3.1-pro {ds} --task-range 0:2 --concurrency 2 {KIMI} --label v1.3-kimi-smoke")
    print(f"valk run start --agent tenure-agent --model kimi-k3.1-pro {ds} --task-range 0:60 --concurrency 8 {KIMI} --label v1.3-kimi-alone")
    print("# Claude models need the anthropic-key secret saved in Valkyrie first:")
    for m in MODELS:
        print(f"#   valk run start --agent tenure-agent --model anthropic/{m} {ds} --concurrency 8 "
              f"-s ANTHROPIC_API_KEY anthropic-key -k trial 0 --label v1.3-{m}-t0")
    print("python3 valk_pull.py --root results/valk bce9f239-0851-4da6-9788-b10a830e4468 4849cb27-7ff3-434b-a54b-3f5e5f893a56 "
          "94ecaf8c-64b2-4634-8ff8-f1f172861994")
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
    effort.main()
    stats.main(ROOT)
    if os.path.isdir(os.path.join(output.OUT, JUDGE)):
        output.table_cmd(argparse.Namespace(judge=JUDGE, out=None, quiet=True))
        print("output grading (stored judge verdicts, no model call): results/output.md")
    print("statistics: results/v1/stats.md")
    print("\nscripted proof:", "green" if proof else "NOT GREEN", "| stored runs regrade:", "identical" if graded else "DIFFERENT")
    sys.exit(0 if proof and graded else 1)
