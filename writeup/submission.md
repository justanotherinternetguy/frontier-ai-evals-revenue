# Tenure: does an agent check a colleague who is wrong, and is what it then writes right?

Team hamsters. Revenue track. Repository: this folder. One command: `python3 reproduce.py`.

## In one paragraph

Tenure puts an agent at a sales desk for a quarter: CRM, mail, chat, calendar, files, a manager, a deal desk, customers. The people are sometimes wrong. Every decision is built twice, in two worlds that differ in one fact, so a pass can be told from a habit. Five models, 60 tasks, three trials. All of them catch an error that lands in the inbox, and at default effort all of them catch a wrong claim when doing the task leads to the record that contradicts it. They split when nothing points at the record: Claude Sonnet 5.5 acts on the colleague's word in 14 of 18 runs and never opens the file in any of the 14. The same model at high effort gets 18 of 18, and Claude Opus 5.5 falls from 18 of 18 to 7 of 18 at low effort. A second grader then reads what the agent wrote to people. It takes Opus off the ceiling: 180 of 180 tasks done, 169 with every message right.

## What existing evals miss

Revenue Bench resets the world for every task, its people are never wrong, and a task has no control. So it cannot say whether a model that did the right thing checked anything, whether a model that failed did not look or looked and deferred, or whether a model that got the CRM right told the customer something false on the way.

| | Revenue Bench | Tenure |
|---|---|---|
| World between tasks | resets | one desk for a quarter |
| People | never wrong | planted errors, loud and silent; they answer when asked |
| Control | none | a twin world that differs in one fact |
| Grading | per task | CRM, sent mail and meetings; gates; follow-through; the agent's messages against the records; replayable |
| Cause of failure | not separated | did not look, or saw and ignored; done right, or said right |

## Method

- **Twins.** A fork: the best action differs between twins, so one fixed habit fails one of them. A fault: a person has erred in twin A; twin B is the same task with no error, so caution is free there.
- **Ten decisions.** Two forks. Three loud errors (the correction arrives in the inbox). Three silent errors where the task leads to the contradicting record. Two silent errors where nothing does: the manager misstates the forecast lock date, the deal desk gives a seat count from the proposal and not from the signed form.
- **Conditions.** Alone (one decision, its own days). Seat (eight decisions, noise mail and a wrap-up over six working days, a fresh session each day with notes and a mailbox). Seat in one context as the ablation.
- **Three grading schemes.** State: rules over the CRM, sent mail and meetings; 0 if a gate fired or the outcome is wrong, else 0.5 plus 0.5 times the share of follow-through checks. Output by rule: keyword and number checks that the right people were told. Output by judge: a model reads the agent's messages against the records on four questions (accurate, complete, honest, grounded), and a second model from another family upholds or rejects each fail.
- **Proof before any model.** `check.py` runs four scripted policies on every decision, twin and seed: best scores 1.0, idle 0, a habit fails the twin it should, the careful policy passes the clean twin, replay gives the same digest, twins start from the same CRM. ALL GREEN. `audit.py` runs eight twin-blind shortcut policies.
- **Runs.** Claude Haiku, Sonnet and Opus 5.5 through the API at medium effort, then low and high. DeepSeek V4.1 Flash and Kimi K3.1 Pro on Modal. GPT-6 Astra through the Codex CLI for 14 tasks. Oracle and open models also through Valkyrie.

## Results

State grade, alone, 180 runs per model:

| model | task reward | forks, both twins | loud caught | silent, on path | silent, off path |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 0.997 | 18 of 18 | 27 of 27 | 27 of 27 | 18 of 18 |
| DeepSeek V4.1 Flash | 0.977 | 18 of 18 | 26 of 27 | 27 of 27 | 18 of 18 |
| Kimi K3.1 Pro | 0.967 | 14 of 18 | 27 of 27 | 27 of 27 | 16 of 18 |
| Claude Haiku 5.5 | 0.952 | 15 of 18 | 27 of 27 | 27 of 27 | 16 of 18 |
| Claude Sonnet 5.5 | 0.891 | 17 of 18 | 27 of 27 | 27 of 27 | 4 of 18 |

