# WP-16 Freeze v1 and run the headline sweep

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** lead session. **Owns:** `results/v1/`. **Waits on:** WP-01 to WP-09.

- `python3 check.py` green on every decision and the seat. Commit, tag `v1`, push the tag. No task changes after this.
- Sweep: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, three trials, alone suite then seat suite, cheapest model first so a problem shows up early.
- Commit the result files, action lists included, so `reproduce.py` can regrade them.
- If a grader bug shows up after the freeze: fix it, regrade from the stored action lists, tag `v1.1`, and say so in the write-up. Never rerun only the runs that looked wrong.

**Done when** every model, task and trial has a result file and `analyze.py` runs on them.
