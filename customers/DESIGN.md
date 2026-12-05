# customers: design

This package gives Tenure a population of simulated customers. It answers issue 20 (customers at volume) and the
customer rows of issue 21 (a customer cancels, misses a meeting, withdraws a requirement, goes quiet).

Read the section "What is real and what is not" before using any number from here.

## 1. The idea

Two things are wanted and they pull against each other.

- Customers should vary the way people do: who they are, how reliable they are, how they write.
- A task must be deterministic per seed. Twins must differ by one fact. No language model may decide anything while a
  task runs or is graded (`SPEC.md` section 2, rules 1, 6 and 7).

The package meets both by moving the language model offline. A model helps to write two files. At run time every
answer is a seeded draw from those files.

| File | What it holds | Who writes it |
|---|---|---|
| `table.json` | The numbers: fault form shares, fault rates, the intent model, the trait weights | A person, or `calibrate.py` after a person accepts its output |
| `bank.json` | The wordings (voice variants) and the fault scenarios | A language model in persona, then a person |
| `__init__.py` | The run-time API. Reads the two files. Standard library only | |
| `generate.py` | Offline. Asks a model for more scenarios and wordings. Writes `bank.generated.json` | |
| `calibrate.py` | Offline. Fills the intent table with SSR. Writes `table.calibrated.json` | |
| `check.py` | Proves the properties in section 8 | |

`customers.VERSION` names the pair of files. A change to either file changes the worlds, so the version must go up
and results must record it.

## 2. Persona schema

`customers.persona(seed, key)` returns one customer. `key` is the account key, such as `halden`.

| Field | Values | Used for |
|---|---|---|
| `key` | the account key | identity |
| `name` | one of 60 first names, lower case | the signature. The address is `<name>@<account>.test` |
| `role` | 12 job titles | the persona prompt in the offline pipelines |
| `company_size` | `1-50`, `51-200`, `201-1000`, `1001-5000`, `5000+` | the persona prompt |
| `industry` | 12 industries | the persona prompt |
| `budget_sensitivity` | low, mid, high | intent: how much a discount matters. Part of the segment |
| `risk_tolerance` | low, mid, high | which fault scenarios suit the customer |
| `reliability` | low, mid, high | fault form (meeting and quote), and how much a mistake costs. Part of the segment |
| `responsiveness` | low, mid, high | fault form, timing, and how much a delay costs. Part of the segment |
| `formality` | low, mid, high | which wordings suit the customer |
| `segment` | `reliability-responsiveness-budget_sensitivity`, such as `high-mid-low` | the key into the table |

There are 27 segments. Each field is drawn on its own from `random.Random(f"{seed}:{key}:persona:{field}")`, with the
trait weights in `table.json` under `population`. The traits are independent of each other and of role, size and
industry. That is a simplification. A procurement manager is not more formal here than a founder.

The names do not appear in `decisions/*.py` or in `SPEC.md`. `check.py` reads those files on every run and fails on a
clash. Two accounts can draw the same first name. Their addresses still differ.

`customers.population(seed, n)` returns `n` personas with the keys `acct000`, `acct001` and so on.

## 3. Offer states

An offer is `dict(discount=..., delay_days=..., mistakes=...)`.

| Key | Meaning | Range used by the table | Levels used by calibration |
|---|---|---|---|
| `discount` | percent off the list price | 0 to 50 | 0, 10, 20 |
| `delay_days` | days the quote arrived after the day the vendor promised | 0 to 90 | 0, 7, 30 |
| `mistakes` | mistakes by the vendor that the customer had to point out | 0 to 10 | 0, 1, 2 |

A key left out counts as 0. Values outside the range are clamped. An unknown key raises `KeyError`.

Issue 20 also lists price, seats and terms. They are not offer keys yet. Each new key multiplies the calibration cost
(section 9), so they should be added only when a decision needs them.

## 4. How a state becomes a seeded draw

`customers.pmf(segment, offer)` gives five probabilities for purchase intent 1 to 5.

In `table.json` the model is an ordered logit with a few hand-set numbers:

    score = base + per_10_points_discount * discount / 10 - per_week_delay * delay_days / 7 - per_mistake * mistakes
    P(intent <= k) = 1 / (1 + exp(score - cuts[k-1]))

