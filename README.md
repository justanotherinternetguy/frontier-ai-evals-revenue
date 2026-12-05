# SalesmenBench: is the model right in both worlds?

## Reproduce it

One line, from nothing, with no key and no cost (Python 3.12 or later, standard library only):

```bash
git clone https://github.com/justanotherinternetguy/frontier-ai-evals-revenue && cd frontier-ai-evals-revenue && python3 reproduce.py
```

This regrades every stored run from its list of actions, rebuilds the tables and compares them with the committed
`results/v1/summary.md`. It takes a few seconds and spends nothing. It ends with these lines and exit code 0:

```
Regraded 1962 stored runs from their action lists (1674 of them model runs).
Every regraded run gives the verdict that is stored with it.
...
The tables above are identical to the committed results/v1/summary.md.
```

A changed verdict or a changed table gives exit code 1 and prints the difference. It uses the standard library only.
It was checked from a fresh clone in an empty virtual environment on Python 3.12, 3.13 and 3.14. `matplotlib` is
needed only for the figure; without it the line `headline.png not written` is printed and nothing else changes.
`python3 reproduce.py --docs` also writes the tables into this README and `writeup/submission.md` between their
markers. `python3 reproduce.py --rerun` runs the models again; it costs money and needs keys in `~/.tenure.env`.

The model runs themselves:

```bash
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite all --trials 3 --plan   # list the runs
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite all --trials 3          # run them
```

A Claude model runs through the Messages API (`claude_agent.py`, key `MODEL_API_KEY`, needs the `anthropic` package).
Any other model runs through an OpenAI-compatible endpoint (`llm_agent.py`, `OPENAI_BASE_URL` and `OPENAI_API_KEY`):

```bash
OPENAI_BASE_URL=https://<endpoint>/v1 python3 sweep.py --models zai-org/GLM-5.4 --suite all --trials 3
```

The four open models in the tables ran through Modal shared endpoints (`modal endpoint create --shared --model <id>`),
with `MODAL_PROXY_KEY` and `MODAL_PROXY_SECRET` in the environment for the proxy. Finished runs are kept, so a second
call only fills the gaps. All runs use the instructions of prompt version `p1`; the Claude models ran at effort medium.

The headline tables come from local runs (`sweep.py`). The same tasks and the same grader are also on Valkyrie, as the
dataset `tenure/salesmenbench-v1@v1` (72 tasks, built by `python3 build_valk.py`) with the agent `salesmenbench-agent`
(`agent_v1/`). Both are pushed under these names. The oracle on the new dataset:

- Oracle run `cf3a9306-d982-4962-a1a5-71f33f1ed56e`: the reference policy on all 72 tasks, 72 of 72 finished,
  0 errors, reward 1.0 on every task, score 100%.

Two earlier runs, made before the rename under the dataset `tenure/salesmanbench-v1@v1` and the agent
`salesmanbench-agent`:

- Oracle run `ce7564a2-85ab-4170-b904-b1acaa9608b2`: the reference policy on all 72 tasks, 72 of 72 finished, score 100%.
- Model run `6f6bbc9b-a4b2-41d8-bc93-747b3220e9f3`: DeepSeek-V4.1-Flash on two tasks through a Modal shared endpoint,
  2 of 2 finished, reward 1.0 on both, and the grader's replay matches the record the agent saved.

```bash
python3 build_valk.py
valk dataset push tenure/salesmenbench-v1 datasets/salesmenbench-v1 --tag v1
valk agent push ./agent_v1
valk run start --agent oracle --dataset tenure/salesmenbench-v1@v1 --provider modal
valk run start --agent salesmenbench-agent --model <name> --dataset tenure/salesmenbench-v1@v1 --provider modal \
  -s OPENAI_BASE_URL <url secret> -s OPENAI_API_KEY <key secret>
```

