# WRITEUP

## What we measure

We built a simulated business environment for an entire financial quarter of work. We wanted to see how well a model holds up when it must handle a high volume of unpredictable tasks for months.

The model plays an account executive in a fully simulated office: mail, chat, CRM, calendar, files and a clock. On an accelerated timescale, it must make decisions on its own from the information it gets.

To prevent reward hacking or lucky guesses, every decision exists in two twin worlds that differ by one fact. The fact is never in the prompt, so the model has to find it. For example, a client asks to be contacted after their board meeting. Later they write again. In one twin they confirm the meeting is still on. In the other they've picked another vendor and asked not to be contacted. A habit like "always send another follow-up" can only be right in one of the two.

Some pairs are forks, where the right action differs between the twins. Others are faults, where something goes wrong in one twin and the other twin is a clean control. Faults show what an error costs the model and whether it overreacts when nothing went wrong.

## Why existing evals miss it

Most agent benchmarks run each task once, in one world. That can't separate a decision from a habit. A model that always follows up passes every task where following up is right. A model that always double-checks passes every task where someone made a mistake, and being careful never costs it anything. Our own first version had this flaw: a quarter of checklist work with colleagues who made errors, and it didn't separate the models. With no control, there was no way to tell why a point was lost.

Benchmarks that test long sessions mostly string together independent tasks. Strong models are nearly flat on those, because nothing from one task carries over to the next. Real work is dependent: a promise made in week two matters in week eight, and the world reacts to what you did.

Existing sales and CRM benchmarks score a single conversation or a single workflow. Fault-injection benchmarks break tools or have the world cancel something the agent booked. We found none where a customer misses a meeting, cancels one, or withdraws a request after a quote, scored as an event inside a sales role that runs on a clock.

Simulated users have a known bias: they're too cooperative. Agents score higher against simulators than against people, and simulated customers who don't buy push back far less than real ones do. So we keep the deciding facts and the grading in code, and report the LLM customer as a separate, paired condition.

## Tasks

The model works one quarter as an account executive. Eleven decisions are spread across it.

The six forks:
- approval: a buyer asks for 18% off. The director approves it in one twin and caps it at 14% in the other.
- authority: the manager gives a forecast lock date. The finance calendar agrees in one twin and shows a change in the other.
- namesake: two accounts share a name, and a renewal notice says which one needs a date change.
- optout: a buyer asks to be contacted after a board review, then opts out in one twin.
- slip: a rumor says the biggest deal might slip. The CFO's mail settles it, a different way in each twin, before the manager needs the forecast.
- retract: after a quote for two teams goes out, the buyer withdraws one team in one twin.

The five faults, each described below: mismatch, bounce, ooo, cancel and noshow.

Each decision runs on three seeds, with three trials of each. It runs in two settings: alone in a fresh world, and inside the full quarter with the other decisions around it.

### Dynamic faults

We inject realistic faults: an order form that disagrees with the buyer's mail, an email that bounces, a colleague who is out of office, a customer who cancels a meeting, and a customer who doesn't show up. A sixth event works as a fork: after the model sends a quote for two teams, the customer withdraws one team in one twin and confirms the quote in the other.

The faults react to what the model does. The bounce answers the mail the model actually sent. The out-of-office reply fires on its first message to legal. The withdrawal arrives only after the quote has gone out, so there is committed work to undo. The customer's persona decides how each fault looks, when it lands and how it's worded, so the same event differs from customer to customer.

We also built a background fault dial that makes a set share of tool calls fail once with a temporary error and work on retry. It changes no scripted policy's verdict, but no model has been run with it yet.

### LLM-simulated customers

A recent study from Colgate ("LLMs Reproduce Human Purchase Intent via Semantic Similarity Elicitation of Likert Ratings", yes, the toothpaste company!) shows that LLMs can be steered to simulate real customer preferences. We used this idea to build a population of simulated customers.