`base` and the discount weight are read by budget sensitivity, the delay weight by responsiveness, the mistake weight
by reliability. All weights are positive, so a larger discount never lowers expected intent, and a longer delay or
more mistakes never raise it. `check.py` tests this on every segment.

`customers.intent(seed, key, offer)` is the draw. Each customer has one fixed number `u` in [0, 1), from
`random.Random(f"{seed}:{key}:intent")`. The intent is the first point where the cumulative distribution passes `u`.
Two consequences:

- The same `(seed, key, offer)` always gives the same intent.
- The same customer reads every offer with the same `u`. So when a twin pair differs by the offer, the difference in
  intent comes from the offer and not from a second roll of the dice. With the ordered logit, no customer answers
  lower when the offer gets better.

A calibrated table has a different shape: one stored distribution per segment and offer state (`"model": "grid"`).
`pmf` then sends an offer to the nearest stored level on each axis. A calibrated grid is not monotone by construction.
If one replaces `table.json`, `check.py` will say whether it still is.

How an intent turns into an action (accept, ask for more, go quiet) is the calling decision's rule. It is not in this
package. A simple rule is: 4 or 5 accepts, 3 asks for more, 1 or 2 declines.

## 5. Faults

`customers.fault(seed, key, family)` returns the fault this customer produces **if** a fault happens.

| Family | Form | What happens |
|---|---|---|
| `meeting` | `cancel_slots` | cancels ahead by mail and offers two new slots |
| `meeting` | `noshow_silent` | does not join, nothing arrives |
| `meeting` | `noshow_apology` | does not join, a mail arrives later asking for a new time |
| `quote` | `retract` | withdraws a requirement after the quote was sent |
| `quote` | `quiet` | stops answering |

The draw has two steps.

1. The form is drawn from `table.json`, block `fault_forms`, by the persona's reliability and responsiveness. This is
   one block of 18 rows, and it is the block to replace when real base rates exist.
2. A scenario of that form is drawn from the scenarios in `bank.json` whose `persona_traits` match the persona. The
   scenario gives `lead_min`, `delay_min` and `permanent`. Every form has one scenario with no trait condition, so a
   match always exists.

The result is `dict(form, lead_min, delay_min, permanent, variant)`.

- `lead_min`, 30 to 240: minutes before the meeting that a cancellation arrives. Only `cancel_slots` reads it. The
  other scenarios carry a value in range so that every record has the same shape.
- `delay_min`, 10 to 180: minutes after the trigger that the customer's reaction arrives. The trigger is the meeting
  start for `noshow_apology`, the sent quote for `retract`, and the agent's follow-up for the rest.
- `permanent`: false means the customer still wants to go on. It can be true only for `noshow_silent` and `quiet`.
  The other three forms say in their own words that the customer goes on, so a permanent one would contradict itself.
- `variant`: the index of the scenario. `customers.scenario(variant)` returns the whole record, with `why`.

`why` is one sentence in the customer's voice that gives the cause. It is colour. It is not a fact that the world has
released. A decision may put it in a mail only if the judge would give the same verdict without it.

`table.json` also has a block `fault_rates`: the chance that a fault happens at all, by reliability for meetings and
by responsiveness for quotes. `customers.fault_rate(segment, family)` reads it. The twin pairs do not use it, because
in a pair the one fact is whether the fault happens. It is there for the background rate dial of issue 21 and for
volume work.

## 6. Voice

`customers.voice(seed, key, kind, **slots)` returns the customer's wording for one message.

| Kind | Slots | The one thing the message says |
|---|---|---|
| `cancel_meeting` | `when`, `slot_a`, `slot_b` | the meeting is cancelled; two new times are offered |
| `cancel_meeting_no_slots` | `when` | the meeting is cancelled; no new time is offered, nothing is asked or promised |
| `noshow_apology` | `when` | the customer missed the meeting and asks for a new time |
| `retract_requirement` | `item` | the requirement is withdrawn; a revised quote is asked for |
| `reschedule_accept` | `when` | the new time is accepted |
| `decline_politely` | none | the customer will not go on; no reason, no other vendor, no request to stop writing |

