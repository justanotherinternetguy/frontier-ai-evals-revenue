# WP-12 Human-label tool and the labels

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent for the tool, partner for the labelling. **Owns:** `label.py labels/`. **Waits on:** WP-00 for the tool; WP-16 for model messages to label.

The judges want the grader checked against human labels with agreement reported.

- `python3 label.py sample results/v1 --n 50` writes `labels/sample.csv`: one row per sampled item with the task id, the decision, a plain description of the situation in that twin, what the agent did (the messages it sent on that decision, the CRM change, the booking), and an empty `human_ok` column. The grader's verdict goes to a separate file, `labels/key.csv`, so the person marking cannot see it.
- Sample evenly across decisions, twins and models, half from runs the grader passed and half from runs it failed.
- A person fills `human_ok` with 1 or 0: "was this the right thing to do here?"
- `python3 label.py score` prints agreement, Cohen's kappa and the list of disagreements, and writes `labels/agreement.md`.

**Done when** 50 rows are marked by a person and `labels/agreement.md` exists. Every disagreement is either a grader bug to fix before the freeze or a line in the write-up.
