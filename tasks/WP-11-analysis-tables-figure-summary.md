# WP-11 Analysis: tables, figure, summary

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent analyst (lead session starts it unless someone claims it here). **Owns:** `analyze.py`. **Waits on:** WP-00 for policy result files; real numbers arrive with WP-16.

`python3 analyze.py results/v1` reads every result file (`SPEC.md` 4.5) and writes `results/v1/summary.md` and `results/v1/headline.png`.

- Table 1, per model, alone and seat side by side: paired discrimination (forks), fault cost (faults), propagation, gate rate, mean reward. Bootstrap intervals over (decision, seed) pairs.
- Table 2, per decision by model: `ok` rate in twin A and twin B. This shows which habit each model has.
- Table 3, failures split into "never opened the clue" and "opened it and still got it wrong".
- Table 4, the scripted policies, as the proof the grader works: best, habitA, habitB, idle.
- Figure: paired discrimination alone versus in the seat, one pair of bars per model.
- A trial counts toward paired discrimination only when both twins of the pair have a result for the same model and trial. Runs with a `stop` that is not `done` or `step cap` are listed and excluded.
- Standard library plus matplotlib only.

Build it now against the policy result files that `check.py` writes, so it is ready when model results land.

**Done when** the four tables render from policy results and every number in table 4 matches `check.py`.
