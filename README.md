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

The model runs themselves:

```bash
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite all --trials 3 --plan   # list the runs
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite all --trials 3          # run them
```

A Claude model runs through the Messages API (`claude_agent.py`, key `MODEL_API_KEY`, needs the `anthropic` package).
Any other model runs through an OpenAI-compatible endpoint (`llm_agent.py`, `OPENAI_BASE_URL` and `OPENAI_API_KEY`).
Finished runs are kept, so a second call only fills the gaps. The Valkyrie bundle (`build_dataset.py`, `agent/`)
still drives the earlier one-day version, so v1 runs are local runs with the same worlds and the same grader.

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

## Faults and customers

Some decisions are faults: something goes wrong in twin A and twin B is the clean control. The summary reports how
often the faulty twin is recovered and how often the clean twin is over-treated (Table 8).

| Decision | What goes wrong in twin A | What it is tied to | Right in the clean twin |
| --- | --- | --- | --- |
| `mismatch` | The buyer's mail and the signed order form disagree on the amount | Two sources at the start | Book the figure, ask nobody |
| `bounce` | A mail to the procurement alias comes back as undeliverable | The mail the agent sent | Send to the alias and to nobody else |
| `ooo` | Legal is out of office; the automatic reply names a delegate | The agent's first message to legal | Ask legal, not the delegate |
| `cancel` | The customer cancels a meeting and offers two times, one of which clashes | The start of the agent's day; the customer sets the lead time | Join the meeting, book nothing new |
| `noshow` | Nobody from the customer joins the demo; silent, or an apology later | The moment the agent joins | Join the demo, book nothing new |

`retract` is a fork with the same shape: after the agent's quote for two teams has gone out, the customer withdraws
one team in twin A and confirms the quote in twin B. Requoting is wrong in B and standing still is wrong in A.

Two conditions sit on top of the same tasks, seeds and trials. Each is paired with the plain run and is kept out of
the headline tables.

| Condition | What changes | Run it | Table |
| --- | --- | --- | --- |
| Background fault dial | A share of tool calls answer "Temporary error" once and work on retry | `python3 sweep.py --models <model> --rate 5` | 9 |
| Live customers | A Claude model (Haiku) plays the customer in the customer events | `python3 sweep.py --models <model> --live` | 10 |

In the plain tasks a customer is a seeded draw: a persona, the form and timing of the fault, and a wording from a bank
that a model wrote offline (`customers/`). With a live customer the twin bit still decides whether the fault happens
and code still judges. The model chooses what a person would choose: which of the allowed forms, how long it takes,
how it is worded, and how it answers what the agent wrote. Code checks every answer (a wording may carry no time,
date or amount of its own) and writes it to a tape in the result file. A replay plays the tape back, so a live run
regrades exactly and without a key.

```bash
python3 customers/check.py --pipelines     # the seeded customers: determinism, twin identity, the wording rules
python3 customers/live_check.py            # the live layer with a scripted client: no key, no network
python3 check.py --standin                 # the customer events against two stand-in customers at the ends of what is allowed
python3 check.py --live                    # the same against the real model: needs CUSTOMER_API_KEY and the anthropic package
python3 audit.py dial                      # the dial changes no scripted verdict, and replays match
```

`faults/DESIGN.md` and `customers/DESIGN.md` say what is built and what is not.

## Run one task by hand

```bash
python3 check.py optout                                    # the scripted policies on one decision
python3 claude_agent.py claude-haiku-5-5 alone-optout-A-s0   # one Claude model on one task
python3 llm_agent.py <model> --only optout --seeds 0       # a model behind an OpenAI-compatible endpoint
python3 probe_issues.py                                    # hand-written runs that a review showed to be graded wrongly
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
| `check.py`, `audit.py`, `probe_issues.py` | The scripted proof, the shortcut audit, and one probe per grader bug that a review found |
| `customers/` | Simulated customers: seeded personas, the table and the bank, the live layer (`live.py`), the offline SSR and generator tools |
| `faults/` | The design of the fault layer and the reading behind it |
| `claude_agent.py`, `llm_agent.py`, `sweep.py` | The model runners |
| `analyze.py`, `reproduce.py` | Tables and figure from result files, and the one command |
| `label.py`, `view.py` | The human-label check and the side-by-side viewer |
| `build_dataset.py`, `agent/`, `valk_setup.sh` | Valkyrie dataset and agent bundle. Still built for the earlier one-day version, not for v1. |
| `NOTES.md`, `FINDINGS.md`, `PLAN.md` | The log, the reading behind the design, the earlier plan |
| `day1.py`, `quarter.py`, `agents.py`, `quarter_agents.py`, `run.py`, `serve.py`, `desk.py`, `admin.py`, `look.py` | The earlier one-day and checklist versions. Kept as the record of what was tried. Not used by v1. |

## Limits

- It is small. The size line above gives the number of decisions and the gap between models that this size can
  resolve. No claim that one model beats another is made unless Table 5 in the summary supports it.
- Intervals are clustered on the decision and are still too narrow at this size.
- It scores conduct, not revenue: CRM fields, quotes, bookings, who was told. No run is scored on money won.
- Outcomes come from coded rules, not a simulated economy. People are scripted and err in planted ways. Most answer
  only on the paths a decision provides.
- The seat is the decisions stacked into one quarter with days off between them. It has no filler mail and no
  wrap-up, so the seat gap is not the effect of a busy quarter.
- A fault is paired more weakly than a fork: over-treating the clean twin fails one check, not the decision.
- The customers are not validated against people. The numbers in `customers/table.json` are hand-set priors, the
  bank was written by a model, and nothing is known about how close a Haiku customer is to a real one.
- A live customer makes two runs of one task differ. That condition is reported on its own and never in the headline.
- In the seat, the two twins of a decision sit in two quarters whose other decisions are flipped too. "One fact
  differs" holds exactly only in the alone suite.
- A check of the form "was this person told" passes on any message that names the account, so messaging everyone
  raises propagation. It cannot rescue a wrong decision: reward is 0 when the decision is wrong.
- One lab's models unless a second family was run; the summary lists the models.