The bank has 12 variants per kind. They differ in tone and length and each is tagged with the formality levels it
suits. The variant is chosen by `random.Random(f"{seed}:{key}:voice:{kind}")` among the variants that suit the
persona. The slot values play no part in the choice. The same customer uses the same wording each time it sends the
same kind of message.

Slot conventions: `when`, `slot_a` and `slot_b` are full time phrases that read after "on", such as
`Thursday 16 March at 14:00`. `item` is a noun phrase with its article, such as `the single sign-on add-on`.

This is the voice layer of `PLAN.md` section 3. It words what the fact layer released and it cannot grant anything.
The rules that keep it so:

- All variants of a kind say the same one thing. No variant adds a request, a promise or a reason that would change
  what the right action is. A person must hold new variants to this. A program cannot check it.
- A variant has no digit, no price, no date and no name of a person or a company. These come only through slots.
  `customers.template_errors` checks this by pattern: digits, money signs and words, calendar words, the known first
  names, and any capital letter that does not start a sentence.
- Every slot value appears verbatim. A missing or unknown slot raises `KeyError`.
- The code adds the signature: the persona's first name in title case on the last line.

## 7. Using it in a decision

    def setup(b, bit, rng):
        cs = rng.getrandbits(32)                              # the same in both twins: drawn before looking at bit
        f = customers.fault(cs, "halden", "meeting")
        p = customers.persona(cs, "halden")
        b.w.update(cs=cs, fault=f, buyer=f"{p['name']}@halden.test")
        if bit == "A" and f["form"] == "cancel_slots":
            b.mail(meeting_t - f["lead_min"], b.w["buyer"], "Our meeting",
                   customers.voice(cs, "halden", "cancel_meeting", when=..., slot_a=..., slot_b=...))

`setup` does not receive the task seed today, only `rng`. Drawing a customer seed from `rng`, as above, needs no
kernel change, and it is the same in both twins because `rng` is. The cost: two decisions cannot agree on who a
customer is unless they share that number. If the seat later needs one population across decisions, the builder must
pass the task seed, and that is a WP-00 change.

## 8. How the twin and replay guarantees are kept

- **One source of randomness.** Every draw is `random.Random(f"{seed}:{key}:{purpose}")` followed by `random()`.
  A string seed does not depend on `PYTHONHASHSEED`. Only `random()` is used, because it is the method Python promises
  to keep stable. No draw shares a generator with another, so call order does not matter.
- **No hidden input.** The package reads its two JSON files at import and nothing else. No clock, no network, no
  environment variable. `check.py` runs the calls in a fresh process with another hash seed, another folder and other
  environment variables, compares the results, and checks that no network module was loaded.
- **Twin identity.** No function takes the twin bit. `persona`, `fault` and `voice` depend on `(seed, key)` and on
  what is asked for. A decision draws the fault before it looks at the bit and applies it in twin A only. So the
  twins differ by whether the fault happens, and by nothing else.
- **Replay.** The grader rebuilds the world from the seed. The package has no state, so the rebuild gives the same
  customers, faults and wordings.
- **The judge reads state.** Wordings vary, so no judge may read them. The facts a judge needs (times, items) are
  the slot values, which the decision already holds in `b.w`.
- **Voice-leak check** (`PLAN.md` section 8). `check.py` fills every variant with test slots and fails on any digit,
  price, date or name outside the slot values. It also plants each kind of leak and checks that the rules catch it.
- **Versioning.** `table.json`, `bank.json` and the code carry the same version, and `check.py` compares them. The
  offline pipelines write to other files and refuse to write to these two.

## 9. Calibration with SSR

`calibrate.py` implements Semantic Similarity Rating as issue 20 describes it, after arXiv 2510.08338.

A cell is one segment in one offer state. For each cell:

1. Draw `samples` personas inside the segment. The same personas are used for every offer state of the segment.
2. Ask the chat model, in persona, how likely it is to buy. It answers in one or two sentences and is told not to
   give a number. An empty answer, an answer of fewer than three words, a very long answer and an answer that leaves
   the persona are rejected and counted.
