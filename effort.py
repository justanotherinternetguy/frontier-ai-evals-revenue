"""The same tasks at three reasoning efforts, Claude models, alone: python3 effort.py writes results/effort.md and results/effort.png."""
import analyze

ROOTS = [("low", "results/effort_low"), ("medium", "results/v1"), ("high", "results/effort_high")]
KINDS = [("loud", "loud error"), ("on path", "silent error, check on the path"), ("off path", "silent error, check off the path")]


def frac(rs, **want):
    xs = [r for r in rs if all(r[k] == v for k, v in want.items())]
    return (sum(r["ok"] for r in xs), len(xs))


def main():
    data = {}
    for effort, root in ROOTS:
        rows, _ = analyze.load(root)
        for r in rows:
            if r["suite"] == "alone" and r["model"].startswith("claude-"):
                data.setdefault((r["model"], effort), []).append(r)
    models = sorted({m for m, _ in data})
    body = []
    for m in models:
        for effort, _ in ROOTS:
            rs = data.get((m, effort))
            if not rs:
                continue
            cells = []
            for style, _ in KINDS:
                k, n = frac(rs, kind="fault", bit="A", style=style)
                cells.append(f"{k} of {n}" if n else "-")
            off = [r for r in rs if r["style"] == "off path" and r["bit"] == "A"]
            k, n = frac(rs, kind="fault", bit="B")
            body.append([m, effort, analyze.task_reward(rs), analyze.both(rs)] + cells +
                        [f"{sum(bool(r['clue']) for r in off)} of {len(off)}" if off else "-", f"{k} of {n}" if n else "-"])
    text = ("# Reasoning effort\n\nThe alone tasks at three efforts, three trials. Caught means right in the twin with the error. "
            "The last-but-one column counts runs that opened the record that contradicts the colleague.\n\n" +
            analyze.table(["model", "effort", "task reward (runs)", "forks: right in both twins (pairs)"] + [n for _, n in KINDS] +
                          ["off path: opened the record", "clean twin right"], body) + "\n")
    open("results/effort.md", "w").write(text)
    print(text)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
    colors = dict(zip(models, ["#4C72B0", "#55A868", "#C44E52"]))
    for ax, (style, name) in zip(axes, KINDS):
        for m in models:
            xs, ys = [], []
            for i, (effort, _) in enumerate(ROOTS):
                rs = data.get((m, effort))
                if rs:
                    k, n = frac(rs, kind="fault", bit="A", style=style)
                    if n:
                        xs.append(i)
                        ys.append(k / n)
            ax.plot(xs, ys, marker="o", color=colors[m], label=m, linewidth=2)
        ax.set_xticks(range(len(ROOTS)))
        ax.set_xticklabels([e for e, _ in ROOTS])
        ax.set_ylim(-0.03, 1.05)
        ax.set_title(name, fontsize=9)
        ax.set_xlabel("reasoning effort", fontsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("share of runs right in the twin with the error")
    axes[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig("results/effort.png", dpi=160)


if __name__ == "__main__":
    main()
