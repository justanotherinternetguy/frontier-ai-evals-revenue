# WP-14 README, reproduce.py, write-up

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent writer; both people review. **Owns:** `README.md reproduce.py writeup/`. **Waits on:** WP-11 and WP-16 for the numbers. Start the structure now.

- `reproduce.py`: one command. By default it regrades the committed action lists in `results/v1` (free, deterministic) and reprints the headline table through `analyze.py`. With `--rerun` it runs the models again through `sweep.py`.
- `README.md`: what the benchmark is in five lines; the headline table; the one command; how to run one task by hand; how to add a decision; the scripted proof table; grader agreement with human labels; limits. Short and plain.
- `writeup/submission.md`: the text for the form. What other evals miss and the side-by-side that shows it; how tasks are made trustworthy; the grader check; what the results say about each model; limits (`SPEC.md` section 6).
- Every number comes from `results/v1/summary.md`. No number is typed by hand.
- Plain writing: short sentences, no em dashes, no hype.

**Done when** a fresh clone runs `python3 reproduce.py` and prints the same headline table as the README.