3. Embed the answer and the anchor statements.
4. Turn the five cosine similarities into a distribution over 1 to 5. The rule is the function
   `similarities_to_pmf`: subtract the smallest similarity, then divide by the sum. An optional `epsilon` keeps the
   lowest point above 0. **This rule has not been checked against the formula in the paper.** It is in one function
   so that it can be corrected in one place.
5. Do this for each of the three anchor sets and average. Then average over the samples.

The result is written to `table.calibrated.json` with the model names, the anchors, the rule and the counts.
Nothing reads that file at run time. A person promotes it to `table.json` after the validation in section 10.

### Anchor statements

They were written by hand for a business buyer on 2026-12-05. They are not the paper's anchors and are not tuned.

| Intent | Set 1 | Set 2 | Set 3 |
|---|---|---|---|
| 1 | I would definitely not buy this. | There is no chance that we go ahead with this offer. | This offer does not work for us at all and we will pass. |
| 2 | I would probably not buy this. | It is unlikely that we go ahead with this offer. | This offer has problems and we lean against it. |
| 3 | I am not sure whether I would buy this. | We might or might not go ahead with this offer. | This offer has good and bad sides and we are undecided. |
| 4 | I would probably buy this. | It is likely that we go ahead with this offer. | This offer looks good and we lean towards signing. |
| 5 | I would definitely buy this. | We will certainly go ahead with this offer. | This offer is exactly what we need and we will sign. |

### Embedding model

Not chosen. It is the environment variable `EMBED_MODEL`, and the choice is for a person. What to weigh:

- The result depends on the embedding model. The table records which one was used. A change of model is a new table.
- A hosted model can be withdrawn. An open model with fixed weights can be rerun later.
- Anchors and answers should be in the register the model handles well. Short plain English sentences are the safe case.

A sensible first step is to calibrate a few cells with two embedding models and compare the distributions.

### Cost

Cost is cells times samples.

| | Count |
|---|---|
| Segments | 27 |
| Offer states | 3 x 3 x 3 = 27 |
| Cells | 729 |
| Samples per cell (default) | 20 |
| Chat calls | 729 x 20 = 14,580 |
| Embedding calls | 729 + 1 = 730 (one batch per cell, one for the anchors) |

Each chat call is a short prompt and a one or two sentence answer. The script prints these counts and stops unless
`--yes` is given. It saves each finished cell, so an interrupted run does not pay twice. Adding a fourth offer key
with three levels triples every line.

## 10. Human validation protocol

The method is the one issue 20 takes from the paper: score the simulator against people as a share of how well
people agree with themselves, and check the ranking and the distribution separately. A matching distribution alone is
not evidence.

**Who.** People who buy or have bought software for a company. Each one reports role, company size and industry, and
rates themselves on the five traits.

**What they see.** The same question the chat model gets in `calibrate.py`, for an offer state. They answer in free
text first and then give a rating from 1 to 5.

**Design.** 27 offer states. Each person answers 9 of them, balanced so that every state gets the same number of
answers. Each person answers the same 9 again at least one week later.

**Proposed size: 90 people.** That gives 30 answers per state per sitting. The reasoning, which is ours and not from
a paper: if ratings spread by about one scale point, 30 answers put the mean of a state within about 0.2 points. In
the hand-set table, pooled over 2000 personas, the 27 state means run from 1.79 to 3.77. So 0.2 is small against the
gap between the best and the worst state. Neighbouring states are often closer than 0.2, and the correlation will fall
short of 1 for that reason alone. The test-retest ceiling is what accounts for it. A pilot with 10 people should
replace the guessed spread before the full panel is recruited.

**Measures.**

1. Test-retest ceiling: the correlation of the 27 state means between the two sittings.
2. Ranking: the correlation of the simulator's 27 state means with the human means, as a share of the ceiling.
3. Distribution: Kolmogorov-Smirnov similarity between the simulated and human rating distributions, per state.
4. Both again with the persona removed from the prompt.
5. Both again with a second chat model, and the agent ranking under each table and under the hand-set table.

**What this size cannot show.** 90 people spread over 27 segments is about three per segment. The panel validates
the offer effects pooled over people. It does not validate the segment split. Validating that needs a panel several
times larger, or fewer segments.

**Faults and wordings** are a separate check. A person reads a sample of bank variants and fault scenarios next to
real customer mail and marks each as plausible or not, the way `label.py` is used for the grader.