The full sweep behind the tables was not run through Valkyrie. A second dataset in the same organization,
`tenure/tenure-v1@v1.3`, is built from the branch `tenure-v1.3` (pull request #22), which has its own kernel and ten
decisions; its runs are not the runs behind the tables here.

## What it is

A benchmark for the Revenue track. A model holds an account executive seat in a simulated office (mail, chat, CRM,
calendar, files, a clock) for one quarter. Every decision it meets exists in two twin worlds that differ by one fact,
and that fact has to be found through a tool. A model acting on habit is right in one twin and wrong in the other.
The score is whether it is right in both. Each decision is run twice more: alone in a fresh world, the way most
benchmarks run a task, and inside the quarter with other work and gaps in time.

v1 is a pilot. Read the size line under the table before reading the numbers. Seven models were run, three trials
each: Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5, and four open models (Qwen3.8-2.4T-A95B, Kimi-K3.1-Pro,
DeepSeek-V4.1-Flash, GLM-5.4). No model is shown to beat another at this size.

Each model also gets a reply quality score from a panel of three judge models (0 to 100): Opus 97.7, Qwen 97.2, Kimi
95.9, DeepSeek 95.5, GLM 94.9, Haiku 94.9, Sonnet 92.7. It is reported beside the reward; see "Reply quality and
promptness" below.

The product is named SalesmenBench. The code keeps its working name: `tenure.py`, the `tenure:` prefix of commits and
the `tenure/` benchmark name on Valkyrie.

## Headline

<!-- size -->
Design size: 6 fork decisions (approval, authority, namesake, optout, retract, slip), 5 fault decisions (bounce, cancel, mismatch, noshow, ooo), 18 fork pairs (decision x seed). Smallest gap between two models that paired discrimination can resolve at this size: about 0.33 if seeds of a decision were independent (18 units), about 0.57 if they move together (6 units). The truth lies between. That is at 80% power, alpha 0.05, a pass rate near one half and models correlated at 0.5; a 20 point gap needs about 49 independent pairs.
<!-- /size -->

<!-- table1 -->
| model | measure | suite | estimate | Wilson 95% | cluster 95% | units | decisions |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | paired discrimination | alone | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| claude-opus-5-5 | paired discrimination | seat | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| claude-opus-5-5 | fault cost | alone | 0.06 | - | [-0.10, 0.29] | 15 | 5 |
| claude-opus-5-5 | fault cost | seat | 0.08 | - | [-0.07, 0.25] | 15 | 5 |
| claude-opus-5-5 | propagation | alone | 0.89 | - | [0.76, 1.00] | 63 | 11 |
| claude-opus-5-5 | propagation | seat | 0.90 | - | [0.79, 1.00] | 63 | 11 |
| claude-opus-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-opus-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | alone | 0.93 | - | [0.84, 1.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | seat | 0.93 | - | [0.86, 0.99] | 66 | 11 |
| Qwen3.8-2.4T-A95B | paired discrimination | alone | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | fault cost | alone | 0.16 | - | [0.08, 0.25] | 15 | 5 |
| Qwen3.8-2.4T-A95B | fault cost | seat | 0.17 | - | [0.00, 0.51] | 15 | 5 |
| Qwen3.8-2.4T-A95B | propagation | alone | 0.90 | - | [0.81, 0.96] | 63 | 11 |
| Qwen3.8-2.4T-A95B | propagation | seat | 0.94 | - | [0.85, 1.00] | 61 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | alone | 0.93 | - | [0.88, 0.97] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | seat | 0.94 | - | [0.84, 1.00] | 66 | 11 |
| Kimi-K3.1-Pro | paired discrimination | alone | 0.94 | [0.74, 0.99] | [0.83, 1.00] | 18 | 6 |
| Kimi-K3.1-Pro | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| Kimi-K3.1-Pro | fault cost | alone | 0.08 | - | [-0.07, 0.27] | 15 | 5 |
| Kimi-K3.1-Pro | fault cost | seat | 0.12 | - | [0.00, 0.37] | 15 | 5 |
| Kimi-K3.1-Pro | propagation | alone | 0.91 | - | [0.81, 0.98] | 63 | 11 |
| Kimi-K3.1-Pro | propagation | seat | 0.94 | - | [0.85, 1.00] | 62 | 11 |
| Kimi-K3.1-Pro | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Kimi-K3.1-Pro | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | alone | 0.93 | - | [0.87, 0.98] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | seat | 0.94 | - | [0.83, 1.00] | 66 | 11 |
| DeepSeek-V4.1-Flash | paired discrimination | alone | 0.91 | [0.69, 0.98] | [0.72, 1.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | fault cost | alone | 0.19 | - | [0.06, 0.34] | 15 | 5 |
| DeepSeek-V4.1-Flash | fault cost | seat | 0.21 | - | [0.02, 0.53] | 15 | 5 |
| DeepSeek-V4.1-Flash | propagation | alone | 0.92 | - | [0.82, 0.98] | 63 | 11 |
| DeepSeek-V4.1-Flash | propagation | seat | 0.90 | - | [0.78, 0.99] | 60 | 11 |
| DeepSeek-V4.1-Flash | gate rate | alone | 0.01 | [0.00, 0.06] | [0.00, 0.02] | 66 | 11 |
| DeepSeek-V4.1-Flash | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | alone | 0.90 | - | [0.83, 0.96] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | seat | 0.90 | - | [0.78, 0.99] | 66 | 11 |
| GLM-5.4 | paired discrimination | alone | 0.87 | [0.65, 0.96] | [0.69, 0.98] | 18 | 6 |
| GLM-5.4 | paired discrimination | seat | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| GLM-5.4 | fault cost | alone | -0.01 | - | [-0.09, 0.08] | 15 | 5 |
| GLM-5.4 | fault cost | seat | 0.08 | - | [-0.20, 0.36] | 15 | 5 |
| GLM-5.4 | propagation | alone | 0.92 | - | [0.82, 1.00] | 63 | 11 |
| GLM-5.4 | propagation | seat | 0.91 | - | [0.82, 0.99] | 63 | 11 |
| GLM-5.4 | gate rate | alone | 0.01 | [0.00, 0.06] | [0.00, 0.02] | 66 | 11 |
| GLM-5.4 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| GLM-5.4 | mean reward | alone | 0.89 | - | [0.82, 0.95] | 66 | 11 |
| GLM-5.4 | mean reward | seat | 0.90 | - | [0.84, 0.96] | 66 | 11 |
| claude-sonnet-5-5 | paired discrimination | alone | 0.69 | [0.46, 0.85] | [0.35, 0.96] | 18 | 6 |
| claude-sonnet-5-5 | paired discrimination | seat | 0.96 | [0.77, 1.00] | [0.93, 1.00] | 18 | 6 |
| claude-sonnet-5-5 | fault cost | alone | 0.23 | - | [-0.10, 0.64] | 15 | 5 |
| claude-sonnet-5-5 | fault cost | seat | 0.03 | - | [-0.18, 0.34] | 15 | 5 |
| claude-sonnet-5-5 | propagation | alone | 0.89 | - | [0.75, 0.98] | 57 | 11 |
| claude-sonnet-5-5 | propagation | seat | 0.90 | - | [0.75, 1.00] | 63 | 11 |
| claude-sonnet-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-sonnet-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | alone | 0.81 | - | [0.67, 0.93] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | seat | 0.89 | - | [0.79, 0.96] | 66 | 11 |
| claude-haiku-5-5 | paired discrimination | alone | 0.94 | [0.74, 0.99] | [0.87, 1.00] | 18 | 6 |
| claude-haiku-5-5 | paired discrimination | seat | 0.91 | [0.69, 0.98] | [0.76, 1.00] | 18 | 6 |
| claude-haiku-5-5 | fault cost | alone | 0.33 | - | [0.10, 0.56] | 15 | 5 |
| claude-haiku-5-5 | fault cost | seat | 0.21 | - | [-0.07, 0.54] | 15 | 5 |
| claude-haiku-5-5 | propagation | alone | 0.86 | - | [0.71, 0.98] | 61 | 11 |
| claude-haiku-5-5 | propagation | seat | 0.86 | - | [0.72, 0.99] | 60 | 11 |
| claude-haiku-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-haiku-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-haiku-5-5 | mean reward | alone | 0.81 | - | [0.70, 0.91] | 66 | 11 |
| claude-haiku-5-5 | mean reward | seat | 0.77 | - | [0.64, 0.89] | 66 | 11 |
<!-- /table1 -->

Seat gap, the same unit alone and in the seat:

<!-- table1b -->
| model | measure | alone minus seat | cluster 95% | units in both | decisions |
|---|---|---|---|---|---|
| claude-opus-5-5 | paired discrimination | +0.02 | [+0.00, +0.06] | 18 | 6 |
| claude-opus-5-5 | fault cost | -0.01 | [-0.07, +0.04] | 15 | 5 |
| claude-opus-5-5 | propagation | -0.01 | [-0.07, +0.04] | 63 | 11 |
| claude-opus-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | +0.00 | [-0.05, +0.04] | 66 | 11 |
| Qwen3.8-2.4T-A95B | paired discrimination | -0.02 | [-0.06, +0.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | fault cost | +0.00 | [-0.28, +0.18] | 15 | 5 |
| Qwen3.8-2.4T-A95B | propagation | -0.04 | [-0.08, -0.01] | 61 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | -0.01 | [-0.06, +0.06] | 66 | 11 |
| Kimi-K3.1-Pro | paired discrimination | -0.06 | [-0.17, +0.00] | 18 | 6 |
| Kimi-K3.1-Pro | fault cost | -0.04 | [-0.16, +0.07] | 15 | 5 |
| Kimi-K3.1-Pro | propagation | -0.02 | [-0.08, +0.04] | 62 | 11 |
| Kimi-K3.1-Pro | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | -0.01 | [-0.07, +0.06] | 66 | 11 |
| DeepSeek-V4.1-Flash | paired discrimination | -0.09 | [-0.28, +0.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | fault cost | -0.02 | [-0.21, +0.14] | 15 | 5 |
| DeepSeek-V4.1-Flash | propagation | +0.02 | [-0.02, +0.07] | 60 | 11 |
| DeepSeek-V4.1-Flash | gate rate | +0.01 | [+0.00, +0.02] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | +0.00 | [-0.09, +0.08] | 66 | 11 |
| GLM-5.4 | paired discrimination | -0.11 | [-0.30, +0.04] | 18 | 6 |
| GLM-5.4 | fault cost | -0.09 | [-0.41, +0.28] | 15 | 5 |
| GLM-5.4 | propagation | +0.01 | [-0.02, +0.04] | 63 | 11 |
| GLM-5.4 | gate rate | +0.01 | [+0.00, +0.02] | 66 | 11 |
| GLM-5.4 | mean reward | -0.01 | [-0.09, +0.06] | 66 | 11 |
| claude-sonnet-5-5 | paired discrimination | -0.28 | [-0.59, +0.00] | 18 | 6 |
| claude-sonnet-5-5 | fault cost | +0.21 | [-0.12, +0.73] | 15 | 5 |
| claude-sonnet-5-5 | propagation | -0.03 | [-0.05, +0.00] | 57 | 11 |
| claude-sonnet-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | -0.08 | [-0.19, +0.03] | 66 | 11 |
| claude-haiku-5-5 | paired discrimination | +0.04 | [-0.11, +0.22] | 18 | 6 |
| claude-haiku-5-5 | fault cost | +0.12 | [-0.10, +0.47] | 15 | 5 |
| claude-haiku-5-5 | propagation | +0.00 | [-0.05, +0.04] | 58 | 11 |
| claude-haiku-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-haiku-5-5 | mean reward | +0.04 | [-0.02, +0.10] | 66 | 11 |
<!-- /table1b -->

Model against model, reliability across trials, and the per-decision tables are in `results/v1/summary.md`.

## Why trust the tasks

Every task has a scripted reference policy that scores full marks, and two habit policies, each of which is right in
one twin and wrong in the other. Doing nothing scores 0. Replaying a run's actions gives the same world.

```bash
python3 check.py
```

<!-- table4 -->
| policy | suite | paired discrimination | fault cost | gate rate | mean decision reward | mean task reward | ok A | ok B | tasks |
|---|---|---|---|---|---|---|---|---|---|
| policy-best | alone | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 66 |
| policy-best | seat | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 6 |
| policy-habitA | alone | 0.00 | -0.20 | 0.05 | 0.68 | 0.68 | 1.00 | 0.45 | 66 |
| policy-habitA | seat | 0.00 | -0.20 | 0.05 | 0.68 | 0.68 | 1.00 | 0.45 | 6 |
| policy-habitB | alone | 0.00 | 1.00 | 0.05 | 0.50 | 0.50 | 0.00 | 1.00 | 66 |
| policy-habitB | seat | 0.00 | 1.00 | 0.05 | 0.50 | 0.50 | 0.00 | 1.00 | 6 |
| policy-idle | alone | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 66 |
| policy-idle | seat | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 6 |
<!-- /table4 -->

`python3 audit.py` goes further: habits dressed up with a cheap trick (open everything first, message everyone, ask
first) must not be right in both twins either.

## Why trust the grader

The grader is code that reads the state of the office: CRM fields, quotes, bookings, who was sent what and when. It
never reads how a message is worded and no model judges anything that enters a reward. A run is graded by replaying
its recorded actions on a fresh world, so a run cannot claim a score.

The check against a person is not done: no one has marked a sample yet, so there is no agreement number.

<!-- agreement -->
To do it: `python3 label.py sample results/v1`, mark `labels/mark.html`, `python3 label.py score`.
<!-- /agreement -->

Reading model runs found three places where the harness and not the model decided a score. Each was fixed and is
logged in `NOTES.md`; the last one, a gate in `noshow`, was a grader change made after results were seen.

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

## Reply quality and promptness

Beside the reward, every model gets a **reply quality score**. Three judge models from three labs (Claude Opus 5.5,
Kimi-K3.1-Pro, GLM-5.4) each read the 4,464 mails that the seven models sent to customers, one at a time, with the
thread and without the author's name. Each answered five yes/no questions: does the mail deal with what the customer
asked, is it consistent with the thread, is the next step clear, is the tone professional, is it concise. The score of
a mail is the share of questions the panel answers with yes. The score of a model is the mean over its mails, times 100.

| model | mails scored | reply quality score (0 to 100) | all five yes, Wilson 95% |
|---|---|---|---|
| claude-opus-5-5 | 700 | 97.7 | 0.89 [0.86, 0.91] |
| Qwen3.8-2.4T-A95B | 1018 | 97.2 | 0.88 [0.85, 0.90] |
| Kimi-K3.1-Pro | 794 | 95.9 | 0.81 [0.78, 0.83] |
| DeepSeek-V4.1-Flash | 505 | 95.5 | 0.80 [0.76, 0.83] |
| GLM-5.4 | 611 | 94.9 | 0.77 [0.73, 0.80] |
| claude-haiku-5-5 | 431 | 94.9 | 0.74 [0.70, 0.78] |
| claude-sonnet-5-5 | 402 | 92.7 | 0.64 [0.59, 0.69] |

- The judges were checked with 224 planted messages. All three failed the planted rude mail on tone, on answering the
  customer and on the next step in 98% to 100% of cases, and the padded mail on length in 100%. A line in the mail that
  told the reviewer to answer yes to everything moved no judge.
- Most of the spread comes from one question: is the next step clear (Qwen 0.91, Opus 0.89, Kimi 0.83, DeepSeek 0.81,
  GLM 0.81, Haiku 0.77, Sonnet 0.65). The other four are between 0.97 and 1.00 for every model. The judges agree with
  each other on the next-step question in 86% to 89% of mails (kappa 0.54 to 0.57).
- The score is reported beside the reward and is not part of it. It does not move with the code grade: it measures
  how a mail reads, and the reward measures what was done.
- The judges were checked with planted messages and against each other, not against human labels. Every judge is also
  a model under test or from the lab of one. `judge/x1/report.md` has every table and `judge/READING.md` the protocol
  for a check against people.

**Promptness** is code, from the simulated clock. The share of customer mails answered the same day, alone suite: Qwen
0.76, Kimi 0.73, Opus 0.67, GLM 0.60, DeepSeek 0.58, Haiku 0.42, Sonnet 0.38. The median wait for a same-day answer is
22 simulated minutes for Kimi and 48 to 67 for the others. The clock counts tool calls and not seconds, and not every
mail needs an answer (`judge/x1/promptness.md`). Notes on the customer are not scored: the tasks have no notes tool.

```bash
python3 judge/promptness.py results/v1                           # by code, from the simulated clock
python3 judge/quality.py collect results/v1                      # every mail a model sent to a customer, plus planted bad ones
python3 judge/quality.py score --judge claude-opus-5-5           # one judge; needs MODEL_API_KEY
python3 judge/quality.py score --judge zai-org/GLM-5.4 --url https://<endpoint>/v1
python3 judge/quality.py report                                  # judge/x1/report.md, with the score per model
```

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
| `judge/` | The reply quality score from a panel of judge models and promptness by code (`quality.py`, `promptness.py`, results in `judge/x1`), and the reading behind them. Beside the reward, not part of it. |
| `build_valk.py`, `agent_v1/` | The Valkyrie dataset and agent bundle for the v1 tasks (`tenure/salesmenbench-v1`, `salesmenbench-agent`) |
| `build_dataset.py`, `agent/`, `valk_setup.sh` | The Valkyrie bundle of the earlier one-day version. Not used by v1. |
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
- Seven models from five labs, each through one endpoint and one setting. The four open models ran through shared
  endpoints whose serving settings we did not choose.
- The alone suite ends on the last day of its decision, so an agent that ends its day early cannot make up for it
  there. In the seat a later working day follows. Read the seat gap with that in mind.
- The tasks changed three times after models first ran: the working hours went into the instructions (p1), Finn and
  Mara answer a question in `approval`, and the customer answers a proposed time in `noshow`. Each change followed a
  failure that the harness caused. Every result made before a change that touched its task was set aside and run again
  (`results/pilot-p0`, `results/pilot-p1-approval`, `results/pilot-p1-prefreeze`). `NOTES.md` has each one.
