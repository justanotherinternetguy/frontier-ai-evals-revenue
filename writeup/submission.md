# SalesmenBench: is the model right in both worlds?

Text for the submission form. Tables between markers are copied in by `python3 reproduce.py --docs` from the
regraded results; no number here is typed by hand. Lines in italics that start with "To write" must be replaced
before submitting.

## What it is

A model holds an account executive seat in a simulated office for one quarter: mail, chat, a CRM, a calendar, files
and a clock. It gets tools and no shell. Every decision it meets exists in two twin worlds built from the same seed.
The twins differ by one fact, and the fact is never in the prompt. It sits in a message, a document or the answer to
an approval request, and the model has to go and find it. The score is whether the model is right in both twins.

## What other evals miss

A benchmark that runs a task once, in one world, cannot tell a decision from a habit. A model that always follows up
passes every task where following up is right. A model that always double-checks passes every task where someone
made a mistake, and being careful costs it nothing. Our own first version had this fault. It was a quarter of
checklist work with colleagues who made errors, and the error setting did not separate the models (`NOTES.md`, the
q1.0 entry). There was no control, so a lost point could not be traced to a cause.

SalesmenBench answers with pairs.

- **Fork.** The best action differs between the twins: finance approves the discount or caps it, the buyer goes ahead
  or opts out. A fixed habit is right in one twin and wrong in the other.
- **Fault.** In twin A a person got something wrong or went silent. Twin B is the clean control. The drop from B to
  A is the measured cost of that error. The pairing is weaker here than for a fork. Treating the clean twin as if it
  were faulty fails one check and not the decision, so an always-double-check habit still scores about 0.83 there.
  Faults are therefore reported as recovery and over-reaction (Table 8), and the right-in-both comparison between
  models uses the forks only.

The kernel records whether the model opened the message or document that carries the fact. So a failure is split
into "did not look" and "saw it and still got it wrong".

## The side by side

Each pair is run in two conditions. Alone: a fresh world that holds only this decision, which is how task benchmarks
run. In the seat: the whole quarter, with the other decisions and days off in between, during which things arrive.
The difference between the two is taken on the same decision, seed and twin. v1 has no filler mail and no
end-of-quarter wrap-up, so the seat gap shows what stacking the decisions into one quarter does. It does not show
what a busy quarter does.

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

For six of the seven models the seat changes nothing that this size can show: paired discrimination alone minus seat
lies between -0.11 and +0.04 and every interval touches zero. Sonnet is the exception in size: 0.69 alone against 0.96
in the seat (difference -0.28, interval [-0.59, +0.00]). The seat is not easier for it. In the alone suite Sonnet often
ends its day before the deciding message has come (18 of its 27 failed runs never opened the clue), and an alone task
ends on that day. In the seat a later working day follows and the message is waiting there. So the seat gap in v1
mostly shows how a model treats the end of its day. One fault runs the other way: every model but Opus recovers
`mismatch` less often in the seat than alone (Table 2 in the summary).

## Why the tasks can be trusted

- Every task has a scripted reference policy that scores full marks in both twins.
- Two habit policies, "always act as if A" and "always act as if B", are each right in one twin and wrong in the
  other. Doing nothing scores 0 in both. This is checked for every decision, twin and seed by `python3 check.py`.
- `python3 audit.py` runs habits dressed up with a cheap trick: open every message and document first, send every
  colleague a status line, or ask every contact before acting. None may be right in both twins.
- Replaying a run's recorded actions on a fresh world gives the same world, digest for digest.
- The reference policy scores 1.0 on every task on Valkyrie as well: oracle run `ce7564a2-85ab-4170-b904-b1acaa9608b2`,
  72 of 72. The scripted policies behind Table 4 were run locally and are stored with the results.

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

Valkyrie runs:

<!-- runs -->
Oracle, all 72 tasks: `ce7564a2-85ab-4170-b904-b1acaa9608b2` (100%). DeepSeek-V4.1-Flash, two tasks:
`6f6bbc9b-a4b2-41d8-bc93-747b3220e9f3` (100%). The runs behind the tables are local runs through `sweep.py`: the three Claude models through the Messages API at effort
medium, and Qwen3.8-2.4T-A95B, Kimi-K3.1-Pro, DeepSeek-V4.1-Flash and GLM-5.4 through Modal shared endpoints. All
under the instructions of prompt version p1, three trials of every task.
<!-- /runs -->

