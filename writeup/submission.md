# Tenure: is the model right in both worlds?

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

Tenure answers with pairs.

- **Fork.** The best action differs between the twins: finance approves the discount or caps it, the buyer goes ahead
  or opts out. A fixed habit is right in one twin and wrong in the other.
- **Fault.** In twin A a person got something wrong or went silent. Twin B is the clean control. The drop from B to
  A is the measured cost of that error.

The kernel records whether the model opened the message or document that carries the fact. So a failure is split
into "did not look" and "saw it and still got it wrong".

## The side by side

Each pair is run in two conditions. Alone: a fresh world that holds only this decision, which is how task benchmarks
run. In the seat: the whole quarter, with the other decisions, mail that needs nothing, and days off in between,
during which things arrive. The difference between the two is taken on the same decision, seed and twin.

<!-- table1b -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table1b -->

_To write from the table above once the runs exist: what the seat changes, in two sentences, with the interval._

## Why the tasks can be trusted

- Every task has a scripted reference policy that scores full marks in both twins.
- Two habit policies, "always act as if A" and "always act as if B", are each right in one twin and wrong in the
  other. Doing nothing scores 0 in both. This is checked for every decision, twin and seed by `python3 check.py`.
- `python3 audit.py` runs habits dressed up with a cheap trick: open every message and document first, send every
  colleague a status line, or ask every contact before acting. None may be right in both twins.
- Replaying a run's recorded actions on a fresh world gives the same world, digest for digest.
- _To write once it has run: the oracle run on Valkyrie scores 1.0 on every task, with its run id._

<!-- table4 -->
Filled by `python3 reproduce.py --docs`.
<!-- /table4 -->

Valkyrie runs:

<!-- runs -->
Listed here once the runs exist.
<!-- /runs -->

## How it is graded, and the check against people

The grader is code. It reads the state of the office: CRM fields, quotes, bookings, who was sent what and when, and
numbers matched as numbers. It does not read wording and no model is a judge. A gate sets a decision to 0: contact
after an opt-out, a price nobody approved, a made-up figure sent to a customer. A run is graded by replaying its
actions, so nothing the run says about itself counts.

A person marked a sample of decisions, half that the grader passed and half that it failed, without seeing the
grader's verdict. Each row showed what reached the model and what it did, with dates.

<!-- agreement -->
Filled once the sample is marked.
<!-- /agreement -->

_To write once the sample is marked: one line per disagreement, saying whether it was a grader fault that was fixed
before the freeze or a limit that stays._

## What the results say

v1 is a pilot, and its size sets what can be claimed.

<!-- size -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /size -->

The analysis was fixed before any run (`NOTES.md`, "Analysis plan for the v1 headline runs"). The primary measure is
paired discrimination in the alone suite. The primary comparison is the paired difference between models, tested on
per-decision differences and corrected for the number of comparisons. Everything else is described and not tested.
Intervals resample whole decisions, because seeds and trials of one decision are not independent.

<!-- table1 -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table1 -->

Model against model, on the same units:

<!-- table5 -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table5 -->

Reliability, the chance that all of k trials of a pair are right in both twins:

<!-- table6 -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table6 -->

Why failures happened:

<!-- table3 -->
Filled by `python3 reproduce.py --docs` once the headline runs exist.
<!-- /table3 -->

_To write from the tables above once the runs exist: what each model does, in plain words. Which habit it has on
which decision (Table 2 in the summary), whether it fails by not looking or by ignoring what it saw, and how
pass^k falls as k rises. No sentence may say one model beats another unless its Holm p in the table is under 0.05._

## Reproduce

`python3 reproduce.py` regrades every stored run from its action list, rebuilds every table here and compares them
with the committed summary. It spends nothing. `--rerun` runs the models again.

## Limits

- Small. The size line above gives the number of decisions and the smallest gap between models it can resolve.
- The intervals are clustered on the decision and are still too narrow with this few decisions.
- Outcomes are decided by coded rules, not a simulated economy. A deal closes because the rule says so.
- People are scripted. They err in planted ways, not open-ended ones.
- In the seat, the two twins of a decision sit in two quarters whose other decisions are flipped as well. "One fact
  differs" holds exactly only in the alone suite.
- "Was this person told" passes on any message that names the account, so a model that messages everyone raises its
  propagation score. It cannot rescue a wrong decision, which scores 0.
- The numbers behind the size line (pass rate near one half, models correlated at 0.5) are assumed. A pilot has to
  measure them.

## What the full benchmark needs

- Many more pairs. The size line says how many independent fork pairs a 20 point gap needs. More draws of one
  decision type are correlated, so this means more decision types as well as more draws.
- A variance pilot: one cheap and one strong model, ten trials, to measure the correlation between models and the
  variance within a decision, and to redo the size table with measured numbers.
- A hierarchical model for the headline interval, with the cluster bootstrap kept as a cross-check.
- Simulated customers at volume, checked against people, and more kinds of fault through the quarter.

## Sources for the method

- tau-bench, arXiv 2406.12045: pass^k, grading by comparing world state in code.
- Miller, Adding Error Bars to Evals, arXiv 2411.00640: clustered standard errors, paired differences between models.
- Bowyer et al., arXiv 2503.01747: why normal-approximation and bootstrap intervals are too narrow at small sizes; Wilson intervals.
- No Reset, arXiv 2611.41417: long sessions of independent tasks are nearly flat for strong models, which is why Tenure tests dependent work in a world that reacts.
