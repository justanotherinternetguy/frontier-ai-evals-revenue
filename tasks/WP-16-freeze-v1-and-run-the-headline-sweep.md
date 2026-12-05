# WP-16 Freeze v1 and run the headline runs on Valkyrie

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** lead session. **Owns:** `results/v1/`. **Waits on:** WP-01 to WP-10.

- `python3 check.py` green on every decision and the seat. Commit, tag `v1`, push the tag. No task changes after this.
- Push the frozen dataset: `valk dataset push tenure/tenure-v1 datasets/tenure-v1 --tag v1`. Oracle run over all of it: every task 1.0.
- Headline runs on Valkyrie: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, three trials each, one `valk run start` per model and trial labelled `v1-t<trial>`, cheapest model first so a problem shows up early.
- `python3 valk_pull.py <run ids>` writes the result files. Commit them, action lists included, so `reproduce.py` can regrade them without spending anything.
- Fallback if Valkyrie is blocked on secrets at the freeze: the same runs through `sweep.py` locally, same grader, and the write-up says so.
- If a grader bug shows up after the freeze: fix it, regrade from the stored action lists, tag `v1.1`, and say so in the write-up. Never rerun only the runs that looked wrong.

**Done when** every model, task and trial has a result file and `analyze.py` runs on them.
