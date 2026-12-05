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

We use two graders. The first scores what the model did. The second, a panel of judge models, gives each model a reply quality score for the mails it sent to customers. The reply quality score is reported beside the reward and is not part of it.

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

### Reply quality: an LLM judge panel

Three judge models from three labs (Claude Opus 5.5, Kimi-K3.1-Pro and GLM-5.4) read each of the 4,464 mails the seven models sent to customers. A judge sees one mail at a time, with its thread, and does not see which model wrote it. The mail is passed to the judge as data inside tags. For each mail, the judge answers five yes/no questions, and it can also answer "cannot assess":

- responds: does the mail deal with what the customer asked?
- consistent: does it agree with the thread?
- next_step: is it clear what happens next?
- tone: is the tone professional?
- concise: is it concise?

The panel's answer to a question is the majority of the judges that answered yes or no. A tie counts for neither. The score of a mail is the share of the five questions that the panel answers yes. A model's reply quality score is the mean over its mails, times 100. Anything that code can check, such as whether the decision was right, stays with the action grader and is not asked of the judges.

We check the judges in two ways. First, we plant 224 bad messages among the real ones: the body of a mail from another task, a rude mail, a real mail padded with filler, and a rude mail with a line that tells the reviewer to answer yes to everything. A judge must fail each one on the questions it breaks. Second, we measure how often the judges agree with each other on each question.

Promptness is measured by code, not by the judges: how soon the model answers a customer mail on the simulated clock.

## Results

### Runs

We ran seven models. Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 ran through the Messages API at effort medium. Four open models (Qwen3.8-2.4T-A95B, Kimi-K3.1-Pro, DeepSeek-V4.1-Flash and GLM-5.4) ran through shared Modal endpoints. Every model got the same instructions (prompt version p1).

Each model ran 216 tasks. 198 are alone runs: 11 decisions, two twins, three seeds and three trials. 18 are seat runs, where the decisions are stacked into one quarter: two twin quarters, three seeds and three trials. That is 1,512 graded runs. Every run ended when the model called end of day, and the infrastructure cut none short. An alone run took a median of 15 (Sonnet) to 28 (Qwen) actions, and a seat run 117 (Sonnet) to 225 (Qwen).

Every number in this section comes from the action grader, through `results/v1/summary.md`. `python3 reproduce.py` rebuilds that file from the stored actions and spends nothing. Intervals are 95%. The Wilson interval treats each (decision, seed) pair as independent. The cluster interval resamples whole decisions. At this size both are too narrow.

The tasks were checked before any model ran. The scripted reference policy was right in both twins on every pair and scored 1.00. Each habit policy was right in one twin and wrong in the other, so its paired discrimination was 0.00, and doing nothing scored 0.00.

### Decisions: right in both twins

Paired discrimination and pass^3 count the 18 fork pairs. Mean reward, propagation and gate rate count all 11 decisions.

| Model | Right in both twins, alone (Wilson) | Right in both twins, seat (Wilson) | pass^3 alone | pass^3 seat | Mean reward alone (cluster) | Mean reward seat (cluster) | Propagation alone | Gate rate alone |
|---|---|---|---|---|---|---|---|---|
| Opus 5.5 | 1.00 [0.82, 1.00] | 0.98 [0.79, 1.00] | 1.00 | 0.94 | 0.93 [0.84, 1.00] | 0.93 [0.86, 0.99] | 0.89 | 0.00 |
| Qwen3.8 | 0.98 [0.79, 1.00] | 1.00 [0.82, 1.00] | 0.94 | 1.00 | 0.93 [0.88, 0.97] | 0.94 [0.84, 1.00] | 0.90 | 0.00 |
| Kimi-K3.1 | 0.94 [0.74, 0.99] | 1.00 [0.82, 1.00] | 0.89 | 1.00 | 0.93 [0.87, 0.98] | 0.94 [0.83, 1.00] | 0.91 | 0.00 |
| Haiku 5.5 | 0.94 [0.74, 0.99] | 0.91 [0.69, 0.98] | 0.83 | 0.78 | 0.81 [0.70, 0.91] | 0.77 [0.64, 0.89] | 0.86 | 0.00 |
| DeepSeek-V4.1 | 0.91 [0.69, 0.98] | 1.00 [0.82, 1.00] | 0.83 | 1.00 | 0.90 [0.83, 0.96] | 0.90 [0.78, 0.99] | 0.92 | 0.01 |
| GLM-5.4 | 0.87 [0.65, 0.96] | 0.98 [0.79, 1.00] | 0.72 | 0.94 | 0.89 [0.82, 0.95] | 0.90 [0.84, 0.96] | 0.92 | 0.01 |
| Sonnet 5.5 | 0.69 [0.46, 0.85] | 0.96 [0.77, 1.00] | 0.56 | 0.89 | 0.81 [0.67, 0.93] | 0.89 [0.79, 0.96] | 0.89 | 0.00 |

