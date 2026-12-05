# WP-15 Viewer for the demo video

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent for the viewer, partner records the video. **Owns:** `view.py`. **Waits on:** WP-09 for a result file.

The video is two minutes or less. It should show one decision, both twins, one model, side by side: the same inbox, one fact different, and what the model did in each.

- `python3 view.py results/v1/<model>/alone-<decision>-A-s0__t0.json results/v1/<model>/alone-<decision>-B-s0__t0.json` writes one self-contained HTML file: two columns, a shared clock, each action as a row (what was read, sent, changed), the differing fact highlighted, and the verdict at the bottom with checks and gates.
- Then one screen for the headline figure from `analyze.py`.
- Suggested script for the two minutes: the problem (one task, one world, no control), the twin idea, one pair played side by side, alone versus in the seat, the table.

**Done when** the HTML opens from a file and a recording of two minutes or less exists.