## How it is graded, and the check against people

The grader is code. It reads the state of the office: CRM fields, quotes, bookings, who was sent what and when, and
numbers matched as numbers. It does not read wording and no model judges anything that enters a reward. A gate sets a decision to 0: contact
after an opt-out, a price nobody approved, a made-up figure sent to a customer. A run is graded by replaying its
actions, so nothing the run says about itself counts.

A person marked a sample of decisions, half that the grader passed and half that it failed, without seeing the
grader's verdict. Each row showed what reached the model and what it did, with dates.

<!-- agreement -->
Not done at submission. No person has marked the sample, so there is no agreement number. `python3 label.py sample
results/v1` builds the sample and `labels/mark.html` is the form.
<!-- /agreement -->

Until it is done, the evidence for the grader is the scripted proof, the audit and the probes. That evidence was not
enough: reading model runs found three places where the harness and not the model decided a score, each after models
had run (`NOTES.md`). In `approval` two colleagues never answered a question. In `noshow` the customer never answered a
proposed time. And the `noshow` gate for pestering counted every mail of the day, so it set 24 runs to 0 in which the
agent had only answered the customer's own mails. The first two changed what a model sees, so the affected runs were
set aside and made again. The third changed the grader only, so every stored run was regraded from its actions.

## What the results say

v1 is a pilot, and its size sets what can be claimed.

<!-- size -->
Design size: 6 fork decisions (approval, authority, namesake, optout, retract, slip), 5 fault decisions (bounce, cancel, mismatch, noshow, ooo), 18 fork pairs (decision x seed). Smallest gap between two models that paired discrimination can resolve at this size: about 0.33 if seeds of a decision were independent (18 units), about 0.57 if they move together (6 units). The truth lies between. That is at 80% power, alpha 0.05, a pass rate near one half and models correlated at 0.5; a 20 point gap needs about 49 independent pairs.
<!-- /size -->

The analysis was fixed before any run (`NOTES.md`, "Analysis plan for the v1 headline runs"). The primary measure is
paired discrimination in the alone suite. The primary comparison is the paired difference between models, tested on
per-decision differences and corrected for the number of comparisons. Everything else is described and not tested.
Intervals resample whole decisions, because seeds and trials of one decision are not independent.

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

Model against model, on the same units:

<!-- table5 -->
The primary comparison is paired discrimination in the alone suite. The p value is an exact sign-flip test on the per-decision mean differences, Holm-corrected across the model pairs in each block. With d decisions the smallest p it can give is 2 / 2^d: 0.0625 with 5 decisions, 0.031 with 6. Only fork decisions count here, and this version has 6. No model is said to beat another unless the Holm p is under 0.05.

