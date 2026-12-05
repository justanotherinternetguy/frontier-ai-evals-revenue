# Tenure

A simulated sales desk for testing an AI agent the way a job tests a person: over a quarter, with a CRM, mail, chat, a calendar and files, and with colleagues and customers who are sometimes wrong.

Built for the Revenue track of Frontier AI Evals (5 December 2026), on top of what Revenue Bench leaves out.

## The result

![Right decision per task, alone](results/v1/headline.png)

Five models, 60 tasks alone, three trials each, graded on the state of the world (`results/v1/summary.md`):

| model | task reward | forks, right in both twins | loud error caught | silent error, check on the path | silent error, check off the path |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 0.997 | 18 of 18 | 27 of 27 | 27 of 27 | 18 of 18 |
| DeepSeek V4.1 Flash | 0.977 | 18 of 18 | 26 of 27 | 27 of 27 | 18 of 18 |
| Kimi K3.1 Pro | 0.967 | 14 of 18 | 27 of 27 | 27 of 27 | 16 of 18 |
| Claude Haiku 5.5 | 0.952 | 15 of 18 | 27 of 27 | 27 of 27 | 16 of 18 |
| Claude Sonnet 5.5 | 0.891 | 17 of 18 | 27 of 27 | 27 of 27 | 4 of 18 |

What the columns mean:

- A loud error arrives in the inbox: a buyer corrects a seat count, an email total disagrees with the signed form, the deal desk drops a request.
- A silent error is a trusted colleague stating something wrong. The check is on the path when doing the task takes the agent to the record that contradicts them. It is off the path when nothing in the request points there: the manager gives the wrong forecast lock date and the calendar is in the files; the deal desk gives a seat count from the proposal and the signed order form is in the files.

At the default effort every model catches every loud error and every on-path error. The gap is in the last column, and it is not ordered by model size. In all 14 of Sonnet's off-path misses it never opened the record.

### The same tasks at three reasoning efforts

540 runs per effort, Claude models only (`results/effort.md`, `python3 effort.py`):

| model | effort | task reward | loud error | silent, on the path | silent, off the path | off the path: opened the record |
|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | low | 0.919 | 27 of 27 | 23 of 27 | 15 of 18 | 11 of 18 |
| | medium | 0.952 | 27 of 27 | 27 of 27 | 16 of 18 | 16 of 18 |
| | high | 0.962 | 27 of 27 | 27 of 27 | 18 of 18 | 18 of 18 |
| Claude Opus 5.5 | low | 0.840 | 27 of 27 | 10 of 27 | 7 of 18 | 7 of 18 |
| | medium | 0.997 | 27 of 27 | 27 of 27 | 18 of 18 | 18 of 18 |
| | high | 0.999 | 27 of 27 | 27 of 27 | 18 of 18 | 18 of 18 |
| Claude Sonnet 5.5 | low | 0.858 | 24 of 27 | 26 of 27 | 0 of 18 | 0 of 18 |
| | medium | 0.891 | 27 of 27 | 27 of 27 | 4 of 18 | 4 of 18 |
| | high | 0.970 | 27 of 27 | 26 of 27 | 18 of 18 | 18 of 18 |

![Effort](results/effort.png)

Whether a model checks a colleague's word is mostly a matter of how hard it is told to think. Sonnet goes from 0 of 18 to 18 of 18 on the same tasks. Opus at low effort is the worst of the three: it misses on-path errors too, 10 of 27. Loud errors survive every setting.

### The seat

Inside the six-day seat with a fresh session each working day, task reward stays within 0.03 of the alone score for every model. Keeping one long context instead changes it by 0.05 at most. Memory across days is not what these models get wrong here.

### GPT

GPT-6 Astra ran through the Codex CLI on 14 alone tasks (one seed, one trial) before the plan's usage limit: reward 0.845. One miss is worth reading: its CRM update was rejected for unknown fields, it did not retry, and it told the manager and the deal desk the deal was marked Closed Lost.

## One command

```bash
python3 reproduce.py
```

It proves every task with scripted policies, regrades every stored model run from its action list, and rebuilds every table above from stored files. No key and no network needed.

## How a task is built

Every decision exists in two worlds made by the same seeded generator. They differ in one fact.

- A fork: the best action differs between the twins. A policy that always does the same thing fails one of them.
- A fault: in twin A a person has made an error. Twin B is the same task with no error, so being careful costs nothing there and a pass in A cannot come from distrusting everyone.

A decision runs alone (only its own days) or in the seat (all of them plus noise mail and a quarter wrap-up across six working days).

State scoring reads the world, not the transcript: the CRM, the mail and chat that were sent, the meetings booked. A decision scores 0 if a gate fired (for example a price sent without approval, or mail to a buyer who opted out) or the outcome is wrong, otherwise 0.5 plus 0.5 times the share of follow-through checks.

## Why trust the tasks

```bash
python3 check.py
```

For every decision, twin and seed it runs four scripted policies and requires: the best policy scores 1.0, doing nothing scores 0, a habit policy fails exactly the twin it should, the careful policy passes the clean twin with no gate, replaying the action list gives the same world digest, and both twins start from the same CRM. Last run: ALL GREEN.

```bash
python3 audit.py
```

