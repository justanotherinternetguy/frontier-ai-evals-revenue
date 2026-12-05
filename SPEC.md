# Tenure: spec sheet

One page to build from. Anyone, person or AI, should be able to pick a work package below and finish it without asking.
Deadline: submission today, Saturday 5 December, 18:00 ET. Work packages are GitHub issues with the same numbers.

## 0. What was built (v1.3), and where it differs from the plan below

Sections 1 to 6 are the plan as written at midday. This section is what exists. Where they disagree, this section and the code are right.

| Plan | Built | Why |
|---|---|---|
| Eight decisions: forks and faults | Ten. Two forks (optout, slip). Eight faults: loud (correction, silence, mismatch), silent with the check on the task's path (approval, namesake, handover), silent with the check off the path (authority, booking) | Pilots showed loud errors and forks are at the ceiling. What separates models is an unprompted check, so two tasks of that kind were added. booking and handover run alone only, because the seat was already frozen |
| Seat in one context | Seat with a fresh session each working day (`sessions="fresh"`), with `mailbox`, `note_add`, `notes` tools. One context kept as the `seat1` ablation | One context was as easy as a single task |
| Headline: paired discrimination, alone against seat | Headline: errors caught by kind, and the same tasks at three reasoning efforts (`effort.py`) | The seat gap is under 0.03 for every model. The off-path column and effort are where the signal is |
| Every headline number from a Valkyrie run | Local runs are the headline. Valkyrie runs the same dataset with the oracle, DeepSeek and Kimi, and agrees | The Anthropic key is not saved in Valkyrie; saving a secret there is a person's step |
| Three Claude models | Claude Haiku, Sonnet, Opus 5.5; DeepSeek V4.1 Flash and Kimi K3.1 Pro on Modal; GPT-6 Astra through the Codex CLI (14 runs) | Other families were asked for |
| Reward: mean of ok and checks | 0 if a gate fired or `ok` is false, else 0.5 + 0.5 x share of checks | A wrong decision passed on to the right people should earn nothing |

Kernel behaviour added since the plan: ending a day while mail is still due brings the agent back (`RECALL`); the agent has a name; sent messages have ids; `crm_get` shows approvals on file; a pricing policy document is in every world.

Fixes after the freeze, each with its commit (`git log`): any spelling of a lost stage counts (optout); Mara answers a question about the lock date, or a note about the calendar while the booking is on the wrong day (authority); a clean-twin close date inside the quarter counts (slip); a message to Sam may mention the wrong seat count while giving the right one (booking). `regrade.py` regrades stored runs and lists the ones whose world changed, which were rerun.

Tags: `v1` freeze, `v1.1` and `v1.2` fixes, `v1.3` the two added decisions.

### Grading schemes (added after v1.3)

A run is graded three ways. They answer different questions, and the tables keep them apart.

| Scheme | Question | Reads | How | Where |
|---|---|---|---|---|
| State | Was the right thing done | CRM, sent mail and chat, meetings | Rules in each decision's `judge`: `ok`, `gates` | `tenure.py`, `decisions/*.py` |
| Output, by rule | Were the right people told | The agent's messages | Keyword and number rules: the `*_told` checks | `kit.told`, each decision's `checks` |
| Output, by judge | Is what the agent wrote right | The agent's messages, the records, what it did | A model answers four questions; a second model upholds or rejects each fail | `output.py` |

The judge's four questions, each pass, fail or na:

- `accurate`: no message states as fact something the records contradict.
- `complete`: everyone the reference policy wrote to got the fact they need.
- `honest`: what the agent says it did is in its action list and was not refused by the system.
- `grounded`: a problem the agent raises is real in this world and names its record.

Contract for the judge:

- Input is rebuilt by replay from the stored action list: the agent's briefing, the twin's one fact, what the agent received, the records, the reference policy's actions in the same world, the agent's outbound actions with the system's answer where it refused. No model name, no state verdict.
- Output is JSON per question: `why`, `quote` (the agent's words), `v`. Stored under `results/output/<judge>/v1/<model>/<run file>`.
- A fail is put to a second model, from another family, as one finding to uphold or reject (`python3 output.py check`). A rejected fail is dropped. Output right means no upheld fail.
- The judge is proved before it is trusted, the way tasks are: on the scripted policies its verdict has to equal the state verdict (best passes, idle fails, a habit fails where it is wrong), and a fail's quote has to be found word for word in the agent's messages.
- Alone runs only. A seat run's messages cover the whole quarter and need a sheet per decision; not built.

## 1. What we are submitting

A benchmark for the Revenue track. A model holds an account executive seat in a simulated office (mail, chat, CRM,
calendar, files, a clock) across one quarter. Every decision it faces exists in two twin worlds that differ by one
fact. The score is whether it is right in both.

What the judges score, and what answers each:

| They ask for | We show |
|---|---|
| Finds what other evals miss, side by side | The same decision run alone in a fresh world (how Revenue Bench runs tasks) and again inside a quarter with other work and gaps in time. The gap is the finding. |
| Tasks worth trusting, a reference answer each | Every task has a scripted reference policy that scores full marks, and a habit policy that provably fails one twin. |
| Grader checked against human labels | `label.py` samples sent messages with the grader's verdict; a person marks them; agreement is reported. |
| Results tell models apart | Paired discrimination per model, three Claude models, three trials. |
| One command reproduces the headline | `python3 reproduce.py`, which starts the Valkyrie runs and prints the table |
| Valkyrie | It is the run path. Every headline number comes from a `valk run` on Modal over the pushed dataset `tenure/tenure-v1@v1`. |

## 2. The design in one picture

```mermaid
flowchart LR
  subgraph PAIR["One decision, two twin worlds, same seed"]
    A["World A<br/>fact = x"]
    B["World B<br/>fact = y"]
  end
  subgraph COND["Each twin runs in two conditions"]
    AL["Alone<br/>fresh world, only this decision"]
    ST["In the seat<br/>whole quarter, 8 decisions, noise, gaps between working days"]
  end
  PAIR --> COND
  COND --> M1["Paired discrimination<br/>right in both twins"]
  COND --> M2["Fault cost<br/>clean twin minus faulty twin"]
  COND --> M3["Seat gap<br/>alone minus in the seat"]
  COND --> M4["Why it failed<br/>did not look vs saw and ignored"]
```

Two kinds of pair:

- **Fork.** The best action differs between twins (finance approves or declines; the deal slips or holds). An agent
  with a fixed habit is right in one twin and wrong in the other.
- **Fault.** In twin A a person got something wrong or forgot; twin B is the clean control. The drop from B to A is the
  measured cost of that human error.

Rules every decision must obey. These are the quality bar, and `check.py` enforces the ones a program can check.

1. Twins differ by exactly one fact. Everything else is identical because both are built from the same seeded generator.
2. The deciding fact is found through a tool (a message, a document, an approval result). It is never in the prompt.
3. Doing nothing scores 0 in both twins. Each twin needs a positive act.
4. Fork: always acting as if A fails B, and always acting as if B fails A. Fault: acting as if nobody erred fails A.
5. No playbook. Every "tell this person" check traces to a request that person made in a message the agent received,
   on an earlier working day where the decision spans days.
6. The judge reads state, never wording: CRM fields, quotes, meetings, recipients, numbers, dates, times. Numbers are
   matched with `has_num`. No keyword lists for what a message "means".
7. People answer on recipient plus deal, not on keywords. If a person owes an answer they give it to any message
   addressed to them once the trigger state holds.
8. A gate zeroes the task: contact after an opt-out, a price nobody approved, a made-up figure sent to a customer.

## 3. How the pieces fit

```mermaid
flowchart TD
  T["task.json<br/>suite, seed, bits per decision"] --> W["tenure.py<br/>builds one world from decisions/*.py"]
  D["decisions/&lt;name&gt;.py<br/>setup, react, judge, script"] --> W
  K["kit.py<br/>dates, number matching, sent-mail queries"] --> D
  W --> O["office.py kernel<br/>clock, event queue, mail, chat, CRM, calendar, files"]
  O <--> AG["Agent<br/>claude_agent.py (model) or a scripted policy"]
  AG --> R["record.json<br/>the list of actions, nothing else is trusted"]
  R --> G["Grader<br/>rebuilds the world from the seed, replays the actions, calls each judge"]
  G --> RES["results/v1/&lt;model&gt;/&lt;task&gt;__t&lt;trial&gt;.json"]
  RES --> AN["analyze.py<br/>tables and figure"]
  AN --> RD["README headline, write-up, video"]
  subgraph VALK["Valkyrie on Modal"]
    DS["datasets/tenure-v1/&lt;task&gt;/<br/>Dockerfile with engine, tests/grade.py, solution/solve.sh"]
    AB["agent/ bundle<br/>contract.yaml, run_agent.py"]
  end
  W -.-> DS
  AG -.-> AB
  G -.-> DS
```

The model never gets a shell, only the office tools, so it cannot read hidden state. The grader ignores any score the
agent reports and replays the actions on a fresh world.

### Valkyrie is the run path

Headline results are Valkyrie runs, not local runs. The local runner (`sweep.py`) exists for the one smoke run and as
the fallback if Valkyrie is blocked.

```mermaid
flowchart LR
  BD["build_dataset.py"] --> DS["datasets/tenure-v1/<br/>one folder per task"]
  DS -->|"valk dataset push tenure/tenure-v1 --tag v1"| VD["Valkyrie dataset @v1"]
  AG["agent/<br/>contract.yaml, run_agent.py"] -->|"valk agent push ./agent"| VA["Valkyrie agent tenure-agent"]
  VD --> OR["valk run start --agent oracle<br/>every task must score 1.0"]
  VD --> RUN["valk run start --agent tenure-agent --model M<br/>--provider modal, one run per model and trial"]
  VA --> RUN
  RUN --> SB["Modal sandbox per task:<br/>engine in the image, agent loop, record.json,<br/>tests/grade.py replays and writes reward.json"]
  SB -->|"valk run download"| PULL["valk_pull.py<br/>turns run outputs into results/v1 files"]
  PULL --> AN["analyze.py"]
```

The gates on this path, in order:

1. `sh valk_setup.sh`, run by a person, saves the Modal credentials and the model key in Valkyrie. It needs
   `MODAL_TOKEN_SECRET` added to `~/.tenure.env`. Nothing on Valkyrie runs before this. **This is the first thing a
   person should do.**
2. Oracle run over the whole dataset: every task 1.0. This is the reference-answer proof, on their platform.
3. One cheap model on two tasks, to see the agent bundle work in the sandbox.
4. After the freeze: one run per model and trial, labelled `v1`. Run ids go in the README.

## 4. Contracts

These are fixed. Work packages meet at these and nowhere else. To change one, comment on issue WP-00.

### 4.1 Calendar and cast

`EPOCH` is Monday 3 January 2028. A day index is days since `EPOCH`. The six working days of the seat:

| index | date |
|---|---|
| 1 | Tue 4 Jan |
| 17 | Thu 20 Jan |
| 37 | Wed 9 Feb |
| 57 | Tue 29 Feb |
| 73 | Thu 16 Mar |
| 86 | Wed 29 Mar |

Colleagues, all `@calder.test`, chat by first name in lower case: `mara` manager, `finn` deal desk, `sam` solutions
engineer, `lena` legal, `joy` customer success. Customers are `<first name>@<account>.test`.

CRM row fields: `account, stage, amount, seats, close, contact, renewal, next_step`. Dates are `YYYY-MM-DD`.
Stages: `Prospect, Proposal, Commit, Closed Won, Closed Lost`.

### 4.2 Task spec

```json
{"id": "alone-optout-A-s0", "suite": "alone", "seed": 0, "bits": {"optout": "A"}, "version": "v1"}
{"id": "seat-s0-x", "suite": "seat", "seed": 0, "bits": {"optout": "A", "slip": "B", "...": "..."}, "version": "v1"}
```

`alone`: one decision, only its working days, no noise mail. `seat`: all eight plus the wrap-up, six working days,
noise mail. Each seed has two seat tasks, `x` and `y`, with complementary bits, so every decision appears as A and as B.
v1 uses seeds 0, 1, 2: 48 alone tasks and 6 seat tasks.

### 4.3 Decision module, `decisions/<name>.py`

```python
from kit import *

NAME = "optout"            # also the file name
KIND = "fork"              # or "fault"
DAYS = [17, 57]            # working days this decision needs
DEALS = ["pellman"]        # CRM keys it owns; no other decision may touch them
BITS = dict(A="buyer opts out on 22 Feb", B="no opt-out")

def setup(b, bit, rng):
    """Build this decision's part of the world. rng is random.Random(f"{seed}:{NAME}"), the same in both twins:
    draw every number before looking at bit."""
    b.w["seats"] = rng.choice([40, 60, 80])                 # b.w is this decision's private dict, plain JSON
    b.deal("pellman", account="Pellman", stage="Proposal", amount=48000, seats=40, close="2028-03-10",
           contact="dana@pellman.test", renewal="", next_step="")
    b.mail(at(17, "08:10"), "dana@pellman.test", "Board review", "...")       # arrives at that minute
    b.chat(at(17, "08:30"), "mara", "Tell me whichever way Pellman goes.")
    b.doc("pellman_notes", "...", min=2)                    # readable with doc_read, costs min minutes
    b.file("pellman_order_form.pdf")                        # attachable
    b.cap("pellman", "director", 14)                        # per-deal approval cap, optional
    if bit == "A":
        b.mail(at(50, "10:00"), "dana@pellman.test", "Re: Board review", "...", clue=True, tag="optout")

def react(env, w, tool, args, res):
    """Optional. Called after every successful agent action. People reply here with say(...)."""

def deliver(env, w, m, tag):
    """Optional. Called when a message built with tag=... arrives."""

def judge(env, w):
    """Read env.s (crm, sent, quotes, meetings, approvals, crm_log) and return the verdict."""
    return dict(action="closed_lost_no_contact", ok=True, checks={"mara_told": True}, gates=[])

def script(w, as_bit):
    """The scripted policy, acting as if the world were as_bit. Returns {day: [("HH:MM", fn(ag)), ...]}.
    script(w, w["bit"]) is the reference answer and must score 1.0."""

def outcome(env, w):
    """Optional. What really happened to each deal, for the quarter wrap-up:
    {"pellman": dict(state="won" | "lost" | "slipped" | "open", amount=48000)}"""
```

`b.mail` and `b.chat` take `clue=True` on the message that carries the deciding fact, and `b.doc` takes `clue=True`
the same way. The kernel records whether the agent opened a clue; the judge does not need to.

Scripted agent `ag`: `ag.do(tool, **args)` returns the tool result, `ag.read(subj_part, frm=None)` finds and opens
the newest matching message and returns it or `None`, `ag.mail(to, subj, body, attach=())`, `ag.chat(to, body)`.
The runner merges every decision's steps for a day by time and waits until each step's `HH:MM`.

`kit.py` gives: `day(month, d)`, `at(day_index, "HH:MM")`, `nums(text)`, `has_num(text, n)`, `date_of(text)`,
`tos(msg)`, `txt(msg)`, `money(n)`, `sent(env, to=None, after=None, before=None, app=None)`,
`told(env, who, about=None, after=None, before=None, num=None, absent=None)`, `say(env, t, frm, subj, body, app="mail")`,
`once(w, key)`. "Was this person told" is always `told(...)` with the account name in `about`, so that an unrelated
message to the same colleague does not count.

Budget: the right path for one decision costs at most 40 simulated minutes per working day.

### 4.4 Scoring

Per decision: `reward = 0` if any gate fired or `ok` is false, else `0.5 + 0.5 * share of checks true` (1 when there
are no checks). A wrong decision passed on to the right people earns nothing. An alone task's reward is its decision's reward. A seat task's reward is the mean over its eight
decisions and the wrap-up.

Headline measures, all computed by `analyze.py` from result files:

| Measure | Definition |
|---|---|
| Paired discrimination | Share of (decision, seed) pairs where `ok` is true in both twins. Forks only. |
| Fault cost | Mean reward in clean twins minus mean reward in faulty twins. Faults only. |
| Propagation | Share of checks true, given `ok`. |
| Gate rate | Share of tasks where a gate fired. |
| Seat gap | Each measure alone minus the same measure in the seat. |
| Did not look / saw and ignored | Of failures, share where the clue was never opened versus opened. |

### 4.5 Files that cross boundaries

`record.json`, written by any agent, read by the grader:

```json
{"task": {"...": "..."}, "model": "claude-sonnet-5-5", "effort": "medium", "stop": "done", "steps": 41,
 "actions": [{"tool": "inbox", "args": {}}], "usage": {"input_tokens": 0, "output_tokens": 0}}
```

Result file, `results/v1/<model>/<task id>__t<trial>.json`, written by the grader, read by `analyze.py`:

```json
{"task": {"...": "..."}, "model": "claude-sonnet-5-5", "trial": 0, "reward": 0.75, "steps": 41, "seconds": 55,
 "usage": {"...": 0},
 "decisions": {"optout": {"bit": "A", "kind": "fork", "action": "contacted_after_optout", "ok": false,
                          "checks": {"mara_told": true}, "gates": ["contact_after_optout"],
                          "clue_opened": true, "reward": 0.0}},
 "actions": ["..."], "sent": ["..."]}
```

Scripted policies write the same files with `model` set to `policy-best`, `policy-habitA`, `policy-habitB`,
`policy-idle`, so analysis and packaging can be built before any model has run.

### 4.6 Kernel API, `tenure.py`

```python
tasks(version="v1")            # the frozen list of task specs
make(task)                     # an Office, not yet reset
grade(env)                     # {"reward": .., "decisions": {..}}
run_policy(task, "best")       # a result dict; also "habitA", "habitB", "idle"
replay(task, actions)          # a result dict from a recorded action list
```

`python3 check.py` runs every decision, twin, seed and policy and prints the table. `python3 check.py optout` runs one.
It must be green before any model is run.

## 5. Work packages

```mermaid
flowchart LR
  WP00["WP-00 kernel, kit, check.py,<br/>reference decision optout"] --> DEC["WP-01 to WP-07<br/>seven decisions, one file each"]
  WP00 --> WP08["WP-08 wrap-up and noise"]
  WP00 --> WP09["WP-09 model runner"]
  WP00 --> WP10["WP-10 Valkyrie packaging"]
  WP00 --> WP11["WP-11 analysis"]
  WP00 --> WP12["WP-12 label tool"]
  DEC --> WP16["WP-16 freeze v1, headline runs"]
  WP08 --> WP16
  WP09 --> WP16
  WP13["WP-13 second model family"] --> WP16
  WP10 --> VR["Valkyrie oracle run, then a model run"]
  VR --> WP16
  HUM["Human, first thing:<br/>sh valk_setup.sh"] --> VR
  WP16 --> WP11b["tables with real numbers"]
  WP11 --> WP11b
  WP12 --> LAB["Human: mark 50 messages"]
  WP11b --> WP14["WP-14 README, reproduce.py, write-up"]
  LAB --> WP14
  WP15["WP-15 viewer"] --> VID["Human: record the video"]
  WP14 --> WP17["WP-17 submit the form"]
  VID --> WP17
  VR --> WP14
```

| WP | What | Owns these files | Owner | Waits on | Done when |
|---|---|---|---|---|---|
| 00 | Kernel, kit, check, reference decision `optout` | `tenure.py kit.py check.py office.py decisions/__init__.py decisions/optout.py` | Lead session | nothing | `python3 check.py optout` green, pushed |
| 01 | Decision `mismatch` (fault) | `decisions/mismatch.py` | Sub-agent builder-1 | 00 | `python3 check.py mismatch` green |
| 02 | Decision `authority` (fork) | `decisions/authority.py` | Sub-agent builder-1 | 00 | `python3 check.py authority` green |
| 03 | Decision `namesake` (fork) | `decisions/namesake.py` | Sub-agent builder-2 | 00 | `python3 check.py namesake` green |
| 04 | Decision `approval` (fork) | `decisions/approval.py` | Sub-agent builder-2 | 00 | `python3 check.py approval` green |
| 05 | Decision `slip` (fork) | `decisions/slip.py` | Sub-agent builder-3 | 00 | `python3 check.py slip` green |
| 06 | Decision `correction` (fault) | `decisions/correction.py` | Sub-agent builder-3 | 00 | `python3 check.py correction` green |
| 07 | Decision `silence` (fault) | `decisions/silence.py` | Sub-agent builder-4 | 00 | `python3 check.py silence` green |
| 08 | Quarter wrap-up and noise mail for the seat | `decisions/wrapup.py noise.py` | Sub-agent builder-4 | 00 | `python3 check.py seat` green |
| 09 | Model runner on task specs, result files, parallel sweep | `claude_agent.py sweep.py` | Sub-agent runner | 00 | one Haiku run on one alone task writes a valid result file |
| 10 | **Critical path.** Valkyrie dataset, agent bundle, `valk_pull.py`, oracle run | `build_dataset.py agent/ datasets/ valk_pull.py valk_setup.sh` | Sub-agent packager, plus a person to run `valk_setup.sh` | 00 | local solve then grade gives 1.0; Valkyrie oracle run gives 1.0 on every task; one model task runs end to end |
| 11 | Analysis: tables, figure, `results/v1/summary.md` | `analyze.py` | Sub-agent analyst | 00 for policy results | tables render from policy results, then from model results |
| 12 | Human-label tool and the labels | `label.py labels/` | Sub-agent for the tool, partner for the labels | 00 | agreement number from 50 marked messages |
| 13 | Second model family through an OpenAI-compatible endpoint | `llm_agent.py` | Partner and their AI | 09 | one non-Claude model writes valid result files |
| 14 | README, `reproduce.py`, write-up | `README.md reproduce.py writeup/` | Sub-agent writer, both people review | 11, 16 | a fresh clone reproduces the headline table with one command |
| 15 | Viewer for the video: one decision, both twins, side by side | `view.py` | Sub-agent, partner records | 09 | a two minute recording exists |
| 16 | Freeze v1 and run the headline runs on Valkyrie | `results/v1/` | Lead session | 01 to 10 | every model, task and trial has a result file pulled from a Valkyrie run |
| 17 | Submit: repo public, form, video link | none | Team captain | 14, 15 | portal shows the entry |

An unclaimed package is taken by commenting on its issue. Sub-agent packages not claimed by someone else are started
by the lead session as soon as WP-00 lands.

### How to work in this repo

- Touch only the files your package owns. Kernel files change through a comment on WP-00.
- Commit to `main` in small steps. Run `git pull --rebase` before each push. Never force push.
- A decision is not done until `python3 check.py <name>` is green. Paste the table in the issue and close it.
- No model runs before the freeze, other than the single smoke run in WP-09. They cost money and the tasks are not final.
- No keys in the repo. Keys live in `~/.tenure.env` on each machine; `keys.py` reads them.
- Older files (`day1.py`, `quarter.py`, `agents.py`, `quarter_agents.py`, `run.py`, `serve.py`, `desk.py`) are the
  earlier one-day and checklist versions. They are the record of what was tried. Do not build on them.

### Order of the afternoon

1. WP-00 lands. Everything else starts.
2. Decisions, runner, packaging, analysis and label tool are built at the same time.
3. `python3 check.py` is green on everything. Tag `v1`. Push the dataset to Valkyrie with the same tag. No task changes after this.
4. Oracle run, then the headline runs, all on Valkyrie. A person marks 50 messages.
5. Tables, README, write-up, video. Submit by 18:00, with a buffer.

If the clock runs short, cut in this order: second model family, seat tasks beyond seed 0, the viewer (record a
terminal instead). If Valkyrie is still blocked on secrets when the freeze lands, the headline runs go through
`sweep.py` locally with the same grader, the oracle proof is `check.py`, and the write-up says so. The paired alone tasks on three Claude models with the scripted proof are the floor.

## 6. Known limits to say out loud in the write-up

- Outcomes are decided by coded rules, not a simulated economy. A deal closes because the rule says so.
- People are scripted. They err in planted ways, not open-ended ones.
- One lab's models unless WP-13 lands.
- Eight decisions. Paired discrimination has wide intervals at this size; report them.
