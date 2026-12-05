# Long-running agent evaluation: what exists, what is missing, what to build

Read on 2026-12-05. How each source was checked is marked: **read** (I read the sections cited), **abstract** (abstract page opened), **scout** (a search agent opened the abstract), **snippet** (search result only, treat as unconfirmed).

## The gap

No evaluation found puts one agent in one job seat in a company world where its own earlier work is the input to later work, with counterparties that react, scored on what happened, with the cause of long-run failure separated out. Each piece exists somewhere. The combination does not.

| Piece | Who has it | What they lack |
| --- | --- | --- |
| Same tasks, fresh against continued | No Reset 2611.41417 (read) | Tasks are independent. The paper lists missing cross-task dependencies and unseparated causes as its limits. |
| Memory switched on and off, matched | PAST-Bench 2608.04003 (read) | Personal assistant tasks, fresh sessions, no world that reacts. |
| Dependent task streams | AgentCL 2606.02461, MemoryArena 2602.16313 (abstract) | Web, coding and reasoning tasks. No job seat, no counterparties. |
| One persistent business, scored on outcome | Vending-Bench 2502.15840 and its successors (scout) | One long loop, not a series of tasks. Variance weakly reported. |
| A real job role with a CRM | RevBench (read the code), CRMArena-Pro, TheAgentCompany (scout) | World resets every task. |

## What the evidence says

**Keeping the session does not sink strong models on independent tasks.** No Reset ran up to 40 unchanged tasks in one session. Opus 4.6 and GPT-5.4 stayed within 1.7 and 0.3 points of their fresh baselines. DeepSeek v4 Pro lost 5.9. So a plain "continue the session" test is already done and mostly flat at the top.

**Reliability drops even when the average holds.** Same paper: the share of tasks solved in every run fell in 8 of 9 model and setting pairs. GPT-5.4 on SWE-Bench Pro moved 0.2 points on average and 7.6 on all-run success. Averages hide the effect.

**Agents get lazier and carry assumptions.** Up to 60% fewer output tokens. Scripts reused from earlier tasks with a hard-coded limit succeeded 77.2% against 86.7% for scripts that checked completeness (observational, 1,574 runs).

**More context made it worse.** Raising the window to 1M tokens so sessions kept up to 900K of raw history lowered sequential accuracy for every model (4.3, 7.1 and 15.1 points). Forcing early compaction at 32K also hurt. Full memory is not the best condition. It is one arm.

**Memory helps most where state must be replaced.** PAST-Bench gaps with memory on were +0.17 to +0.20 overall for the models shown, largest on the update tasks (up to +0.36). Run-to-run noise was 0.04 to 0.06, the same size as differences between frameworks.

**Recall tests do not predict task success.** MemoryArena reports agents near the ceiling on LoCoMo do poorly on dependent tasks (abstract, no number confirmed).

**Simulated people distort scores.** Simulated users are too cooperative and inflate agent success above the human baseline (2603.11245, 451 people, 31 simulators, abstract). Changing the model behind the user moves agent success by up to 9 points (2601.17087, abstract). Adding user traits lowers scores 2 to 30% (2510.04491, scout).

**A simulated person can be validated.** 2510.08338 (read) scores the simulator as a share of how well people agree with themselves, and shows a matching distribution can carry no signal (0.91 similarity, 50% of ceiling without a persona). Park et al. 2411.10109 uses the same ceiling idea: 69.4% against 79.5% for people two weeks apart (scout).

**One run proves nothing.** On SWE-Bench Verified a single run moves 2.2 to 6.0 points depending on which run is picked, with spread above 1.5 points at temperature 0 (2602.07150, abstract).

**Judges need checking against people.** PAST-Bench: two humans agreed within 0.25 on 97.9% of samples, judge and humans on 68.8% (n=48).

**A long-horizon claim needs a baseline built from short stages.** 2607.27283 (abstract, position paper) calls the difference the horizon residual and says stages, checkpoints and budgets must be fixed in advance.

## Design decisions I chose

1. **Dependent chains, not a long session of independent tasks.** Reason: the independent version exists and is flat for strong models. The untested part is later work depending on the agent's own earlier output.
2. **Memory policy is the variable, not a fixed condition.** Arms: full raw history, compaction, agent-written notes and files only, none. Reason: the 1M window result.
3. **Three ways to enter each step.** Continued (inherits its own state and memory). Fresh with reference state (a correct history handed over). Fresh with its own state but no conversation memory. Reason: separates damage the agent did to the world from damage done by its context. This is the horizon residual applied to dependent tasks.
4. **Many short chains instead of one long run.** For example many accounts with six to eight dependent steps each. Reason: the chain is the unit that gets resampled, and repeated runs are required.
5. **Planted dependencies that are scored directly.** A promise made early that falls due later. A fact that changes midway and makes earlier notes stale. Reason: update is where memory mattered most, and stale carry-over is the documented failure.
6. **Counterparties: hidden facts stay fixed, wording is generated, and the simulator is validated on people.** A small group of people plays the buyer on the same scenarios. The simulator is scored against how well people agree with each other. Results reported under at least two simulator models. Reason: cooperative simulators inflate scores, and the model behind the user moves them.
7. **Score the world, then the documents.** Deal closed, margin, policy broken, promise kept, read from state. Judge only for what state cannot show, with a human agreement check.
8. **Report all-run success and effort beside the average.** Reason: that is where the persistence effect showed.

Turned down: one very long single run (no variance, one early error decides everything). Fully free LLM counterparties (cannot tell agent skill from simulator mood). Recall questions about past text as the memory measure.

## First run

One account, four dependent steps, built on RevBench's own CRM and message service. Three entry arms, three runs each, two models. Measure: gap between continued and reference-state fresh at steps two to four, and whether the planted promise and the planted stale fact are handled.

It answers one thing: do dependent tasks open a gap for strong models that independent ones did not.

## Not done

- No PDFs read for AgentCL, MemoryArena, CorpGen 2602.14229, Vending-Bench 2. Their task counts and variance are unknown to me.
- No citation search for 2510.08338. No replication or critique surfaced.
- No primary study found comparing LLM buyers with human buyers in negotiation.
- Nothing was run.