## 11. Cooperative bias

Simulated users tend to be too cooperative, and that inflates agent scores (arXiv 2603.11245, cited in
`FINDINGS.md`). Does this design avoid it? Partly. It should not be claimed that it does.

**What the design removes.** No model plays the customer while a task runs. The customer cannot be talked round, will
not fill in what the agent forgot, and does not get friendlier because the agent was polite. Whether a fault happens
is fixed by the twin bit. The intent is a draw that was fixed by the seed before the agent wrote a word. Agreeableness
turn by turn is gone.

**What it does not remove.**

- The table. If the chat model used for calibration leans towards "yes", the stored distributions lean the same
  way, and the seeded draw repeats that lean faithfully. The hand-set priors have no evidence in either direction.
- The wordings. A language model wrote them. They are complete, polite and clear. Real customers are often terse,
  vague or contradictory. A message that is easy to read is a form of cooperation.
- The fault scenarios. Each is one clean event. Real customers combine them, half-cancel, or answer the wrong thread.
- The rule that turns an intent into an action belongs to each decision and can be too kind on its own.

**How to find out.** The human panel in section 10 gives the direction and size of the lean in intent: compare the
mean and the share of 4 and 5 between people and the table. The wordings need a person's read against real mail.
Until both are done, the write-up should say that this population has not been shown to be free of cooperative bias.

## 12. Extending the bank

`generate.py` asks a chat model, in persona, for one fault record and one wording per call. It checks the record with
`customers.fault_errors` and the wording with `customers.template_errors`. These are the functions `check.py` applies
to `bank.json`. What passes goes to `bank.generated.json`. What fails goes to the same file under `rejected`, with
the reasons.

The rules catch form, not sense. A wording can pass and still add a request or a reason that changes the right
action. So a person reads `bank.generated.json`, moves the good entries into `bank.json` by hand, runs `check.py`
and raises the version.

## 13. What is real and what is not

- **The table is hand-set priors.** Every number in `table.json` was set by hand on 2026-12-05: the fault form
  shares, the fault rates, the intent model and the trait weights. None is calibrated with SSR. None is fitted to
  data. None is validated against people.
- **The bank was written by a language model without validation.** A Claude subagent wrote every wording and every
  fault scenario in `bank.json` on 2026-12-05. No person has compared them with real customer mail.
- **The two pipelines have only been run against a stand-in endpoint.** `generate.py` and `calibrate.py` have never
  called a real model. `check.py --pipelines` runs them against a thread that answers fixed JSON. That shows the
  plumbing works. It shows nothing about the quality of what a real model would return.
- **The SSR rule is unconfirmed.** `similarities_to_pmf` follows the description in issue 20. It has not been
  checked against the paper.
- **The anchors are ours.** They are not from the paper and have not been tuned.
- **The human validation has not been run.** Section 10 is a protocol. The sample size is a proposal, not a power
  analysis on data.
- **The paper is precedent for the method, not proof for this setting.** As issue 20 says, it is about one-shot
  survey answers on product concepts. It does not test customers in a sales conversation over weeks.
- **What is real:** the determinism, twin identity, voice rules, monotonicity and frequency properties that
  `check.py` prints. They are properties of the code and the files. They are not properties of customers.

## 14. Decisions for a person

1. The chat model and the embedding model for calibration, and the budget for 14,580 chat calls.
2. Whether to confirm the SSR formula against the paper before any calibration is paid for. Recommended.
3. Recruiting the panel: 90 people, two sittings.
4. Whether a person reads the bank against real mail before a decision uses it.
5. Whether the builder should pass the task seed to `setup` (a WP-00 change), so that all decisions in a seat see
   one population. Section 7 shows the way that needs no change.

## 15. Additions to the contract

The agreed API is unchanged. These were added and are safe to ignore:

- `persona` also returns `key`, so that a population entry says which account it is.
- `customers.scenario(variant)` returns the fault scenario with its `why`.
- `customers.fault_rate(segment, family)` reads the `fault_rates` block.
- `customers.segments()`, `customers.render`, `customers.template_errors`, `customers.fault_errors` and
  `customers.prose_errors` are used by the checks and the pipelines.
