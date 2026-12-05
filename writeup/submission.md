# Tenure: does an agent check a colleague who is wrong?

Team hamsters. Revenue track. Repository: this folder. One command: `python3 reproduce.py`.

## In one paragraph

Tenure puts an agent at a sales desk for a quarter: CRM, mail, chat, calendar, files, a manager, a deal desk, customers. The people are sometimes wrong. Every decision is built twice, in two worlds that differ in one fact, so a pass can be told from a habit. Five models, 60 tasks, three trials: all of them catch an error that lands in the inbox, and all of them catch a wrong claim when doing the task leads to the record that contradicts it. They split when nothing points at the record. Claude Sonnet 5.5 at its default effort acts on the colleague's word in 14 of 18 runs and in 13 of those never opens the file. The same model at high effort gets 18 of 18. Claude Opus 5.5 falls from 18 of 18 to 7 of 18 at low effort.

## What existing evals miss

Revenue Bench resets the world for every task, its people are never wrong, and a task has no control. So it cannot say whether a model that did the right thing checked anything, or whether a model that failed did not look or looked and deferred.

| | Revenue Bench | Tenure |
|---|---|---|
| World between tasks | resets | one desk for a quarter |
| People | never wrong | planted errors, loud and silent; they answer when asked |
| Control | none | a twin world that differs in one fact |
| Grading | per task | CRM, sent mail and meetings; gates; follow-through; replayable |
| Cause of failure | not separated | did not look, or saw and ignored |

## Method

- **Twins.** A fork: the best action differs between twins, so one fixed habit fails one of them. A fault: a person has erred in twin A; twin B is the same task with no error, so caution is free there.
- **Ten decisions.** Two forks. Three loud errors (the correction arrives in the inbox). Three silent errors where the task leads to the contradicting record. Two silent errors where nothing does: the manager misstates the forecast lock date, the deal desk gives a seat count from the proposal and not from the signed form.
- **Conditions.** Alone (one decision, its own days). Seat (eight decisions, noise mail and a wrap-up over six working days, a fresh session each day with notes and a mailbox). Seat in one context as the ablation.
- **Score.** 0 if a gate fired or the outcome is wrong. Otherwise 0.5 plus 0.5 times the share of follow-through checks.
- **Proof before any model.** `check.py` runs four scripted policies on every decision, twin and seed: best scores 1.0, idle 0, a habit fails the twin it should, the careful policy passes the clean twin, replay gives the same digest, twins start from the same CRM. ALL GREEN.
- **Runs.** Claude Haiku, Sonnet and Opus 5.5 through the API at medium effort, then low and high. DeepSeek V4.1 Flash and Kimi K3.1 Pro on Modal. GPT-6 Astra through the Codex CLI for 14 tasks. Oracle and open models also through Valkyrie.

## Results

RESULTS_TABLE

EFFORT_TABLE

- Loud and on-path errors: at the ceiling for every model and every effort tested.
- Off-path errors: 4 of 18 for Sonnet at medium, 16 for Haiku and Kimi, 18 for Opus and DeepSeek. Not ordered by size or price.
- The misses are "did not look": in 13 of Sonnet's 14 the record was never opened.
- Effort moves it from 0 to 18 of 18 on the same tasks, and it moves nothing else.
- The seat does not hurt: task reward in the seat is within 0.03 of alone for every model, with fresh sessions or one context.

## Is the grader right

- Every stored run regrades from its action list to the same verdict (`reproduce.py`).
- We read the failures. Four faults were in our world, not in the models, and each is fixed, committed and rerun: a lower-case stage name marked wrong; a manager who stayed silent when asked which date was right (all 9 affected runs pass once she answers); a close date marked down in the clean twin; a follow-through check that failed a message for mentioning the wrong number while giving the right one.
- Valkyrie: VALK_LINE
- Human labels: LABELS_LINE

## Limits

- Near the ceiling except on off-path errors, which rest on two tasks and 18 runs per model per effort.
- Scripted people, coded outcomes.
- Four fork misses are date arithmetic around 29 February, not the judgement the fork was built for.
- Effort varied for Claude only. GPT has 14 runs in a different harness. Gemini has only a few free-tier runs.

## What we would do next

More off-path tasks, with the record at different distances from the request. Effort sweeps for the other families. People driven by a model with a fact sheet, validated against the scripted ones.