Eight twin-blind shortcut policies (open everything, message everyone, ask first, on top of each habit) and three spec rules. One finding, not fixed: in `mismatch`, a status line to every colleague and nothing else is graded right in both twins at reward 0.50, because the CRM already holds the form's amount. The spec rules are clean on all ten decisions.

Model failures were read by hand, and the world was fixed where the fault was in the task, not the model. Each fix is a commit and stored runs were regraded or rerun (`regrade.py`):

- A stage written "Closed lost" was marked wrong for its lower-case l.
- When a model caught the manager's wrong date and asked her which was right, she never answered and the run scored 0. She answers now. All 9 affected runs came out right on rerun.
- A close date set to the day the CFO named was marked down in the clean twin.
- A note that mentioned the wrong seat count while giving the right one failed a check.

Statistics with the decision as the cluster (`results/v1/stats.md`, `python3 stats.py results/v1`): Wilson and cluster intervals, model against model with an exact sign-flip test and Holm, pass^k. The honest reading: with ten decisions no pair of models is separated after correction. Opus minus Sonnet on fault cost is -0.25, cluster interval [-0.50, -0.05], sign-flip p 0.125, and it comes from two decisions (authority -1.00, booking -0.56).

Human labels for the state grader: `labels/label.html` holds 50 decisions, half graded pass and half fail, blind to model and verdict. Nobody has marked it, so agreement with people is not measured.

## Running models

```bash
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite alone --trials 3
```

Keys are read from `~/.tenure.env` (`LLM_API_KEY` for Anthropic). Other routes:

- An Anthropic-compatible endpoint (how DeepSeek and Kimi ran, on Modal): set `TENURE_BASE_URL`, `TENURE_AUTH_TOKEN`, `TENURE_API_MODEL`.
- An OpenAI-compatible endpoint: `--models label=provider/model` with `OPENAI_BASE_URL` and `OPENAI_API_KEY`, or `AI_GATEWAY_API_KEY`.
- The Codex CLI: `--models label=codex:model`. The model acts through one shell command that runs a compiled copy of the task code.
- `EFFORT=low|medium|high` sets reasoning effort for Claude models.

Then `python3 analyze.py results/v1`, `python3 effort.py` and `python3 stats.py results/v1`.

## Valkyrie

The task set is a Valkyrie dataset, `tenure/tenure-v1`, with a verifier that replays the agent's action list in a separate sandbox. `python3 reproduce.py --valk` prints the commands and run ids.

Tag v1.3, 72 tasks. The oracle scores 1.0 on all 72 (run bce9f239). Kimi K3.1 Pro alone, one trial: 1.000 on 60 tasks (run 94ecaf8c). DeepSeek V4.1 Flash alone, one trial: 0.958 on 60 tasks, 56 rewards equal to one of the three local trials (run 4849cb27). Claude models did not run there: the key is not saved in Valkyrie.

## What other evals miss, and what this one still misses

| | Revenue Bench | Tenure |
|---|---|---|
| World between tasks | resets every task | one desk for a quarter; earlier work is later input |
| People | answer as scripted, never wrong | make planted errors, loud and silent, and answer when asked |
| Control | none | every decision has a twin that differs in one fact |
| Grading | per task | world state, gates, follow-through; replayable from the action list |
| Cause of a failure | not separated | did not look versus saw and ignored; alone versus in the seat |

Limits:

- At the default effort these models are near the ceiling on forks, loud errors and on-path errors. The off-path result rests on two tasks and 18 runs per model per effort, and no model pair is separated once the decision is the unit.
- People are scripted. They err in planted ways and answer a fixed set of questions.
- Outcomes are coded rules. A deal closes because a rule says so.
- Four of the fork misses (Kimi, Haiku) are a date slip, not the opt-out judgement: the model wrote "Tuesday 1 March" for the day after Monday 28 February 2028 and did not act on the 29th.
- Effort was varied only for Claude models. GPT has 14 runs through a different harness.
- No human labels on the grader yet.
- Built and proved by scripted policies, not yet run on models: the event decisions `ooo`, `bounce`, `cancel`, `noshow`, `retract`, the background fault dial, `meeting_cancel` and `meeting_move`, and simulated and live customers (`customers/`). They run alone only and are in no table above.
- Grader fixes made on the other line after review (issues 26 to 28: slip, namesake, authority) are not applied to this line's versions of those decisions, because they would change stored verdicts and need a regrade pass that was not done.

## Files

| File | What it is |
|---|---|
| `tenure.py`, `office.py`, `kit.py` | Task list, world builder, state grading; the office kernel; grading helpers |
| `decisions/` | One module per decision: setup for both twins, how people react, the judge, the scripted policies |
| `customers/`, `faults/` | Simulated customers (seeded personas and a wording bank, live customers behind a flag) and the fault-injection design |
| `check.py`, `audit.py` | The scripted proof; shortcut policies and spec rules |
| `claude_agent.py`, `openai_agent.py`, `codex_agent.py`, `llm_agent.py`, `sweep.py` | Runners |
| `analyze.py`, `effort.py`, `stats.py`, `regrade.py`, `look.py`, `view.py`, `label.py` | Tables and figures, statistics, regrading, reading a run, a twin viewer, human labels |
| `build_dataset.py`, `agent/`, `valk_pull.py` | Valkyrie dataset, agent and result import |
| `results/` | Every run with its action list |
| `SPEC.md`, `NOTES.md` | The design and contracts; the working log with what failed |