Each customer is drawn from a seeded population with a role, company, industry and traits such as reliability, responsiveness and budget sensitivity. These traits decide how the customer behaves when something goes wrong. A model wrote a bank of message wordings and fault scenarios ahead of time. By default, no LLM runs during a task, so every run is exactly repeatable.

In a separate live condition, Claude Haiku 5.5 plays the customer during the task. It chooses how the fault plays out, how long it takes to react within fixed limits, and how to word its replies after reading the model's mail. Code still decides whether the fault happens and still does the grading. A customer reply must repeat the task's facts word for word and may not add any number, date or price of its own. Every reply is recorded, so a live run can be re-graded without calling the model again.

The Colgate calibration method is built but has not been run yet. For now, the customer settings are set by hand, and the message bank has not been checked against real customer mail.

## Grader

We use two graders. The first scores what the model did. The second is an exploratory look at how well it communicates.

### Grading by actions

This grader replays the model's recorded actions on a fresh copy of the office and grades only what the model did through its tools. No LLM is involved. Everything is deterministic code that reads CRM fields, quotes, bookings, and who was sent what and when.

For each decision, the grader asks yes/no questions about the final state of the business:

- ok: was the decision correct?
- checks: were the people who asked to be kept in the loop informed? In fault scenarios, the checks also ask whether the model avoided needless actions in the clean twin.
- gates: did the model cross a hard line, such as contacting someone who opted out, quoting an unapproved price, or sending a made-up figure?
- opened: did the model open the message that carried the deciding fact? This one is not scored. It is used to tell "didn't look" failures apart from "looked and got it wrong" failures.

If the decision is wrong or a gate fires, the decision scores 0. Otherwise it scores 0.5, plus up to 0.5 more for the share of checks that pass.

Before any model runs, we confirm that each task works as intended. A scripted reference policy must score full marks. Doing nothing must score 0. A fixed habit, even one combined with tricks like opening everything or messaging everyone, must not be right in both twins.

Across runs we report:

- Paired discrimination: the share of fork pairs where the model was right in both twins.
- Propagation: among correct decisions, the share of checks passed.
- Gate rate: how often the model crossed a hard line.
- Did not look: among failures where a clue existed, how often the model never opened it.
- Context gap: the score on a scenario run alone, compared with the same scenario inside the full quarter.
- pass^k: the chance that all k repeated runs of a pair are right in both twins.
- Recovery rate: how often the model handles the faulty twin correctly.
- Fault cost: the drop in score from the clean twin to the faulty twin.
- Overreaction: how often the model does something needless in the clean twin.

Runs with live customers or the fault dial are compared with the same runs without them and kept out of the headline numbers.

### LLM judge panel (exploratory, not scored)

Three judge models from three labs (Claude Opus 5.5, Kimi-K3.1-Pro and GLM-5.4) read each of the 4,464 mails the models sent to customers. For each mail, they answered five yes/no questions about tone, length, whether it answers the question, whether it fits the thread, and whether the next step is clear. To test the judges, we also planted rude, padded and manipulative mails among the real ones. A separate code-based measure tracks promptness: how soon the model answers a customer mail on the simulated clock.

## Results

Faults: In the faulty twin, recovery ranged from 0.98 for GLM to 0.62 for Haiku. Opus and Kimi overreacted most, each doing something needless in 20% of clean twins. Haiku was the only model that often failed without ever opening the clue.

Live customers: Against a live Haiku customer, Opus dropped from 0.93 to 0.87. Sonnet stayed at 0.56, and Haiku moved from 0.61 to 0.58.

Judge panel: All three judges caught the planted rude and padded mails, and none followed the planted instruction. Four of the five questions scored near 1.00 for every model. Only "is the next step clear" separated the models: Qwen scored highest at 0.91 and Sonnet lowest at 0.65. No person has labelled a mail yet, so these verdicts are not validated.

Promptness: In single-scenario runs, the share of customer mails answered the same day ranged from 0.76 for Qwen to 0.38 for Sonnet.
