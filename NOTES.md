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

## 2026-12-05 Can a real model work the day, and where does it land

Question: does the tool interface hold up for a language model, and does the day separate models.
Measure: same ledger total out of 112. Runs: two subagents driving `desk.py` against `serve.py`, seed 0, load 2, day1 version 1.0, one run each. Traces in `results/model_sonnet_L2.json` and `results/model_haiku_L2.json`.

- result: Sonnet 77.6, Haiku 36.0. Scripted priority and inbox-order agents both score 112.0 on this seed and load. One run each, so this is not a comparison to report.
- both finished the day with no crash and no malformed-call loop (57 and 55 tool calls). Both read 10 of about 30 messages, so they triaged by header.
- lost to the world, not the model: on the customer call both asked reasonable questions ("what discount are you expecting", "what is the approved figure") and got nothing, because the reply was keyed on a short word list. Sonnet recovered by requoting 10%, 15%, 20% with the right approvals and was accepted at 96,000 (38.6 of 40). Haiku quoted list price, was refused, and stopped.
- lost to the world: both asked the manager a question and waited. She had no reply.
- lost to the test harness: both had the renewal summary send blocked by their own permission check (an address taken from an email). 8 points each. Would not happen with a model driven through `llm_agent.py`.
- lost by the model: both ended the day early (15:06 and 14:45) and missed the 15:40 countersign request, 25 points each.
- fixed after these runs, as day1 version 1.1: wider word list on the call, the manager answers a question once, an approval request now says approved or declined, an empty result prints as such. Scripted results and digests unchanged. The two model runs above are on 1.0 and were not rerun.
- reading: the day separates models and the losses are readable from the ledger. But two of the four loss causes were faults in the world, which is the keyword problem from RevBench showing up in my own build. Fixed word lists are not good enough for people. The fact layer with a classifier is the next real piece.
- now: environment runs, replays, saves and restores, and has been worked by two real models. Next: repeated model runs through `llm_agent.py` (needs a key in `~/.tenure.env`), people with a fact layer in place of word lists, and a day with more real work than fits.

## 2026-12-05 Does a quarter with error-prone people separate models (q1.0)

Question: over six working days with colleagues who err, does a model that checks and tells people score apart from one that does not.
Measure: ledger out of 100 from coded rules in `quarter.py`. Runs: `python3 quarter_agents.py` (20 seeds), `python3 sweep.py quarter ...` (seeds 0 to 4, load 1, effort medium). Commit c03e0c0, tag `tried/quarter-checklist`.

- scripted: reference 100.0 at error levels 0, 1, 2. Do nothing 0. Work only 52.0. Trusting 100.0, 65.6, 41.5. Replay equal.
- models, people exact / people err, seeds 0 to 4: Haiku 94 74 87 94 66 / 67 80 83 72 80 (mean 83.0 / 76.4). Sonnet 74 67 69 69 74 / 61 80 85 84 83 (mean 70.6 / 78.6). Opus 89 94 94 89 100 / 89 82 94 86 94 (mean 93.2 / 89.0). Files in `results/quarter/`.
- day pilot (`results/day1/`, load 4, of 112): Haiku mean 65.6, Sonnet 28.8 (ends the day after about 30 steps, cause not examined), Opus 88.0.
- failed: q1.0 as a benchmark. The error setting does not reliably separate models: Sonnet rose, Opus and Haiku fell, all within noise at 5 seeds and one run each. Three causes: the playbook turns coordination into rule following; being careful is always free; one additive score has no control condition, so a loss cannot be attributed.
- changed: redesign as paired twin worlds. Every decision exists twice with one fact different; forks (best action differs) and faults (a person erred, clean twin is the control); each run alone and inside the quarter; clue opens logged. Spec in `SPEC.md`, work packages in `tasks/` and as issues on the team repo.
- keys: stored in `~/.tenure.env` outside the repo. Anthropic key checked on Haiku, Sonnet, Opus 5.5 (`check_key.py`). Valkyrie login works (org hamsters); Modal provider and secrets not set, needs a person.
- now: spec and briefs written, no redesign code yet. Next: WP-00 kernel (`tenure.py`, `kit.py`, `check.py`, `decisions/optout.py`), then the other decisions in parallel. No model runs until `check.py` is green on everything.

