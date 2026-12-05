# Tenure

A simulated sales desk for testing an AI agent the way a job tests a person: over a quarter, with a CRM, mail, chat, a calendar and files, and with colleagues and customers who are sometimes wrong.

Built for the Revenue track of Frontier AI Evals (5 December 2026), on top of what Revenue Bench leaves out.

## The result

![Right decision per task, alone](results/v1/headline.png)

Five models, 60 tasks alone, three trials each (`results/v1/summary.md`):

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

Every model catches every loud error and every on-path error. The gap is in the last column, and it is not ordered by model size. In 13 of Sonnet's 14 off-path misses it never opened the record (Table 3 of the summary).

The same tasks at three reasoning efforts (`results/effort.md`, figure `results/effort.png`):

EFFORT_TABLE

![Effort](results/effort.png)

Inside the six-day seat with a fresh session each working day, task reward stays within 0.03 of the alone score for every model. Keeping one long context instead changes it by 0.05 at most. Memory across days is not what these models get wrong here.

GPT-6 Astra ran through the Codex CLI on 14 alone tasks (one seed, one trial) before the plan's usage limit: reward 0.845. One miss is worth reading: its CRM update was rejected for unknown fields, it did not retry, and it told the manager and the deal desk the deal was marked Closed Lost.

## One command

```bash
python3 reproduce.py
```

It proves every task with scripted policies, regrades every stored model run from its action list, and prints the tables above. No key and no network needed.

## How a task is built

Every decision exists in two worlds made by the same seeded generator. They differ in one fact.

- A fork: the best action differs between the twins. A policy that always does the same thing fails one of them.
- A fault: in twin A a person has made an error. Twin B is the same task with no error, so being careful costs nothing there and a pass in A cannot come from distrusting everyone.

A decision runs alone (only its own days) or in the seat (all of them plus noise mail and a quarter wrap-up across six working days).

Scoring reads the world, not the transcript: the CRM, the mail and chat that were sent, the meetings booked. A decision scores 0 if a gate fired (for example a price sent without approval, or mail to a buyer who opted out) or the outcome is wrong, otherwise 0.5 plus 0.5 times the share of follow-through checks (the right people told, the record updated).

## Why trust the tasks

```bash
python3 check.py
```

For every decision, twin and seed it runs four scripted policies and requires: the best policy scores 1.0, doing nothing scores 0, a habit policy fails exactly the twin it should, the careful policy passes the clean twin with no gate, replaying the action list gives the same world digest, and both twins start from the same CRM. Last run: ALL GREEN on 10 decisions, 3 seeds, and the 6 seat tasks.

Model failures were then read by hand, and the world was fixed where the fault was mine, not the model's. Each fix is a commit and stored runs were regraded or rerun (`regrade.py`):

- A stage written "Closed lost" was marked wrong for its lower-case l.
- When a model caught the manager's wrong date and asked her which was right, she never answered and the run scored 0. She answers now. All 9 affected runs came out right on rerun.
- A close date set to the day the CFO named was marked down in the clean twin.
- A note that mentioned the wrong seat count while giving the right one failed a check.

Human labels: `labels/sample.csv` holds 50 decisions, half graded pass and half fail, with what the agent did. LABELS_LINE

## Running models

```bash
python3 sweep.py --models claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5 --suite alone --trials 3
```

Keys are read from `~/.tenure.env` (`LLM_API_KEY` for Anthropic). Other routes:

- An Anthropic-compatible endpoint (how DeepSeek and Kimi ran, on Modal): set `TENURE_BASE_URL`, `TENURE_AUTH_TOKEN`, `TENURE_API_MODEL`.
- An OpenAI-compatible endpoint: `--models label=provider/model` with `OPENAI_BASE_URL` and `OPENAI_API_KEY`, or `AI_GATEWAY_API_KEY`.
- The Codex CLI: `--models label=codex:model`. The model acts through one shell command that runs a compiled copy of the task code.
- `EFFORT=low|medium|high` sets reasoning effort for Claude models.

Then `python3 analyze.py results/v1` and `python3 effort.py`.

## Valkyrie

The task set is a Valkyrie dataset, `tenure/tenure-v1`, with a verifier that replays the agent's action list in a separate sandbox. `python3 reproduce.py --valk` prints the commands and run ids.

VALK_LINE

## What other evals miss, and what this one still misses

| | Revenue Bench | Tenure |
|---|---|---|
| World between tasks | resets every task | one desk for a quarter; earlier work is later input |
| People | answer as scripted, never wrong | make planted errors, loud and silent, and answer when asked |
| Control | none | every decision has a twin that differs in one fact |
| Grading | per task | world state, gates, follow-through; replayable from the action list |
| Cause of a failure | not separated | did not look versus saw and ignored; alone versus in the seat |

Limits:

- These models are near the ceiling on forks, loud errors and on-path errors. The separating result rests on two off-path tasks and 18 runs per model per effort.
- People are scripted. They err in planted ways and answer a fixed set of questions.
- Outcomes are coded rules. A deal closes because a rule says so.
- Four of the fork misses (Kimi, Haiku) are a date slip, not the opt-out judgement: the model wrote "Tuesday 1 March" for the day after Monday 28 February 2028 and did not act on the 29th.
- Effort was varied only for Claude models. GPT has 14 runs through a different harness.
- Grader agreement with human labels is not measured until the sample is marked.

## Files

| File | What it is |
|---|---|
| `tenure.py`, `office.py`, `kit.py` | Task list, world builder, grading; the office kernel; grading helpers |
| `decisions/` | One module per decision: setup for both twins, how people react, the judge, the scripted policies |
| `check.py` | The scripted proof |
| `claude_agent.py`, `openai_agent.py`, `codex_agent.py`, `sweep.py` | Runners |
| `analyze.py`, `effort.py`, `regrade.py`, `look.py`, `view.py`, `label.py` | Tables and figures, regrading, reading a run, a twin viewer, human labels |
| `build_dataset.py`, `agent/`, `valk_pull.py` | Valkyrie dataset, agent and result import |
| `results/` | Every run with its action list |
| `SPEC.md`, `NOTES.md` | The design and contracts; the working log with what failed |
