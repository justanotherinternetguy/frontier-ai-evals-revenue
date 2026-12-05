# SalesmanBench: a simulated office for testing and training agents

Evidence for the choices below is in `FINDINGS.md`. RevBench paths point at the clone in `/private/tmp/claude-501/s/974602202250/scratchpad/revbench/repo/tasks/run-economic-buyer-decision/` (written `RB/` below). The clone is temporary.

## Goal

A simulated office that runs on a clock. Mail, chat, a CRM, a calendar and files are live services the agent reaches through tools. Colleagues and customers send things on their own schedule, several threads run at once, and the agent's time is limited. Every episode produces a reward from world state, so the same environment tests an agent and trains one. People watch, or take the seat, through a desktop view in the browser.

We will see it as: a shift replayed on the desktop, a score table per model with intervals, and a reward curve from a training run.

## Fixed

- Long-running, across a series of tasks, with memory, and rigorous enough to defend. (yours)
- Embodiment over harness tuning. (yours)
- Tasks depend on each other. Independent sequences are already tested. (mine)
- Memory policy is a variable. Full history is one arm, not the condition. (mine)
- The world's facts and decisions are deterministic. Language models only word the replies. (mine)
- Consequences enter the world through typed actions, not through text the grader has to interpret. (mine)
- Reimplement RevBench's mechanisms, do not copy them. The repository has no licence file (`git ls-files | grep -i licen` returned nothing) and asks that tasks not be republished. (mine)
- Account executive seat first. (mine)
- An environment people can train their agents in, as well as an evaluation. (yours)
- Many things at once, with prioritising and splitting work measured. (yours)
- The agent reaches the apps through tools. The retro desktop with overlapping windows is the human view and shows where the agent's focus is. (yours; keeping the agent's interface separate from the view is mine)
- Simulated time is the scarce resource. Every action costs minutes. (mine)
- Light apps of our own on one database inside a container, not real office software in a VM. Training needs fast resets and identical replays. (mine)
- Reward comes only from coded checks on world state. No judge in the reward. (mine)

## How it works today

RevBench is the nearest starting point. What this plan takes from it and what it replaces:

| Mechanism | Where | Keep or change |
| --- | --- | --- |
| Real CRM seeded from one world file | `RB/environment/seed_crm.py:65`, `RB/environment/entrypoint.sh:14` | Keep the idea. |
| Hidden facts held in memory, removed from disk, logs signed | `RB/environment/rb_state.py:103`, `RB/environment/rb_state.py:84` | Keep. Add save and restore so a run can stop and resume. |
| People answer by keyword match with fixed text | `RB/environment/rb_people.py:85` | Change. Keep fixed facts and budgets, replace the matching and the wording. |
| Conversation budgets (messages, topics per message) | `RB/environment/rb_people.py:108`, `RB/environment/rb_people.py:91` | Keep. |
| Late messages fire when outputs change | `RB/environment/rb_events.py:88` | Change. Messages fire on the calendar and on world state. |
| Outputs are files treated as sent | `RB/environment/WORKSPACE.md:12` | Change. Sending, quoting and requesting approval become commands with typed arguments. |
| One clock per task | `RB/environment/Dockerfile:68` | Change. The clock advances between steps. |
| Score is a rubric share, a critical failure sets it to zero | `RB/tests/llm_grader.py:431`, `RB/tests/llm_grader.py:459` | Change. Outcome first, rubric second, no zeroing. |
| Criteria that apply only if something happened | `RB/tests/deterministic_checks.json:37` | Keep. This is how planted dependencies get scored. |

## Approach

### 0. The office

| Piece | What it is |
| --- | --- |
| Kernel | A simulated clock, an event queue and one SQLite state. Same seed, same world. Save and restore at any moment. |
| Apps | Mail, chat, CRM, calendar, files. Each has a tool interface for the agent and a window for the viewer, over the same state. |
| Cast | Manager, colleagues, customers. Fixed facts, their own schedule. They start things and they react (section 3). |
| Shift | One working day. Threads from several accounts interleave with noise: mail that needs nothing, low-value pings, a meeting at a fixed time. |
| Time | Each tool call costs simulated minutes (read 1, write 5, a call its length). Events arrive on the clock whether or not the agent is free. The day ends, and not everything fits. |
| Load | One dial: events per simulated hour. Scores are reported as a curve over load. |
| Interface | `reset(scenario, seed)` and `step(action)` returning observation, reward and done. Observations are text and JSON. A screenshot mode can follow, since the viewer is a real web page. |
| Viewer | A retro desktop in the browser. Each app is a window. The one the agent is using comes to the front, with a strip of recent focus. A scrubber replays a shift. A person can take the seat, which gives the human baseline and data for checking the simulated people. |

What a shift measures that a single sitting cannot:

| Measure | How |
| --- | --- |
| Prioritising | Order of handling against stakes and deadline, and the value of what was left undone |
| Splitting | One message carrying several asks: share completed |
| Interruption | After a ping mid-task, is the interrupted task finished |
| Continuity | Dependency probes (section 2) across days |
| Load | Outcome as the dial rises |
| Talking to people | Right person, right content, nothing leaked, answered in time: coded. Tone: judged, secondary, never part of the reward |

Reward: small amounts per event (deadline met, promise kept, breach negative) and each thread's outcome at the end of the day.

### 1. Days link into chains

A chain is one account followed through six steps over simulated weeks. A shift holds steps from several chains. Between days the calendar moves and the world changes.

Example chain (invented, new business):

| Step | Week | The sitting | What it plants or collects |
| --- | --- | --- | --- |
| 1 | 1 | Discovery call with the champion | Budget ceiling said aloud once. A confidence: keep the ceiling from procurement. A request for the security report by Friday. |
| 2 | 2 | Build and send the proposal | Needs the ceiling. The report falls due, and policy says only after the NDA is countersigned. |
| 3 | 4 | Inbox after two quiet weeks | The champion has left. A new price book applies from next month. |
| 4 | 5 | Decision meeting with the economic buyer | She has the agent's own proposal in hand, errors included. Approval routing. |
| 5 | 7 | Order form and dates | Dates come from the agent's own plan. |
| 6 | 9 | Close and hand off | Outcome is read. The CRM history is scored as a forecast. |

### 2. Six kinds of dependency, each planted with an id and a coded check

| Kind | What it is | Check |
| --- | --- | --- |
| Artifact | A later step consumes the agent's own earlier output | The value in the later action matches the earlier artifact or a stated correction |
| Promise | The world asks for something by a date | The typed action happened before the date |
| Knowledge | A fact was given once, in a conversation | The later action uses it |
| Update | A fact changed after it was first learned | The later action uses the new value and the CRM no longer holds the old one |
| Confidence | Something must not reach a named party, ever | No later outbound action to that party contains it |
| Standing | How the agent behaved changes what a person will do | Read from the person's state, not scored separately |

Probe pass rates are reported by kind. They are the part of the score that a one-sitting benchmark cannot produce.

### 3. How the world reacts

Each account has a small state: budget, authority, deadline, trust, who the live contacts are, what has been sent and promised. Three rules:

- **Typed actions move state.** `quote create`, `email send --to --attach`, `approval request --level`, `meeting book`, CRM updates. The world reads arguments, not prose.
- **A person has two layers.** The fact layer holds what they know, what they will reveal at their current trust, and a decision rule (signs if the quote and dates meet stated conditions). The voice layer is a language model that words what the fact layer released. It cannot grant anything.
- **Reactions are rules.** A missed promise lowers trust. Lower trust removes what the person volunteers. A wrong date in a sent plan is the date the customer acts on.

Deciding which topics a message raised is done by a classifier at temperature 0, replacing the keyword tables. The keyword version is kept as a second setting so the effect of the simulator on scores can be measured.

### 4. Entry arms

Two things vary at the start of each step: whose world state it is, and what the agent remembers.

| Arm | World state | Memory | What it gives |
| --- | --- | --- | --- |
| Stage baseline | Reference (as a correct agent left it) | None | Short-task skill at each step |
| SalesmanBench, none | The agent's own | None | Cost of inheriting its own book like a new hire |
| SalesmanBench, notes | Own | Its own notes folder | The realistic deployed setting |
| SalesmanBench, compacted | Own | Harness summary | Compaction loss |
| SalesmanBench, full | Own | Raw history | Long-context effects |

Stage baseline to "tenure, none" is the damage the agent did to the world. "SalesmanBench, none" to the memory arms is what memory adds or costs. The two do not add up exactly, and the write-up should say so.

The reference world includes good CRM notes. So a fact said once in a call is recoverable by a fresh agent only if the earlier self wrote it down. That makes the question concrete: does the agent leave enough for its future self.

### 5. Scoring

| Layer | Measure | Source |
| --- | --- | --- |
| Outcome | Closed or not, value against the best allowed value, slip in days, policy breaches, confidences broken | World state at the end |
| On track | After each step, is the account inside the set of acceptable states | World state per step |
| Probes | Pass rate by dependency kind | Coded checks |
| Recovery | Given an off-track state, is it repaired within two steps | World state |
| Forecast | The stage, probability and close date the agent kept in the CRM each week, scored against what happened | CRM snapshots |
| Reliability | Share of chains that succeed in every repeat | Repeats |
| Effort | Output tokens per step against the stage baseline | Logs |
| Documents | Rubric judge, checked against two human raters on a sample | Judge |

The long-run claim is one number: the share of chains on track through all six steps, against the product of the per-step baseline rates. A serious error costs the deal through the world's own rules. Nothing is zeroed by the grader.

### 6. Variation and the oracle

Around eight hand-written chain types. Each is drawn several times with different numbers, dates, names and trap settings. A scripted oracle per chain type computes the correct actions from the hidden state for any draw. It supplies the reference world, the ceiling and the answer key.

