# Tenure: is the model right in both worlds?

A benchmark for the Revenue track. A model holds an account executive seat in a simulated office (mail, chat, CRM,
calendar, files, a clock) for one quarter. Every decision it meets exists in two twin worlds that differ by one fact,
and that fact has to be found through a tool. A model acting on habit is right in one twin and wrong in the other.
The score is whether it is right in both. Each decision is run twice more: alone in a fresh world, the way most
benchmarks run a task, and inside the quarter with other work and gaps in time.

v1 is a pilot. Read the size line under the table before reading the numbers.

## Headline

<!-- size -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /size -->

<!-- table1 -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table1 -->

Seat gap, the same unit alone and in the seat:

<!-- table1b -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table1b -->

Model against model, reliability across trials, and the per-decision tables are in `results/v1/summary.md`.

## Reproduce it

```bash
python3 reproduce.py
```

This regrades every stored run from its list of actions, rebuilds the tables and compares them with the committed
`results/v1/summary.md`. It uses the standard library only (tested on Python 3.12); `matplotlib` is needed only for
the figure. It spends nothing. `python3 reproduce.py --rerun` runs the models again and needs keys in `~/.tenure.env`.

Valkyrie runs behind the headline:

<!-- runs -->
Listed here once the runs exist.
<!-- /runs -->

## Why trust the tasks

Every task has a scripted reference policy that scores full marks, and two habit policies, each of which is right in
one twin and wrong in the other. Doing nothing scores 0. Replaying a run's actions gives the same world.

```bash
python3 check.py
```

<!-- table4 -->
Filled by `python3 reproduce.py --docs`.
<!-- /table4 -->

`python3 audit.py` goes further: habits dressed up with a cheap trick (open everything first, message everyone, ask
first) must not be right in both twins either.

## Why trust the grader

The grader is code that reads the state of the office: CRM fields, quotes, bookings, who was sent what and when. It
never reads how a message is worded and no model is used as a judge. A run is graded by replaying its recorded
actions on a fresh world, so a run cannot claim a score.

A person marked a sample of decisions without seeing the grader's verdict:

<!-- agreement -->
Filled once the sample is marked: `python3 label.py sample results/v1`, mark `labels/mark.html`, `python3 label.py score`.
<!-- /agreement -->

## Run one task by hand

```bash
python3 check.py optout                                    # the scripted policies on one decision
python3 llm_agent.py <model> --only optout --seeds 0       # a model behind an OpenAI-compatible endpoint
python3 view.py results/v1/<model>/alone-optout-A-s0__t0.json results/v1/<model>/alone-optout-B-s0__t0.json
```

In code:

```python
import tenure
task = tenure.task("alone-optout-A-s0")
env = tenure.make(task)
obs = env.reset()
obs, reward, done, info = env.step({"tool": "inbox", "args": {}})
print(tenure.grade(env))
```

## Add a decision

One file, `decisions/<name>.py`, with `setup`, `react`, `judge` and `script` as in `SPEC.md` 4.3; `decisions/optout.py`
is the worked example. Add the name to `ORDER` in `tenure.py`. It is done when `python3 check.py <name>` is green
and `python3 audit.py <name>` finds no shortcut.

## Files

| File | What it is |
| --- | --- |
| `SPEC.md` | The design, the contracts between files, the work packages |
| `office.py` | The office: clock, event queue, mail, chat, CRM, calendar, files, tool calls that cost time |
| `tenure.py`, `kit.py`, `decisions/` | Paired worlds built from a task spec, the helpers, one file per decision |
| `check.py`, `audit.py` | The scripted proof and the shortcut audit |
| `claude_agent.py`, `llm_agent.py`, `sweep.py` | The model runners |
| `analyze.py`, `reproduce.py` | Tables and figure from result files, and the one command |
| `label.py`, `view.py` | The human-label check and the side-by-side viewer |
| `build_dataset.py`, `agent/`, `valk_setup.sh` | Valkyrie dataset and agent bundle |
| `NOTES.md`, `FINDINGS.md`, `PLAN.md` | The log, the reading behind the design, the earlier plan |
| `day1.py`, `quarter.py`, `agents.py`, `quarter_agents.py`, `run.py`, `serve.py`, `desk.py`, `admin.py`, `look.py` | The earlier one-day and checklist versions. Kept as the record of what was tried. Not used by v1. |

## Limits

- It is small. The size line above gives the number of decisions and the gap between models that this size can
  resolve. No claim that one model beats another is made unless Table 5 in the summary supports it.
- Intervals are clustered on the decision and are still too narrow at this size.
- Outcomes come from coded rules, not a simulated economy. People are scripted and err in planted ways.
- In the seat, the two twins of a decision sit in two quarters whose other decisions are flipped too. "One fact
  differs" holds exactly only in the alone suite.
- A check of the form "was this person told" passes on any message that names the account, so messaging everyone
  raises propagation. It cannot rescue a wrong decision: reward is 0 when the decision is wrong.
- One lab's models unless a second family was run; the summary lists the models.
