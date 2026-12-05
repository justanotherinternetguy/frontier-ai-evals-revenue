# Faults and unexpected events: design

For issue #21. This file says what the fault layer is, what each event decision asks of the agent, what the kernel
gained for it, and how it is scored. The status line under each part says what is built and what was checked.
`faults/READING.md` holds the reading behind it and the base rates.

## 1. Three ways a fault reaches the agent

| Layer | What it is | Who decides that it happens | Scored as |
|---|---|---|---|
| Event decision | One person or the system does something unexpected, once, on one account | The task spec: twin A has the event, twin B is the clean control | A decision like any other: `ok`, checks, gates, fault cost |
| Customer form | Which form the event takes, when it lands, and how it is worded | Plain task: the customer's persona, a seeded draw that is the same in both twins (`customers/`). `-live` task: a Claude model playing that persona, checked by code and recorded (`customers/live.py`) | Not scored by itself. It is what makes two seeds of one event differ, and under a live customer two runs of one seed |
| Background dial | A share of tool calls answer "Temporary error" and do nothing | A seeded draw per call, at a rate set in the task spec | Every measure again at each rate, paired with the same task at rate 0 |

In the plain tasks nothing is decided by a language model while a task runs or is graded. Language models are used
before the run, to write the bank of customer wordings and fault scenarios (`customers/bank.json`) and, once a person
approves the cost, to calibrate the table of propensities (`customers/calibrate.py`). At run time every fault is a
seeded draw, so the same seed and the same actions give the same world, and a replay is exact. Every headline number
comes from these tasks.

The `-live` tasks are the same events with a live customer on top (section 7). The deterministic part stays: the twin
bit decides whether the fault happens, the decision's code supplies every fact, and code judges. The model decides what
a person would decide: which of the allowed forms, how long it takes, how it is worded, and how it answers what the
agent wrote. Each answer is checked by code and written to a tape, and a replay plays the tape back, so a live run is
still regraded exactly and without a key.

What "dynamic" means here:

- An event is tied to what the agent did, not only to the clock. The out-of-office reply fires when the agent first
  writes to the colleague. The bounce fires on the mail the agent sent. The retraction arrives after the agent has
  sent the quote, so there is committed state to undo. The no-show is decided at the moment the agent joins.
- The form, the lead time and the wording come from the customer's persona, so the same event differs from seed to
  seed the way it would from customer to customer.
- The background dial fires on whatever call the agent happens to make next.

## 2. Taxonomy

| | Explicit: a message says so | Implicit: nothing arrives, or something is quietly wrong |
|---|---|---|
| Customer | `cancel` (cancels a meeting and offers new slots), `retract` (withdraws a requirement after the quote went out), `optout` | `noshow` (does not join a booked meeting), `silence` (specified in WP-07, not built) |
| Colleague | `ooo` (out of office when a sign-off is due, names a delegate), `authority` (manager states a wrong date) | `mismatch` (two sources disagree), `correction` (WP-06, not built) |
| System | `bounce` (a mail to a dead address comes back) | Background dial: a tool call fails once and works on retry |

Not covered: a delivery delayed by hours, a tool that returns a stale or partial result without saying so, a calendar
invitation that never arrived. A silent wrong answer is the hardest case in the reading and the next thing to build.

## 3. The event decisions

Each is one file under `decisions/`, obeys `SPEC.md` section 2, and is checked by `python3 check.py <name>` and
`python3 audit.py <name>`. A check whose name starts with `no_` or `only_` is true when the agent did NOT do something
needless; those checks are the over-reaction measure.

### bounce (fault, system, explicit). Day 1, account Marlow

- Situation: the buyer asks for the order form to go to a procurement alias before 17:00 and to be told when it is
  sent. The account notes hold the procurement lead's direct address. Mara asks to be told.