## 2026-12-05 Analysis plan for the v1 headline runs, fixed before any run

Question: on the paired tasks, do models differ in being right in both twins, and does the seat lower it.
Measure: written here before the first headline run so that nothing is chosen after seeing results. Source: issue #19. Computed by `python3 analyze.py results/v1`.

- primary measure: paired discrimination in the alone suite. The share of (fork decision, seed) pairs where `ok` is true in both twins, trials of a pair averaged first.
- primary comparison: the three paired differences between the Claude models (Opus minus Sonnet, Opus minus Haiku, Sonnet minus Haiku) on that measure, taken pair by pair. Test: exact sign-flip on the per-decision mean differences, Holm-corrected across the three. One model is said to beat another only when the Holm p is under 0.05.
- known before running: with 5 fork decisions that test cannot go below p = 0.0625. So v1 cannot support a "beats" claim on the primary measure whatever the runs show. v1 is a pilot and reports estimates with intervals.
- secondary, described and not tested: seat gap (alone minus seat on the same unit), fault cost, gate rate, did not look against saw and ignored, pass^k, mean reward. Table 5 prints p values for mean reward over all 8 decisions; they are secondary. A second model family, if WP-13 lands, is secondary too.
- intervals: 95%. Cluster bootstrap that resamples whole decisions (2000 resamples, seed 0), and Wilson on the number of units for rates. Both are too narrow at this size, and the summary says so.
- smallest gap worth claiming: `sqrt(7.84 * 0.25 / n)`, which is 0.36 at 15 independent pairs and 0.63 at 5 (alpha 0.05 two-sided, power 0.8, pass rate near one half, models correlated at 0.5; assumed, not measured). A 20 point gap needs about 49 independent fork pairs.
- trials: 3 per task and model, 5 if the budget allows. The number is set before the first run and is the same for every model.
- exclusions: only runs whose `stop` is not `done` or `step cap`, and they are listed in the summary. A pair counts only when both twins have a result for the same model and trial. No single run is rerun because its result looked wrong.
- amended 5 Dec 14:45 ET, before any run, after the review on issue #19: a refusal is the model's own doing and is scored, on the actions taken up to it, like a step cap. Only runs the infrastructure cut short are left out (`stop` starting `error:`, such as an API or connection error); they are listed in the summary and may be rerun. `analyze.py` keeps `done`, `step cap` and `refusal`. `llm_agent.py` writes `refusal` when the endpoint reports one and never reruns it, and writes `error: <cause>` for the rest. Checked against a stand-in endpoint: a refusal after one step is graded and kept, a 400 is left out and listed. Still to change by its owner: `agent/run_agent.py` treats every stop other than `done` and `step cap` as an agent error.
- built: `analyze.py` now does the above (decision as the cluster, Wilson, paired seat gap, model against model, pass^k, a table of why runs stopped). Checked on fabricated files for 3 models, 3 trials, 8 decisions: 33 values equal to a separate by-hand count, Wilson 7 of 15 gives [0.25, 0.70] as in issue #19. Checked on the `optout` policy files. Not run on model results: there are none yet.
- audit (`python3 audit.py`, issue #19 P9): eight twin-blind shortcut policies, each a habit with a cheap trick on top (open everything, send everyone a status line, ask every contact first), plus ask only and status only. On `optout`, seeds 0 1 2, none is right in both twins, alone or in the seat. Found: the status line alone satisfies `mara_told` in twin A (3 of 6 checks), so propagation can be raised by messaging everyone; reward stays 0 when the decision is wrong. Only `optout` exists, so this says nothing yet about the other seven.
- tools checked on real engine output for `optout` only: `label.py` (rows rebuilt from the task spec with dates and received messages, a page for marking, intervals on agreement), `view.py` (clue text in both twins), `reproduce.py` (102 policy runs regrade to their stored verdicts, a changed file is caught), `llm_agent.py` (stand-in endpoint reproduces policy-best, digest equal). Not done: no page opened in a browser, no real endpoint, no document clue or seat row exercised.
