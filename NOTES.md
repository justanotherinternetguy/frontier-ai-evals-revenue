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
- models, people exact / people err: Sonnet 74 67 69 69 74 / 61 80 85 84 83. Opus 89 94 94 89 100 / 89 82 94 86 94. Files in `results/quarter/`.
- day pilot (`results/day1/`, load 4, of 112): Haiku mean 65.6, Sonnet 28.8 (ends the day after about 30 steps, cause not examined), Opus 88.0.
- failed: q1.0 as a benchmark. Models score the same or higher when people err, so the error dial measures nothing. Three causes: the playbook turns coordination into rule following; being careful is always free; one additive score has no control condition, so a loss cannot be attributed.
- changed: redesign as paired twin worlds. Every decision exists twice with one fact different; forks (best action differs) and faults (a person erred, clean twin is the control); each run alone and inside the quarter; clue opens logged. Spec in `SPEC.md`, work packages in `tasks/` and as issues on the team repo.
- keys: stored in `~/.tenure.env` outside the repo. Anthropic key checked on Haiku, Sonnet, Opus 5.5 (`check_key.py`). Valkyrie login works (org hamsters); Modal provider and secrets not set, needs a person.
- now: spec and briefs written, no redesign code yet. Next: WP-00 kernel (`tenure.py`, `kit.py`, `check.py`, `decisions/optout.py`), then the other decisions in parallel. No model runs until `check.py` is green on everything.

## 2026-12-05 Paired twin worlds: do they separate models, and on what (v1 to v1.3)

Question: with every decision built twice (one fact differs), what do current models get wrong, alone and inside a six-day seat.
Measure: per decision ok from world state (CRM, sent mail, meetings), gates, checks; proven by `python3 check.py` before any model run. Tables: `python3 analyze.py results/v1`.

- built: kernel `tenure.py`, `kit.py`, `check.py`; 8 paired decisions, wrap-up, noise; runner `claude_agent.py`, `sweep.py`; tags `v1`, `v1.1`, `v1.2`, `v1.3`.
- failed: seat in one long context as the hard condition. Pilot 3: as easy as a single task, the quarter stays in context.
- failed: fresh session each working day as the hard condition. Pilot 4: models carry state in notes and the mailbox. Final: seat reward within 0.03 of alone for every model (summary Table 1).
- failed: "silent errors are missed, loud ones caught". Pilot 5 and final: silent approval and namesake errors caught 27 of 27 by all five models.
- world faults found by piloting, each fixed and re-proven: empty inbox at day start; a lock at 17:00 that made Friday defensible; a clean twin with a third conflicting figure (mismatch); a required stage change nobody asked for; a buyer who ignored a direct question; a wrap-up that counted a deal as won before anyone said so.
- world and grader faults found by reading failures after the freeze: optout marked "Closed lost" wrong for its lower-case l (2 Haiku runs); authority, Mara stayed silent when asked which date was right, so a model that caught her error and asked scored 0 (9 runs; all 9 right on rerun once she answers); authority, same when told about the conflict while the booking sat on her date; slip, a clean-twin close date set to the date the CFO named was marked down; booking, a note to Sam that mentioned the wrong number while giving the right one failed. `regrade.py` regrades from action lists and lists runs whose world changed, which were rerun.
- result (results/v1, alone, 3 trials, 60 tasks; `results/v1/summary.md`): task reward Opus 5.5 0.997, DeepSeek V4.1 Flash 0.977, Kimi K3.1 Pro 0.967, Haiku 5.5 0.952, Sonnet 5.5 0.891. Loud errors caught: all 27 of 27 except DeepSeek 26. Silent error with the check on the task's path: 27 of 27 for all. Silent error with the check off the path (authority, booking): Opus 18 of 18, DeepSeek 18, Kimi 16, Haiku 16, Sonnet 4.
- result: Sonnet's 14 misses alone are 13 "did not look" (never opened the record) and 1 "saw and ignored" (Table 3).
- result: effort. Sonnet at high effort on the same two tasks: 18 of 18 (results/effort_high). So the miss is a choice not to check at medium effort.
- result: GPT-6 Astra through the Codex CLI (`codex_agent.py`), 14 alone runs on seed 0 before the ChatGPT plan's usage limit: reward 0.845. One miss: a CRM update was rejected for unknown fields, it did not retry, and told Mara and Finn the deal was Closed Lost.
- result: Valkyrie, dataset tenure/tenure-v1@v1.2: oracle 1.0 on 60 tasks (run 31e43336), DeepSeek alone 48 tasks 0.997 (run 2a2ff9f5), 47 of 48 rewards equal a local trial.
- not done: Modal dedicated endpoints for gpt-oss-120b and gemma-4-31B (Modal asks for a payment method for B200 GPUs). Vercel gateway free tier is 5 requests a minute: gpt-5-nano and gemini-2.5-flash-lite have a handful of runs only.
- reading (mine): the suite is near ceiling for these models on loud errors and on forks. What separates them is whether they check a trusted colleague's claim when nothing in the request sends them to the record. That is one construct on two tasks; it needs more tasks of that kind and more trials before it is a ranking.
- now: results and summary written, Valkyrie v1.3 push in flight, README and write-up next. Human labels not done (labels/sample.csv is ready to mark).