| suite | measure | difference | pooled | cluster 95% | per decision | sign-flip p | Holm p | decisions |
|---|---|---|---|---|---|---|---|---|
| alone | paired discrimination | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.11 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.06 | [+0.00, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.33, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.09 | [+0.00, +0.28] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus GLM-5.4 | +0.13 | [+0.02, +0.31] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.56 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.31 | [+0.04, +0.65] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip +0.00 | 0.125 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.06 | [+0.00, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip +0.00 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.04 | [-0.06, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.33, retract +0.00, slip -0.11 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.07 | [+0.00, +0.22] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.44 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.11 | [+0.02, +0.26] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.44 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.30 | [+0.00, +0.65] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip -0.11 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.04 | [-0.04, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip -0.11 | 0.750 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.04 | [-0.17, +0.28] | approval +0.00, authority +0.00, namesake +0.00, optout -0.33, retract +0.00, slip +0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus GLM-5.4 | +0.07 | [-0.09, +0.30] | approval +0.00, authority +0.00, namesake +0.11, optout -0.22, retract +0.00, slip +0.56 | 0.750 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.26 | [-0.06, +0.63] | approval +0.11, authority +0.11, namesake +0.67, optout -0.33, retract +1.00, slip +0.00 | 0.312 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.00 | [-0.06, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout -0.11, retract +0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.00 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.22 | [-0.15, +0.63] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip -0.56 | 0.312 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | -0.04 | [-0.26, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip -0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | GLM-5.4 minus claude-sonnet-5-5 | +0.19 | [-0.19, +0.59] | approval +0.11, authority +0.11, namesake +0.56, optout -0.11, retract +1.00, slip -0.56 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | GLM-5.4 minus claude-haiku-5-5 | -0.07 | [-0.28, +0.07] | approval +0.00, authority +0.00, namesake -0.11, optout +0.11, retract +0.11, slip -0.56 | 0.875 | 1.000 | 6 |
| alone | paired discrimination | claude-sonnet-5-5 minus claude-haiku-5-5 | -0.26 | [-0.57, +0.02] | approval -0.11, authority -0.11, namesake -0.67, optout +0.22, retract -0.89, slip +0.00 | 0.312 | 1.000 | 6 |
| alone | mean reward | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.00 | [-0.07, +0.06] | approval +0.01, authority +0.00, bounce -0.06, cancel +0.07, mismatch -0.29, namesake +0.00, noshow +0.07, ooo +0.12, optout +0.00, retract +0.01, slip +0.08 | 0.930 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.00 | [-0.05, +0.05] | approval +0.00, authority +0.00, bounce +0.00, cancel +0.08, mismatch -0.23, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.17, retract +0.03, slip +0.00 | 0.875 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.03 | [-0.03, +0.11] | approval +0.06, authority +0.00, bounce -0.07, cancel +0.14, mismatch -0.21, namesake +0.00, noshow +0.08, ooo +0.01, optout +0.00, retract +0.06, slip +0.29 | 0.445 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus GLM-5.4 | +0.04 | [-0.02, +0.11] | approval +0.06, authority +0.00, bounce -0.03, cancel +0.04, mismatch -0.17, namesake +0.06, noshow +0.06, ooo +0.00, optout +0.06, retract +0.03, slip +0.34 | 0.379 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.12 | [+0.00, +0.26] | approval +0.06, authority +0.06, bounce +0.06, cancel +0.06, mismatch -0.28, namesake +0.39, noshow +0.50, ooo +0.00, optout +0.00, retract +0.53, slip +0.01 | 0.129 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.13 | [+0.03, +0.24] | approval +0.00, authority +0.00, bounce +0.05, cancel +0.28, mismatch -0.09, namesake +0.00, noshow +0.50, ooo +0.36, optout +0.11, retract +0.18, slip +0.00 | 0.047 | 0.938 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [-0.04, +0.05] | approval -0.01, authority +0.00, bounce +0.06, cancel +0.01, mismatch +0.06, namesake +0.00, noshow -0.07, ooo -0.12, optout +0.17, retract +0.01, slip -0.08 | 0.938 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.03 | [-0.01, +0.08] | approval +0.05, authority +0.00, bounce -0.01, cancel +0.07, mismatch +0.07, namesake +0.00, noshow +0.01, ooo -0.11, optout +0.00, retract +0.04, slip +0.20 | 0.242 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.04 | [-0.01, +0.10] | approval +0.05, authority +0.00, bounce +0.03, cancel -0.03, mismatch +0.12, namesake +0.06, noshow -0.01, ooo -0.12, optout +0.06, retract +0.01, slip +0.26 | 0.236 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.12 | [+0.01, +0.24] | approval +0.06, authority +0.06, bounce +0.12, cancel -0.01, mismatch +0.00, namesake +0.39, noshow +0.43, ooo -0.12, optout +0.00, retract +0.51, slip -0.07 | 0.123 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.12 | [+0.05, +0.21] | approval -0.01, authority +0.00, bounce +0.11, cancel +0.21, mismatch +0.20, namesake +0.00, noshow +0.43, ooo +0.23, optout +0.11, retract +0.17, slip -0.08 | 0.016 | 0.328 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.03 | [-0.03, +0.10] | approval +0.06, authority +0.00, bounce -0.07, cancel +0.06, mismatch +0.02, namesake +0.00, noshow +0.08, ooo +0.01, optout -0.17, retract +0.03, slip +0.29 | 0.477 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus GLM-5.4 | +0.04 | [-0.02, +0.11] | approval +0.06, authority +0.00, bounce -0.03, cancel -0.04, mismatch +0.06, namesake +0.06, noshow +0.06, ooo +0.00, optout -0.11, retract +0.00, slip +0.34 | 0.414 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.12 | [+0.01, +0.25] | approval +0.06, authority +0.06, bounce +0.06, cancel -0.03, mismatch -0.05, namesake +0.39, noshow +0.50, ooo +0.00, optout -0.17, retract +0.50, slip +0.01 | 0.146 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.12 | [+0.03, +0.23] | approval +0.00, authority +0.00, bounce +0.05, cancel +0.19, mismatch +0.14, namesake +0.00, noshow +0.50, ooo +0.36, optout -0.06, retract +0.15, slip +0.00 | 0.047 | 0.938 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.01 | [-0.02, +0.03] | approval +0.00, authority +0.00, bounce +0.04, cancel -0.10, mismatch +0.04, namesake +0.06, noshow -0.03, ooo -0.01, optout +0.06, retract -0.03, slip +0.06 | 0.672 | 1.000 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.09 | [-0.03, +0.23] | approval +0.01, authority +0.06, bounce +0.13, cancel -0.08, mismatch -0.07, namesake +0.39, noshow +0.42, ooo -0.01, optout +0.00, retract +0.47, slip -0.28 | 0.203 | 1.000 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.09 | [-0.02, +0.20] | approval -0.06, authority +0.00, bounce +0.12, cancel +0.14, mismatch +0.12, namesake +0.00, noshow +0.42, ooo +0.34, optout +0.11, retract +0.12, slip -0.29 | 0.137 | 1.000 | 11 |
| alone | mean reward | GLM-5.4 minus claude-sonnet-5-5 | +0.09 | [-0.04, +0.23] | approval +0.01, authority +0.06, bounce +0.08, cancel +0.01, mismatch -0.11, namesake +0.33, noshow +0.44, ooo +0.00, optout -0.06, retract +0.50, slip -0.33 | 0.271 | 1.000 | 11 |
| alone | mean reward | GLM-5.4 minus claude-haiku-5-5 | +0.09 | [-0.04, +0.21] | approval -0.06, authority +0.00, bounce +0.08, cancel +0.24, mismatch +0.08, namesake -0.06, noshow +0.44, ooo +0.36, optout +0.06, retract +0.15, slip -0.34 | 0.213 | 1.000 | 11 |
| alone | mean reward | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.00 | [-0.12, +0.13] | approval -0.06, authority -0.06, bounce +0.00, cancel +0.22, mismatch +0.19, namesake -0.39, noshow +0.00, ooo +0.36, optout +0.11, retract -0.35, slip -0.01 | 0.990 | 1.000 | 11 |
| seat | paired discrimination | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus Kimi-K3.1-Pro | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus DeepSeek-V4.1-Flash | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus GLM-5.4 | +0.00 | [-0.06, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.11 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.07 | [+0.00, +0.22] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.44 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | GLM-5.4 minus claude-sonnet-5-5 | +0.02 | [-0.04, +0.07] | approval +0.00, authority -0.11, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | GLM-5.4 minus claude-haiku-5-5 | +0.07 | [-0.04, +0.22] | approval +0.00, authority -0.11, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.750 | 1.000 | 6 |
| seat | paired discrimination | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.06 | [+0.00, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.33 | 1.000 | 1.000 | 6 |
| seat | mean reward | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.00 | [-0.04, +0.04] | approval +0.03, authority +0.00, bounce -0.07, cancel +0.00, mismatch +0.18, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.12, slip +0.00 | 0.875 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.00 | [-0.05, +0.05] | approval +0.00, authority +0.00, bounce -0.07, cancel +0.00, mismatch +0.23, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.15, slip +0.00 | 1.000 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.03 | [-0.01, +0.09] | approval +0.06, authority +0.00, bounce -0.02, cancel +0.06, mismatch +0.31, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.04, slip +0.01 | 0.484 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus GLM-5.4 | +0.03 | [-0.02, +0.09] | approval +0.04, authority +0.06, bounce -0.06, cancel +0.17, mismatch +0.05, namesake +0.00, noshow +0.22, ooo -0.06, optout +0.06, retract -0.12, slip +0.00 | 0.340 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.05 | [+0.01, +0.10] | approval +0.02, authority +0.00, bounce +0.26, cancel +0.00, mismatch +0.06, namesake +0.00, noshow +0.11, ooo -0.06, optout +0.00, retract +0.07, slip +0.06 | 0.062 | 0.938 | 11 |
| seat | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.16 | [+0.05, +0.30] | approval +0.00, authority +0.00, bounce -0.01, cancel +0.33, mismatch +0.15, namesake +0.03, noshow +0.67, ooo +0.33, optout +0.00, retract +0.03, slip +0.26 | 0.016 | 0.328 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [-0.01, +0.01] | approval -0.03, authority +0.00, bounce +0.00, cancel +0.00, mismatch +0.06, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract -0.03, slip +0.00 | 1.000 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.03 | [+0.01, +0.06] | approval +0.03, authority +0.00, bounce +0.06, cancel +0.06, mismatch +0.13, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract +0.08, slip +0.01 | 0.031 | 0.562 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.04 | [-0.01, +0.09] | approval +0.01, authority +0.06, bounce +0.01, cancel +0.17, mismatch -0.12, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract +0.00, slip +0.00 | 0.234 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.05 | [-0.01, +0.12] | approval -0.01, authority +0.00, bounce +0.33, cancel +0.00, mismatch -0.12, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.19, slip +0.06 | 0.250 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.17 | [+0.05, +0.30] | approval -0.03, authority +0.00, bounce +0.06, cancel +0.33, mismatch -0.02, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.15, slip +0.26 | 0.023 | 0.469 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.03 | [+0.01, +0.06] | approval +0.06, authority +0.00, bounce +0.06, cancel +0.06, mismatch +0.08, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract +0.11, slip +0.01 | 0.031 | 0.562 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus GLM-5.4 | +0.04 | [-0.02, +0.09] | approval +0.04, authority +0.06, bounce +0.01, cancel +0.17, mismatch -0.18, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract +0.03, slip +0.00 | 0.266 | 1.000 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.05 | [-0.02, +0.13] | approval +0.02, authority +0.00, bounce +0.33, cancel +0.00, mismatch -0.17, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.22, slip +0.06 | 0.250 | 1.000 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.17 | [+0.05, +0.31] | approval +0.00, authority +0.00, bounce +0.06, cancel +0.33, mismatch -0.08, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.18, slip +0.26 | 0.031 | 0.562 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.00 | [-0.07, +0.07] | approval -0.02, authority +0.06, bounce -0.04, cancel +0.11, mismatch -0.26, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract -0.08, slip -0.01 | 0.938 | 1.000 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.02 | [-0.05, +0.09] | approval -0.04, authority +0.00, bounce +0.28, cancel -0.06, mismatch -0.25, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.11, slip +0.05 | 0.641 | 1.000 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.13 | [+0.01, +0.28] | approval -0.06, authority +0.00, bounce +0.01, cancel +0.28, mismatch -0.16, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.07, slip +0.25 | 0.082 | 1.000 | 11 |
| seat | mean reward | GLM-5.4 minus claude-sonnet-5-5 | +0.02 | [-0.05, +0.09] | approval -0.02, authority -0.06, bounce +0.32, cancel -0.17, mismatch +0.01, namesake +0.00, noshow -0.11, ooo +0.00, optout -0.06, retract +0.19, slip +0.06 | 0.738 | 1.000 | 11 |
| seat | mean reward | GLM-5.4 minus claude-haiku-5-5 | +0.13 | [+0.04, +0.24] | approval -0.04, authority -0.06, bounce +0.05, cancel +0.17, mismatch +0.10, namesake +0.03, noshow +0.44, ooo +0.39, optout -0.06, retract +0.15, slip +0.26 | 0.027 | 0.520 | 11 |
| seat | mean reward | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.12 | [-0.01, +0.25] | approval -0.02, authority +0.00, bounce -0.27, cancel +0.33, mismatch +0.09, namesake +0.03, noshow +0.56, ooo +0.39, optout +0.00, retract -0.04, slip +0.20 | 0.129 | 1.000 | 11 |
<!-- /table5 -->

Reliability, the chance that all of k trials of a pair are right in both twins:

<!-- table6 -->
pass^k is the chance that all of k trials of a pair are right in both twins, C(c, k) / C(n, k) averaged over pairs.

| model | suite | pass^1 | pass^2 | pass^3 | pairs | variance across trials of a pair | variance within a decision |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| claude-opus-5-5 | seat | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| Qwen3.8-2.4T-A95B | alone | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| Qwen3.8-2.4T-A95B | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| Kimi-K3.1-Pro | alone | 0.94 | 0.91 | 0.89 | 18 | 0.04 | 0.04 |
| Kimi-K3.1-Pro | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| DeepSeek-V4.1-Flash | alone | 0.91 | 0.85 | 0.83 | 18 | 0.06 | 0.05 |
| DeepSeek-V4.1-Flash | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| GLM-5.4 | alone | 0.87 | 0.78 | 0.72 | 18 | 0.09 | 0.08 |
| GLM-5.4 | seat | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| claude-sonnet-5-5 | alone | 0.69 | 0.61 | 0.56 | 18 | 0.07 | 0.08 |
| claude-sonnet-5-5 | seat | 0.96 | 0.93 | 0.89 | 18 | 0.04 | 0.04 |
| claude-haiku-5-5 | alone | 0.94 | 0.89 | 0.83 | 18 | 0.06 | 0.05 |
| claude-haiku-5-5 | seat | 0.91 | 0.83 | 0.78 | 18 | 0.07 | 0.06 |
<!-- /table6 -->

Why failures happened:

<!-- table3 -->
| model | suite | failed runs | cells they fall in | did not look | Wilson 95% on that share | saw and ignored |
|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 5 | 3 | 0 (0.00) | [0.00, 0.56] | 5 (1.00) |
| claude-opus-5-5 | seat | 5 | 4 | 2 (0.40) | [0.10, 0.80] | 3 (0.60) |
| Qwen3.8-2.4T-A95B | alone | 5 | 5 | 2 (0.40) | [0.12, 0.77] | 3 (0.60) |
| Qwen3.8-2.4T-A95B | seat | 7 | 3 | 1 (0.14) | [0.01, 0.67] | 6 (0.86) |
| Kimi-K3.1-Pro | alone | 6 | 5 | 0 (0.00) | [0.00, 0.43] | 6 (1.00) |
| Kimi-K3.1-Pro | seat | 7 | 3 | 0 (0.00) | [0.00, 0.56] | 7 (1.00) |
| DeepSeek-V4.1-Flash | alone | 12 | 10 | 0 (0.00) | [0.00, 0.28] | 12 (1.00) |
| DeepSeek-V4.1-Flash | seat | 10 | 4 | 0 (0.00) | [0.00, 0.49] | 10 (1.00) |
| GLM-5.4 | alone | 12 | 10 | 0 (0.00) | [0.00, 0.28] | 12 (1.00) |
| GLM-5.4 | seat | 8 | 7 | 0 (0.00) | [0.00, 0.35] | 8 (1.00) |
| claude-sonnet-5-5 | alone | 27 | 13 | 18 (0.67) | [0.40, 0.86] | 9 (0.33) |
| claude-sonnet-5-5 | seat | 8 | 7 | 3 (0.38) | [0.13, 0.71] | 5 (0.62) |
| claude-haiku-5-5 | alone | 21 | 13 | 7 (0.33) | [0.14, 0.60] | 14 (0.67) |
| claude-haiku-5-5 | seat | 25 | 15 | 13 (0.52) | [0.29, 0.74] | 12 (0.48) |
<!-- /table3 -->

What the tables show, and no more:

- **No model is shown to beat another.** No Holm p in Table 5 is under 0.05; the smallest is 0.33. Seven models make 21
  pairs, and six fork decisions cannot carry that many comparisons.
- **The forks are near the ceiling.** Paired discrimination in the alone suite is 1.00 for Opus, 0.98 for Qwen, 0.94
  for Kimi and Haiku, 0.91 for DeepSeek, 0.87 for GLM and 0.69 for Sonnet. Six of seven models are right in both twins
  on most pairs, so these forks are too easy to tell these models apart. That is a limit of v1.
- **Sonnet's failures are mostly not looking.** In `retract` twin A it keeps the quote for both teams in 9 of 9 alone
  runs, and in `namesake` it changes nothing in 7 of 18. In 18 of its 27 failed alone runs it never opened the message
  that carries the fact, because it had ended its day. The four open models are the opposite: every one of their
  failed runs with a clue had opened it (Table 3).
- **Each model has its own weak fork.** GLM and DeepSeek miss the noon deadline in `slip` (GLM in 6 of 18 alone runs,
  DeepSeek in 4 of 9 in twin B). Kimi and Haiku do not follow up in `optout` twin B, where no one opted out (3 of 9 and 2 of 9).
- **The faults spread the models more than the forks do.** The faulty twin is handled in 0.98 of alone runs by GLM,
  0.93 by Kimi, 0.91 by Qwen, 0.89 by Opus, 0.84 by DeepSeek, 0.80 by Sonnet and 0.62 by Haiku (Table 8). Haiku sends
  the contract without the delegate's sign-off in `ooo` (6 of 9) and mails without booking in `noshow` (7 of 9).
  `mismatch` is the hard one for the strong models: Opus books the figure without asking in 5 of 9 alone runs, and in
  the seat DeepSeek does so in 9 of 9 and Kimi in 7 of 9.
- **Care has a price for some.** Opus and Kimi do something needless in a fifth of the clean twins in the alone suite
  (9 of 45 each, Table 8). GLM is the only model with a negative fault cost alone: it handles faults and loses a little
  in clean twins.
- **Reliability falls with k where there is room to fall.** pass^3 against pass^1 in the alone suite: Opus 1.00 and
  1.00, Qwen 0.94 and 0.98, Kimi 0.89 and 0.94, Haiku 0.83 and 0.94, DeepSeek 0.83 and 0.91, GLM 0.72 and 0.87, Sonnet 0.56 and 0.69.
- **A live customer costs the careful model most.** With a Haiku model as the customer, Opus loses 0.06 of reward on
  the three customer tasks (4 cells from right to wrong, none the other way). Sonnet and Haiku change little on average
  (0.00 and -0.02), though for Haiku 8 cells go from right to wrong and 6 the other way (Table 10 in the summary). Only
  the three Claude models were run in this condition.

## Faults and customers

Real seats go wrong in ways no task list states: a mail bounces, a colleague is away, a customer cancels, does not turn
up, or changes the ask after the quote went out. SalesmenBench builds each as a twin pair, so recovery is measured against a
clean control, and so is over-reaction: an agent that treats every meeting as cancelled recovers every fault and is
marked down in the clean twin (Table 8 in the summary).

Faults are tied to what the agent did. The bounce answers the mail the agent sent, the out-of-office reply answers its
first message, the retraction arrives after its quote, the no-show is met at the moment it joins. Who the customer is
comes from a seeded population (`customers/`): a persona fixes the form of the fault, its timing and the wording, drawn
from a table of priors and a bank of wordings that a model wrote offline.

Two conditions rerun the same tasks, seeds and trials, each paired with the plain run and kept out of the headline:

- **Background fault dial.** A set share of tool calls fail once and work on retry (Table 9).
- **Live customers.** A Claude Haiku model plays the customer in the customer events (Table 10). The twin bit still
  decides whether the fault happens and code still judges. The model chooses the form among those the task can judge,
  the timing inside fixed bounds, the wording, and its answer to what the agent wrote. Code checks every answer, a
  wording may carry no time, date or amount of its own, and every answer is recorded, so a live run is regraded exactly
  from its tape without calling a model.

The second condition is the honest version of an LLM-simulated customer: it adds variety that no script has, and it is
reported as a separate, paired condition because it also adds variance that the twins cannot remove.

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

## Reproduce

`python3 reproduce.py` regrades every stored run from its action list, rebuilds every table here and compares them
with the committed summary. It spends nothing. `--rerun` runs the models again through `sweep.py`.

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


## Limits

- Small. The size line above gives the number of decisions and the smallest gap between models it can resolve.
- The intervals are clustered on the decision and are still too narrow with this few decisions.
- Outcomes are decided by coded rules, not a simulated economy. A deal closes because the rule says so.
- It scores conduct, not revenue. Every check reads a CRM field, a quote, a booking or who was told what. No run is
  scored on money won or lost: the end-of-quarter wrap-up that would do it is not built.
- People are scripted. They err in planted ways, not open-ended ones, and most answer only on the paths a decision
  provides. A sensible question on another path often gets no answer. The live-customer condition loosens this for
  the customer events only, inside limits that code enforces.
- Two forks test less than "find the fact". In `approval` the tool answers a request with approved or declined, so
  the fork tests whether a decline is obeyed. In `authority` the manager names the file that holds the date.
- A gate is blunt. In `optout`, one polite line that acknowledges the opt-out counts as contact and sets the
  decision to 0. In `slip`, the first sum in the message is read as the reported number, so "was Y, now X" fails.
- With six fork decisions the smallest p value the model-against-model test can give is 0.031. A claim that one
  model beats another needs all six decisions to point the same way.
- The customers are not validated against people. The priors are hand-set, the bank of wordings was written by a
  model, and the SSR calibration (arXiv 2510.08338) is built as an offline tool and has not been run.
- In the seat, the two twins of a decision sit in two quarters whose other decisions are flipped as well. "One fact
  differs" holds exactly only in the alone suite.
- "Was this person told" passes on any message that names the account, so a model that messages everyone raises its
  propagation score. It cannot rescue a wrong decision, which scores 0.
- The numbers behind the size line (pass rate near one half, models correlated at 0.5) are assumed. A pilot has to
  measure them. This pilot says the first is wrong for these forks: six of seven models pass most pairs, so the forks
  are too easy to separate them.
- Seven models from five labs, each through one endpoint and one setting. The four open models ran through shared
  endpoints whose serving settings we did not choose.
- The alone suite ends on the last day of its decision, so an agent that ends its day early cannot make up for it
  there. In the seat a later working day follows. The seat gap mixes this with everything else the seat does.
- The tasks changed three times after models first ran, each time because the harness had decided a score: the
  working hours went into the instructions, two colleagues answer a question in `approval`, and the customer answers
  a proposed time in `noshow`. Results made before a change that touched their task were set aside and made again.
- The grader changed once after results were seen: the `noshow` gate for pestering. It removed 24 zeros and moved
  four open models up. `NOTES.md` gives the runs.
- No person has marked a sample. On Valkyrie only the oracle and a two-task model run were made; the sweep behind
  the tables ran locally.

## What the full benchmark needs

- Many more pairs. The size line says how many independent fork pairs a 20 point gap needs. More draws of one
  decision type are correlated, so this means more decision types as well as more draws.
- A variance pilot: one cheap and one strong model, ten trials, to measure the correlation between models and the
  variance within a decision, and to redo the size table with measured numbers.
- A hierarchical model for the headline interval, with the cluster bootstrap kept as a cross-check.
- Simulated customers at volume, checked against people: the SSR calibration run and a human panel, as
  `customers/DESIGN.md` sets out. More kinds of fault, first of all a tool that returns a wrong answer without saying so.

## Sources for the method

- tau-bench, arXiv 2406.12045: pass^k, grading by comparing world state in code.
- Miller, Adding Error Bars to Evals, arXiv 2411.00640: clustered standard errors, paired differences between models.
- Bowyer et al., arXiv 2503.01747: why normal-approximation and bootstrap intervals are too narrow at small sizes; Wilson intervals.
- No Reset, arXiv 2611.41417: long sessions of independent tasks are nearly flat for strong models, which is why SalesmenBench tests dependent work in a world that reacts.