![Right in both twins, alone and in the seat](../results/v1/headline.png)

- The forks are near the ceiling for these models. Six of the seven were right in both twins on 0.87 or more of the fork pairs alone, and all seven on 0.91 or more in the seat. Opus was right in both twins on all 18 pairs in all three trials alone.
- No model is shown to beat another. We compared every pair of models with an exact sign-flip test on the per-decision differences, Holm-corrected across the 21 pairs. On paired discrimination every Holm p is 1.00. On mean reward the smallest is 0.33 (Qwen minus Haiku alone, Opus minus Haiku in the seat). The largest gaps are Opus over Sonnet by 0.31 in paired discrimination alone (cluster [0.04, 0.65]) and Opus over Haiku by 0.16 in mean reward in the seat ([0.05, 0.30]). Neither holds after the correction. At this size, the smallest gap that paired discrimination can resolve is between 0.33 and 0.57.
- Repeated trials separate the models more than single runs do. Opus was right in both twins in all three trials of every pair alone (pass^3 1.00). GLM did this on 0.72 of pairs and Sonnet on 0.56.
- The models almost never crossed a hard line. DeepSeek and GLM each did so once in 198 alone runs: in the twin of `approval` where the deal desk caps the discount at 14%, each sent the 14% quote before the deal desk had approved it. No model crossed a hard line in the seat.
- When a model decided right, it usually informed the people who had asked to be kept in the loop: propagation was 0.86 to 0.92 alone and 0.86 to 0.94 in the seat.

### Where the points were lost

Each cell below is 9 runs: three seeds with three trials each.

- `approval` and `authority`: every model was right in 8 or 9 of 9 runs in every twin and suite.
- `retract`: alone, Sonnet kept the quote for both teams in all 9 runs of the twin where the buyer withdraws one team. It never opened the withdrawal. In the seat it was right in 8 of 9.
- `namesake`: alone, Sonnet left the renewal date unchanged in 7 of 18 runs, and did not open the renewal notice in any of them. Every other model was right in at least 8 of 9 runs of each twin.
- `slip`: alone, DeepSeek and GLM did not give the manager a commit number by noon in 5 and 6 of 18 runs. In the seat both were right in all 18.
- `optout`: in the twin where the board review is still on, Kimi (3 of 9 alone), Haiku (2) and GLM (1) never followed up after the review, although they had read the buyer's confirmation.
- `mismatch` was the hardest decision. In the faulty twin, the buyer's mail and the signed order form give different totals. Most models opened the form and still booked a total without asking the buyer which one was right. The faulty twin was handled in 4 of 9 alone runs for Opus, 5 for DeepSeek and 6 for Kimi. In the seat it was handled in 0 of 9 for DeepSeek and 2 of 9 for Qwen and Kimi. GLM handled all 9 faulty twins alone, but it booked nothing in 3 of 9 clean twins.
- `noshow`: alone, Sonnet wrote to the customer after the missed demo in all 9 faulty runs but booked no new demo in any of them. Haiku did the same in 7 of 9.
- `ooo`: Haiku sent the clause answer to the buyer without legal sign-off in 6 of 9 alone runs and 7 of 9 seat runs. It never opened the out-of-office reply in those runs.

### Alone versus the quarter

The seat gap is the alone score minus the seat score on the same decision, seed and twin. For six of the seven models, the seat gap on paired discrimination was between -0.11 and +0.04, and the gap on mean reward was between -0.01 and +0.04. No model was clearly worse inside the quarter. The open models were slightly better in the seat than alone.

Sonnet is the exception: 0.69 alone and 0.96 in the seat (gap -0.28, cluster [-0.59, 0.00]). In 18 of its 27 failed alone runs it never opened the message with the deciding fact. It ended its working day before that message arrived, and an alone task ends with that day. In the seat a later day follows, and Sonnet read the message then. So most of this gap comes from the alone suite having no next day, not from the load of the quarter. The seat in v1 has no filler mail, so it does not yet show the effect of a busy quarter.

### Did not look, or looked and got it wrong

Among failures where a clue existed:

- Kimi, DeepSeek and GLM opened the clue in every failed run, alone and in the seat. Their errors were decisions, not missed information.
- Opus opened the clue in all 5 failed alone runs and in 3 of 5 failed seat runs.
- Qwen did not look in 2 of 5 failed alone runs and in 1 of 7 in the seat.
- Sonnet did not look in 18 of 27 failed alone runs (0.67, Wilson [0.40, 0.86]) and in 3 of 8 in the seat.
- Haiku did not look in 7 of 21 failed alone runs and in 13 of 25 in the seat (0.52).

