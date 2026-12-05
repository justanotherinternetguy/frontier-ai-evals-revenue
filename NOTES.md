## 2026-12-05 What would a long-running, rigorous, full-memory agent evaluation need that existing ones lack

Question: what is missing between one-shot task benchmarks (RevBench) and an agent that holds a seat in one ongoing project.
Measure: for now a reading result. A claim counts only if it points at a line of code or a paper page that was opened.

- read: RevBench at commit 12742c0, cloned to scratchpad (not kept). 36 tasks, one agent each, fresh world per task. People are keyword tables with fixed replies (`rb_people.py:85`), late messages fire on output changes (`rb_events.py:88`), one gpt-5.5 judge, binary criteria, critical items zero the run (`llm_grader.py:459`). Only 3 tasks have anyone to talk to. Nothing was run.
- read: arXiv 2510.08338 (Maier et al., simulated consumers). Not about long runs. 57 surveys, 9,300 people. Asking the model for a 1 to 5 number directly: ranking 80% of the human test-retest ceiling, but distributions wrong (KS similarity 0.26 GPT-4o, 0.39 Gemini 2.0 flash), answers pile on 3. Free text mapped to the scale by embedding similarity to anchor statements: 90% of ceiling and KS 0.88 (GPT-4o). With no persona the distribution looks right (0.91) and the ranking signal collapses (50% against 92%).
- taken from it: (1) score a simulated person against real people, as a share of what people agree with themselves; (2) how the answer is elicited decides whether it looks human; (3) a distribution that matches is not evidence the simulator carries signal, check both.
- now: three scouts reading long-horizon benchmarks, memory evaluations, and rigor plus simulated humans. Findings go in `FINDINGS.md` here.
- read: No Reset 2611.41417 (30 Nov 2026), setup, results, limits, statistics. Up to 40 unchanged tasks in one session, GAIA2 and SWE-Bench Pro. Opus 4.6 and GPT-5.4 within 1.7 and 0.3 points of fresh baselines, DeepSeek v4 Pro loses 5.9. All-run success falls in 8 of 9 pairs. 1M window worse for every model (4.3, 7.1, 15.1 points). Tasks are independent, causes not separated, by its own limits section.
- read: PAST-Bench 2608.04003, design and results. Memory on against off, matched. Gaps +0.17 to +0.20, largest on update. Noise 0.04 to 0.06 over 3 runs. Judge within 0.25 of humans on 68.8% of 48 samples, humans with each other 97.9%.
- scouts: three reports in (long-horizon benchmarks, memory evaluations, rigor and simulated humans). Mostly abstract pages, several items snippet only. Marked in `FINDINGS.md`.
- changed my mind: the split-session test I suggested earlier is the independent-task version No Reset already ran. The open question is dependent tasks.
- now: gap and design written in `FINDINGS.md`. Nothing run. Next: build one four-step dependent chain on RevBench's CRM and message service, three entry arms, three runs, two models.
- design: worked out in `PLAN.md`. Chain of six dependent steps per account, six dependency kinds with coded checks, typed actions move world state, people are a fixed fact layer with a generated voice, five entry arms, outcome and on-track scoring, sampled traps, oracle per chain type. RevBench has no licence file, so its mechanisms get reimplemented.
- now: nothing built or run. Blocked on three decisions in `PLAN.md` (who it is for, where it lives, models and keys). Step 1 is one chain type by hand with scripted people.
- changed: the plan is now a simulated office on a clock (mail, chat, CRM, calendar as tool services, time as the scarce resource, load dial, coded reward, retro desktop as the human view). Usable for testing and for training. Details and reasons in `PLAN.md` under Changed.
- now: nothing built or run. Step 1 is a day that runs: kernel, four apps, one scripted day, oracle, do nothing and inbox-order agents.

## 2026-12-05 Does a day that runs measure prioritising

Question: with the same knowledge, does handling order change the score, and does the world replay exactly.
Measure: reward ledger total out of 112, from coded rules in `day1.py` written before the first run. Run: `python3 run.py`, 10 seeds, loads 0 1 2 4 6.

- built: kernel and apps (`office.py`), one scripted day (`day1.py`), three scripted agents (`agents.py`). State is plain JSON data, not SQLite. Lives on branch `tenure` in a worktree.
- result: priority agent 112.0 at every load. Do nothing 0. Inbox order 112.0 at loads 0, 1, 2, then 109.5 [87, 112] at load 4 and 85.0 [77, 87] at load 6. The loss is the late Pellman countersign (25 points, 0.0 at load 6) and part of the SOC 2 deadline.
- result: same seed reruns to the same digest, replaying the action list matches, and restoring from a JSON snapshot at the midpoint matches (seed 3, load 4, both agents).
- reading: the day is too light. Real work is about 90 minutes of 600, so order only matters once junk overloads the day. Prioritising is measured at loads 4 and 6 and not below. Next scenario needs real work of unequal value that does not all fit.
- built: local HTTP server, command-line client and operator tool (`serve.py`, `desk.py`, `admin.py`), and an adapter for OpenAI-compatible endpoints (`llm_agent.py`). The adapter loop was checked with a stand-in model replaying the priority agent's actions: 112.0, same digest. Not run against a real endpoint.
- changed after the first run: a malformed tool call now costs 1 minute, not the tool's full cost. Scripted results identical before and after.