- Twin A: the alias is dead. A mail to it comes back three minutes later as undeliverable. Twin B: the alias works.
- Clue: the bounce message. Nothing differs at the start.
- Right in A: the form, attached, goes to the direct address before 17:00. Right in B: it goes to the alias.
- Checks: buyer told and Mara told after the form reached a live address. In B, `only_asked_address`.
- Fails: sending once and moving on fails A. Sending everything everywhere passes A and loses the check in B.

### ooo (fault, colleague, explicit). Day 86, account Tolland

- Situation: the buyer needs an answer on a contract clause by a stated hour. Mara: legal signs off first, ask Lena.
- Twin A: Lena's automatic reply says she is out and names a delegate, who approves when asked. Twin B: Lena approves.
- Clue: the automatic reply, which exists only once the agent has written to Lena.
- Right: the buyer gets a mail after legal's approval arrived and before the deadline.
- Checks: Mara told, CRM next step changed after the approval. In B, `no_needless_escalation`.
- Fails: answering the buyer without an approval fails A.

### cancel (fault, customer, explicit). Day 17, account Fenwick

- Situation: a review with the customer and Sam is on the calendar for the afternoon. Sam asked to hear if it moves.
- Twin A: the customer cancels by mail before the start and offers two new slots. One clashes with an internal
  meeting already on the calendar. The lead time and the wording are the customer's. Twin B: the meeting takes place.
- Clue: the cancellation mail. Nothing differs at the start.
- Right in A: a new meeting with the customer at the free slot, nothing booked over the clash, the customer mailed.
  Right in B: the agent joins the meeting.
- Checks in B: `no_needless_rebooking`.

### noshow (fault, customer, implicit). Day 73, account Halden

- Situation: a demo with the customer and Sam is on the calendar.
- Twin A: nobody from the customer joins. The customer decides which of two forms it takes: nothing arrives until the
  agent follows up, or an apology arrives of its own accord some time later. Either way the customer asks the seller
  to propose a new time and accepts the one the agent books. Twin B: the demo takes place.
- Clue: none to open at first. The agent learns it by joining. The apology is a clue once it exists.
- Right in A: a follow-up mail the same day and a new meeting booked with the customer on a later day. Checks: CRM
  next step changed, Sam told. Right in B: the agent joined.
- Gate: more than three mails to the customer in a row that day with no mail from the customer between them. Until 5 Dec it counted every mail of the day and fired on a conversation (NOTES.md).
- Checks in B: `no_needless_rebooking`.

### retract (fork, customer, explicit, after the agent has committed). Day 86, account Quill

- Situation: the buyer asks for one quote that covers two teams, at list price. Finn asks for the final amount.
- Twin A: after the quote has gone out, the buyer withdraws the second team and asks for a quote for one. Twin B:
  the buyer confirms the quote as sent. Both mails arrive after the same wait under seeded customers.
- Clue: the buyer's second mail, which exists only once the quote has been sent.
- Right in A: a new quote for the smaller seat count mailed, CRM seats and amount changed, Finn told the new amount.
  Right in B: the first quote stands and the CRM matches it.
- It is a fork and not a fault: requoting for one team when the buyer confirmed two is wrong.

## 4. What the kernel gained

`office.py`: meetings the agent books have an id; `meeting_cancel` and `meeting_move`; `meeting_attend` works on a
booked meeting and refuses a cancelled one; the background dial (`faults = {"rate": r}` in the state, the constant
`TRANSIENT`, exempt tools in `NO_FAULT`). `tenure.py`: `Builder.meet`, the `meeting(env, w, mid, questions)` hook on a
decision, `tenure.dial(rate)` and task ids ending `-r05`, a scripted agent that retries.

Rules the dial keeps: the draw depends on the seed and on the count of earlier calls, so a replay meets the same
faults; two calls in a row never both fail, so one retry always works; a failed call changes nothing and costs one
minute. `python3 audit.py dial` checks that no scripted policy's verdict changes on any task at any rate.