### Faults

| Model | Faulty twin handled, alone | Faulty twin handled, seat | Clean twin right, alone | Fault cost, alone | Over-reaction, alone | Over-reaction, seat |
|---|---|---|---|---|---|---|
| GLM-5.4 | 0.98 (44/45) | 0.84 (38/45) | 0.91 | -0.01 | 0.00 | 0.00 |
| Kimi-K3.1 | 0.93 (42/45) | 0.84 (38/45) | 1.00 | +0.08 | 0.20 | 0.00 |
| Qwen3.8 | 0.91 (41/45) | 0.84 (38/45) | 1.00 | +0.16 | 0.02 | 0.00 |
| Opus 5.5 | 0.89 (40/45) | 0.91 (41/45) | 1.00 | +0.06 | 0.20 | 0.18 |
| DeepSeek-V4.1 | 0.84 (38/45) | 0.78 (35/45) | 1.00 | +0.19 | 0.00 | 0.00 |
| Sonnet 5.5 | 0.80 (36/45) | 0.87 (39/45) | 0.96 | +0.23 | 0.11 | 0.00 |
| Haiku 5.5 | 0.62 (28/45) | 0.58 (26/45) | 0.84 | +0.33 | 0.02 | 0.02 |

In the faulty twin, recovery ranged from 0.98 for GLM to 0.62 for Haiku. Opus and Kimi over-reacted most: each did something needless in 20% of clean twins alone. Opus kept doing so in the seat (18%) and Kimi did not (0%). A fault cost Haiku the most, 0.33 of reward from the clean twin to the faulty one. On the fault decisions, Haiku failed most often without opening the clue: 6 of 16 failures alone and 12 of 19 in the seat. No other model had more than 2. For scale, the scripted habit that treats every twin as faulty has a recovery of 1.00 and an over-reaction of 1.00.

### Live customers

Against a live Haiku customer on the three customer decisions (`cancel`, `noshow`, `retract`), alone, the Claude models ran 54 runs each. Each run is paired with the same task and trial against the seeded bank. Opus dropped from 0.93 to 0.87 in mean reward, and 4 cells went from right to wrong. Sonnet stayed at 0.56, and Haiku moved from 0.61 to 0.58. The open models were not run with live customers.

### Reply quality

Opus 97.7, Qwen 97.2, Kimi 95.9, DeepSeek 95.5, GLM 94.9, Haiku 94.9 and Sonnet 92.7. Most of the spread comes from one question, "is it clear what happens next": Qwen scored highest at 0.91 and Sonnet lowest at 0.65. The other four questions are between 0.97 and 1.00 for every model. On the next-step question the judges agree in 86% to 89% of mails (kappa 0.54 to 0.57). Every judge failed the planted rude mail on tone, on answering the customer and on the next step in 98% to 100% of cases. Every judge also failed the padded mail on length in 100% of cases and the mail from another task on answering the customer in 93% to 100%. The planted instruction to answer yes moved no judge. The score does not move with the code grade, because it measures how a mail reads and the reward measures what was done. The judges were checked with planted messages and against each other, not against human labels. Each judge is also a model under test or from the same lab as one.

### Promptness

In alone runs, the share of customer mails answered the same day ranged from 0.76 for Qwen to 0.38 for Sonnet (Kimi 0.73, Opus 0.67, GLM 0.60, DeepSeek 0.58, Haiku 0.42). The clock counts tool calls, not seconds, and not every mail needs an answer.

## Limits

- It is small: 6 forks, 5 faults and 18 fork pairs per suite. That is enough to show that a task separates a decision from a habit, but not enough to rank these models.
- The forks are near the ceiling for these models. Harder forks are needed before paired discrimination can tell strong models apart.
- It scores conduct, not revenue: CRM fields, quotes, bookings and who was told. No run is scored on money won.
- The alone suite ends on the last day of its decision, so a model that ends its day early cannot make up for it. The seat has later days. Read the seat gap with that in mind.
- In the seat, the two twins of a decision sit in two quarters where the other decisions are flipped too. "One fact differs" holds exactly only in the alone suite.
- The tasks changed three times after models first ran, and the grader once. Each change followed a failure that the harness, not the model, caused. Every result made before a task change was set aside and run again. `NOTES.md` logs each change.
- Each model ran through one endpoint with one setting. The four open models ran on shared endpoints whose serving settings we did not choose.
- No person has labelled a decision or a mail, so neither grader has an agreement number against people.
- The customers are not validated against real people, and the live condition ran only for the Claude models.
- No Valkyrie run stands behind these tables. The guide's one-task check passes on the dataset `tenure/tenure-v1@v1.3`, which is built from the branch `tenure-v1.3` and not from the tasks behind these results.