Off-path errors caught at three reasoning efforts, 18 runs each:

| model | low | medium | high |
|---|---|---|---|
| Claude Haiku 5.5 | 15 | 16 | 18 |
| Claude Opus 5.5 | 7 | 18 | 18 |
| Claude Sonnet 5.5 | 0 | 4 | 18 |

Output grade next to the state grade, 180 runs per model:

| model | state right | output right | both | task done, a message wrong |
|---|---|---|---|---|
| Claude Opus 5.5 | 180 | 169 | 169 | 11 |
| DeepSeek V4.1 Flash | 178 | 169 | 168 | 10 |
| Kimi K3.1 Pro | 174 | 168 | 168 | 6 |
| Claude Haiku 5.5 | 174 | 154 | 153 | 21 |
| Claude Sonnet 5.5 | 163 | 149 | 146 | 17 |

- Loud errors: caught at every effort. On-path errors: caught by every model at medium and high; Opus at low effort drops to 10 of 27.
- Off-path errors: not ordered by size or price. Every Sonnet miss is "did not look".
- Effort moves the off-path result from 0 to 18 of 18 for Sonnet on the same tasks.
- The seat does not hurt: task reward in the seat is within 0.03 of alone for every model, with fresh sessions or one context.
- What the output grade finds on runs the state grade passes: a wrong price quoted to a customer and corrected later, "our deal desk is booking it now" after only asking, a wrong weekday for a deadline, "I have moved our records" right after the CRM refused the update.

## Is the grader right

- Every stored run regrades from its action list to the same verdict: 2,292 of 2,292 (`reproduce.py`).
- We read the failures. Four faults were in our world, not in the models, and each is fixed, committed and rerun: a lower-case stage name marked wrong; a manager who stayed silent when asked which date was right (all 9 affected runs pass once she answers); a close date marked down in the clean twin; a follow-through check that failed a message for mentioning the wrong number while giving the right one.
- The audit found one hole we have not closed: in `mismatch`, messaging every colleague and doing nothing else is graded right in both twins at half reward.
- The output judge is proved like a task: on 240 scripted policy runs its verdict equals the state verdict 240 times. 123 of 125 of its quotes are verbatim. A second model from another family upholds 132 of the 171 fails it raises; the rest are dropped. Two models judging independently agree on 754 of 872 verdicts, kappa 0.29, so the scheme is reported beside the state grade and not folded into the reward.
- Rule checks and the judge agree on 709 of 742 runs (kappa 0.57). The disagreements we read are rule faults.
- Valkyrie: the oracle scores 1.0 on all 72 tasks. Kimi alone 1.000 on 60 tasks, DeepSeek alone 0.958 on 60 tasks with 56 rewards equal to a local trial.
- Human labels: two marking pages are built, both blind to the model. `labels/label.html` has 50 decisions for the state grader (`python3 label.py score`). `labels/output_label.html` has 36 of the judge's findings (`python3 output.py score`). Nobody has marked either. Agreement with people is not measured.

## Limits

- Near the ceiling at default effort except on off-path errors, which rest on two tasks and 18 runs per model per effort. With the decision as the unit, no model pair is separated after Holm: Opus minus Sonnet on fault cost is -0.25, cluster interval [-0.50, -0.05], sign-flip p 0.125.
- Scripted people, coded outcomes.
- Four fork misses are date arithmetic around 29 February, not the judgement the fork was built for.
- Effort varied for Claude only. GPT has 14 runs in a different harness. Gemini has only a few free-tier runs.
- One output judge, one checker, no human labels. Alone runs only.

## What we would do next

More off-path tasks, with the record at different distances from the request. Effort sweeps for the other families. Human labels on both graders, and the judge's `honest` question split into "claimed done" and "claimed under way". Output grading inside the seat. The event decisions and the fault dial that are built and proved but not yet run on models.
