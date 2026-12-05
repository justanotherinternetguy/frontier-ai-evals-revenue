# The two-minute video: what to show and say

For the person recording (WP-15). Two minutes or less. Record a browser window at 1280 wide; the viewer page is
built for that width. Every number said aloud is read off the screen, from `results/v1/summary.md`.

## Before recording

1. Pick the pair to show. Best is a fork where one model is right in one twin and wrong in the other, since that is
   the whole idea in one picture. Table 2 of the summary lists the `ok` rate per decision and twin for each model;
   look for a row near 1.00 in one twin and near 0.00 in the other.
2. Build the page for that pair, and a second page for the same decision and model in the seat if the seat differs:

   ```bash
   python3 view.py results/v1/<model>/alone-<decision>-A-s0__t0.json results/v1/<model>/alone-<decision>-B-s0__t0.json -o out/video-alone.html
   ```

3. Open `out/video-alone.html`, `results/v1/headline.png` and `results/v1/summary.md` in three tabs.

## Shots

| Time | On screen | Say |
|---|---|---|
| 0:00 to 0:20 | The top of the viewer page: the decision name and the two boxes under "the one fact that differs" | Benchmarks run a task once, in one world. A model that always follows up passes every task where following up is right. You cannot tell a decision from a habit. So every SalesmanBench decision exists twice. The two worlds are built from the same seed and differ by one fact. |
| 0:20 to 0:35 | Scroll to the highlighted row marked "differs between the twins" | This is that fact. It is not in the prompt. It sits in a message the model has to open. Same sender, same subject, same minute in both worlds. Only the text differs. |
| 0:35 to 1:05 | Scroll slowly down both columns to the verdicts | Left and right are the same model. Read out what it did in each: what it opened, what it sent, what it changed in the CRM. Then the verdicts at the bottom. Right in both twins is the score. The grader is code that reads the office state. It replays the recorded actions, so a run cannot claim a score. |
| 1:05 to 1:25 | The figure `headline.png` | Each pair is run alone, in a fresh world, the way task benchmarks run, and again inside a quarter with other work and days off in between. Blue is alone, orange is in the seat. Read the two bars for one model and the seat gap for it from Table 1b. |
| 1:25 to 1:45 | `summary.md`, the size line and Table 5 | This is a pilot and we say so. Read the size line: how many decisions, and the smallest gap between models it can resolve. Then one row of Table 5, with its interval. Do not say one model beats another unless the Holm p in that row is under 0.05. |
| 1:45 to 2:00 | A terminal running `python3 reproduce.py`, ending on "identical to the committed results/v1/summary.md" | Every task has a scripted reference answer that scores full marks and two habit policies that each fail one twin. One command regrades every run from its recorded actions and rebuilds these tables. |

## If the viewer page looks wrong

Record the terminal instead: `python3 look.py` does not read the new result files, so use
`python3 -m json.tool results/v1/<model>/alone-<decision>-A-s0__t0.json | less` and show the `decisions` block of
each twin, then the figure and the summary as above.