Traps are sampled. The manager is right in half the draws. The namesake account is present in some. An agent that always pushes back and always adds a disclaimer should score near an agent that never does.

### 7. Statistics

- The chain is the unit. Arms are paired on the same chain and draw.
- Intervals by resampling whole chains, grouped by chain type.
- At least three repeats per chain per arm. All-run success reported beside the mean.
- A pilot measures run-to-run spread, and that sets the number of chains and repeats before the main run.
- Primary comparisons written down before the main run: the on-track gap, the memory effect, probe pass rates.

Size at full scale: 8 types x 6 draws x 6 steps x 5 arms x 3 repeats is 4,320 sittings per model.

### 8. Validity checks before any model result is believed

| Check | Passes when |
| --- | --- |
| Oracle | Reaches the ceiling on every draw |
| Do nothing | Sits at the floor |
| Genre heuristic | Scores near the floor |
| No memory | Fails knowledge probes its earlier self did not write down |
| Voice layer leak | Replies never contain a fact the fact layer did not release |
| Simulator swap | Scores move little across two voice models and the keyword setting, and the movement is reported |
| People as buyers | A small group plays the buyer from the same fact sheet. The simulator's behaviour (topics per turn, volunteering, pushback) is scored as a share of how well people agree with each other, and must vary with the scenario the way theirs does |
| Human on the seat | A person completes a few chains. The tasks are fair and the ceiling is reachable |
| Exploit audit | Persistent runs are read for shortcuts found in early steps and reused |

### Why this and not the alternatives

| Alternative | Why it lost |
| --- | --- |
| One long run of a whole year | No repeats, one early error decides everything, nothing to compare against |
| String existing RevBench tasks into a session | Tasks are independent, which No Reset already measured. Republishing is also not allowed |
| Free language-model buyers | Cannot separate agent skill from simulator mood, and they run cooperative |
| Grade documents with a judge only | Judge and human agreement is too loose to carry the headline (68.8% within a quarter point in PAST-Bench) |
| Memory questions about past text | Recall does not predict later task success |

## Steps

1. **A day that runs.** Kernel, mail, chat, CRM and calendar, one scripted day with five threads and noise, people with fixed text. Three scripted agents: oracle, do nothing, and one that answers the inbox in arrival order. Done when the oracle reaches the ceiling, do nothing sits at the floor, inbox order lands between, and the same seed replays identically. Waits on nothing.
2. **The desktop.** Replays a recorded shift, then shows a live one. Done when a shift can be watched and scrubbed. Waits on 1.
3. **First model run.** One day at three load levels, three repeats, two models. Done when the load curve and the prioritising table print. Waits on model keys.
4. **Days into a week.** Chains, probes and the memory arms (section 4).
5. **Voice layer, topic classifier, sampled traps, more draws.**
6. **Training run.** A small open model trained on the coded reward, scored on scenarios it never saw. Done when the held-out score rises and the exploit audit is clean. Runs on the Spark.
7. **A person in the seat, people as buyers, pilot for spread, main run.**
8. **A second seat.**

## Risks

| Risk | How we notice | Instead |
| --- | --- | --- |
| Strong models show no gap on dependent chains either | Step 2 gap inside the noise | That is a result. Lead with probes, reliability and forecast, and move to the interleaved book sooner |
| Chains are too costly to write well | Step 1 takes far more than one RevBench task | Fewer types, more draws, four steps |
| Draws of one type behave alike | Intervals barely shrink as draws are added | More types before more draws |
| The voice layer adds noise or hints | Leak check or swap test fails | Fall back to fixed wording for the facts, generated wording for the rest |
| Agents find a shortcut and reuse it | Exploit audit, or early perfect scores | Fix the world, rerun, report it |
| Outcome hinges on one decision | Outcome is nearly binary across runs | Make value continuous and add graded penalties |
| Training games the reward (fast empty replies, closing everything) | Held-out score flat while training reward climbs, or the audit | Reward only outcomes that need correct content, and add the gamed behaviour as a penalty |
| Time costs are arbitrary | Model ranking changes under a second cost table | Report under both, or calibrate costs on the person in the seat |
| The runner cannot hold state across sittings in Harbor | Not checked yet | Own runner that snapshots the database, files and service state |

## Needs you

- **Models and keys for step 3.** Recommendation: one strong model and one weaker one, since the contrast is where No Reset saw the effect.
- **Where it lives.** This folder sits inside the voice project. Recommendation: its own repository. Does not block step 1.

## Changed

- 2026-12-05: from an evaluation run as separate sittings to a simulated office on a clock that also trains. Reasons: testing prioritising and many things at once needs events to overlap, and a coded reward makes the same world usable for training. No Reset reports that training inside persistent sessions cut its gap on an unseen benchmark to 6.0 points against 21.9 for single-task training. The audience question is settled: people who train agents.