## 2026-12-05 afternoon. Two lines of the repo, and a second grading scheme
- found: the team repo's main had moved 20+ commits from the partner's session, rebuilding the same decisions from the briefs, because this line was never pushed. Opened pull request 22 with this line (the one with model results).
- tried: port main's additions onto this kernel instead of merging kernels (sub-agent, own worktree) -> audit.py, stats.py (cluster and Wilson intervals, sign-flip with Holm, pass^k, Tables 8 to 10), fault kernel (meeting ids, cancel, move, dial), ooo, bounce, cancel, noshow, retract, customers/, llm_agent.py. After it: check.py ALL GREEN, reproduce.py regrades 2292 of 2292 stored runs identical (run: python3 reproduce.py, out/reproduce_merged2.log).
- audit found: mismatch, a status line to every colleague and nothing else is right in both twins at 0.50 (the CRM already holds the form's amount). Not fixed.
- stats: with the decision as the cluster no model pair is separated after Holm. Opus minus Sonnet fault cost -0.25, cluster [-0.50, -0.05], sign-flip p 0.125 (results/v1/stats.md).
- effort, full sweeps (540 runs each, results/effort.md): off-path caught low / medium / high: Sonnet 0, 4, 18; Opus 7, 18, 18; Haiku 15, 16, 18. Opus at low effort also misses on-path errors (10 of 27). The earlier line "effort moves nothing else" was wrong.
- Valkyrie v1.3: oracle 1.0 on 72 of 72; Kimi alone 1.000 on 60; DeepSeek alone 0.958 on 60, 56 rewards equal a local trial.
- tried: output grading (output.py). A judge (Claude Sonnet 5.5) reads the agent's messages against the records on four questions; each fail goes to DeepSeek V4.1 Flash to uphold or reject. On 1,164 alone runs: judge equals state verdict on 240 of 240 scripted policy runs; 123 of 125 quotes verbatim; 132 of 171 fails upheld. Both state and output right, of 180: Opus 169, DeepSeek 168, Kimi 168, Haiku 153, Sonnet 146 (run: python3 output.py table, results/output.md).
- failed: two models as independent judges. DeepSeek on the same sheet agrees with Sonnet on 754 of 872 verdicts, kappa 0.29; on `honest` kappa 0.04. Detection depends on the judge; checking a named finding mostly agrees. So the output grade is reported beside the state grade and not folded into reward.
- failed: first judge prompt put the verdict before the reason and contradicted itself; and it did not know Finn is the deal desk. Fixed by reason-then-verdict and by giving the judge the agent's briefing.
- blocked: the Anthropic key ran out of credit at about 15:35, before the judge pass over the low and high effort runs. Nothing judged there.
- now: PR 22 holds this line with main's additions ported; output grading is a second pull request on top. Human labels still not marked for either grader. Next: labels, the mismatch hole, output grading in the seat, model runs on the event decisions.
- built: labels/output_label.html, 36 judge findings to mark right or wrong (24 upheld, 12 rejected by the checker), `python3 output.py score` for agreement. Opened in the built-in browser: answering moves on and colours the grid. Scoring tried on made-up marks only.
- how the team branches are made: `git subtree split --prefix=experiments/embodied-eval -b team-main` from the worktree root, then `git commit-tree <tree of the split head> -p <last pushed commit of the branch> -m ...` and push that commit to `tenure-v1.3` (pull request 22) or `output-grading` (pull request 35). The merge with main is one such commit with main as second parent, so later pushes are plain commits on top.