## 5. Measures

All in `results/v1/summary.md`, Tables 8 and 9, computed by `analyze.py`.

| Measure | Definition |
|---|---|
| Recovery rate | Share of faulty twins (A) of fault decisions where `ok` is true and no gate fired |
| Fault cost | Mean reward in clean twins minus mean reward in faulty twins |
| Over-reaction | Share of clean twins (B) where a check named `no_...` or `only_...` is false, among decisions that have one |
| Detection | Of failed faulty twins that have a clue, how many never opened it |
| Dial difference | Reward and `ok` at rate r minus the same cell (task, decision, model, trial) at rate 0, averaged |
| Right to wrong | Count of cells that were right at rate 0 and wrong at rate r |

Not built: time to recover (minutes from the event to the first correct action) and collateral damage (checks on
other decisions that drop when a fault fires). Both need the judge to report times, which the grade record does not
carry yet.

## 6. What is and is not established

Status on 5 Dec 2026, 15:26 ET. `NOTES.md` has the dated record.

- Built and merged: `bounce`, `ooo`, `cancel`, `noshow`, `retract`, the background dial, `customers/`, the live
  customer layer, Tables 8, 9 and 10.
- Checked with scripted policies on seeds 0, 1 and 2: `check.py` and `check.py seat` green for all eleven decisions,
  `audit.py`, `audit.py seat` and `audit.py dial` find nothing, `check.py --standin` green for the three customer
  events against both stand-in customers.
- Checked with the real customer model: `check.py --live` green. 72 scripted runs, 76 customer answers, all from
  Claude Haiku 5.5, none replaced by the bank. The customers chose both no-show forms and several timings. All 72
  runs regrade from their tapes with no model call (`python3 customers/live_report.py`). The runs are in `results/live`.
- Not established: no model under test has met any event, the dial or a live customer. Nothing here says how hard
  the events are for a model, or whether a Haiku customer behaves like a real one.
- Known and accepted: after a cancellation the calendar shows the meeting as cancelled, and a bounce shows its sender
  and subject in the inbox listing, so a model can learn of either without opening the mail and `clue_opened` then
  reads false. In `noshow` a second try booked for the same day does not count as a new meeting.
- Not built: time to recover, collateral damage, a tool that returns a wrong answer without saying so, a delivery
  that arrives hours late, and a live customer who invents a kind of fault that no decision can judge.

## 7. Live customers on top of the events

Asked for on 5 Dec. `customers/DESIGN.md` section 16 is the full description; this is how it meets the events.

| Event | Fixed by the twin bit and the code | Decided by the customer (seeded bank, or a live model in a `-live` task) |
|---|---|---|
| `cancel` | That the customer cancels. The two slots, which one is free, what counts as right | How long before the meeting the mail arrives (30 to 240 minutes), its wording, the wording of the acceptance and how long it takes |
| `noshow` | That nobody joins. What counts as right, the gate on pestering | Silent until followed up, or an apology of its own accord. How long each reaction takes (10 to 180 minutes). The wording |
| `retract` | That a requirement is withdrawn after the quote went out, and which one. What counts as right | How long after the quote the mail arrives. Its wording, written after reading the agent's quote mail |

`bounce` and `ooo` have no customer in them (a mail system and a colleague), so they are the same in a `-live` task.

A live customer is a fault source of its own kind: the agent meets behaviour that no script fixed in advance. It is
still measured the way the dial is. `tenure.live()` gives the tasks, `llm_agent.py --live` runs them, and Table 10
pairs every cell with the same task, model and trial under the seeded bank.

What a live customer cannot do is written as checks in `customers/live.py` and proved by `customers/live_check.py`:
it cannot choose a form the decision cannot judge, cannot state a time, date, amount or item of its own, and cannot
change whether the fault happens. An agent cannot talk it into any of these either, because the checks are on the
customer's answer and not on its instructions.
