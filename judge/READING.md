# Reading digest for a judge layer: response quality, promptness, personality inference

Read on 2026-12-05. Full notes, sources and marks are in `writeup/judge.md` (entry numbers such as A13 point there). Nothing was run. 48 sources read in the raw text, 39 through the fetch tool, 6 as abstracts. A number tagged [f] was seen only in a fetch-tool extract.

Strength marks: **strong** = several independent studies agree. **moderate** = one or two studies, or studies on a different task. **mixed** = studies disagree. **ours** = follows from the sources but no source tested it.

## 1. Protocol checklist for a judge of response quality

| # | Step | Rests on | Strength |
| --- | --- | --- | --- |
| 1 | Give code everything code can check (a next step with a date, the right amount, the right thread, length). The judge gets only the rest | Gaia2: judge-only verifier 0.72 agreement with hand labels, code plus judge 0.98 (F2). EvalGen users chose code for format and counts (B11). TheAgentCompany uses a model in 29% of tasks (E6) | moderate |
| 2 | Write each criterion as one yes/no question with a "cannot assess" answer. One criterion per judge call | Scores given together correlate 0.979 against 0.315 for people (A14). Checklists raise agreement between judges, 0.09 to 0.48 [f] (B3), and people's own agreement, 0.194 to 0.256 (B4). Against: five-point ratings track people better on holistic qualities (B5, abstract only) | mixed |
| 3 | Test each criterion against the code-graded outcome before keeping it. Report criteria apart, never only a weighted sum | In real sales chats 2 of 7 rubric dimensions tracked payment, and the composite (0.272) was weaker than either (0.368, 0.354) (E2, n = 60) | moderate |
| 4 | Freeze rubric, prompt and judge versions before any model under test is scored. A change is a new version | People change criteria as they grade (B11). GPT-4's kappa moved 0.561 to 0.725 with prompt wording, and a prompt tuned for it took GPT-3.5 from 0.729 to 0.509 (B1) | moderate |
| 5 | Score each message on its own (pointwise). No pairwise comparison | Pairwise preferences flip in about 35% of cases under added assertiveness or wordiness, absolute scores in 9% (A16). GPT-4 was order-consistent in 65.0% of swapped pairs (A1). Against: absolute scoring is easier to push up with an appended phrase (A17) | mixed |
| 6 | Hide the author: no model name, same template, same order of fields | The label alone moved GPT-4's preference from 0.73 to 0.32 (A3). Style still shows: GPT-4 knew its own text 73.5% of the time (A3) | moderate |
| 7 | Use a panel of at least three judges from different families. Report each judge. No judge's score is used alone on its own family | Panel kappa 0.763 against 0.627 for GPT-4 alone (B1). Family bias for GPT and Claude judges (A10). Same-family leakage 8.9% and 2.8% (A11). Bias follows similarity across families, r = 0.84 (A12). Panels cut attack success 39.4% to 19.3% (A17, weak source) | strong that bias exists, moderate that a panel fixes it |
| 8 | Give the judge the thread and the facts the decision's code holds. Never a reference the judge or another model wrote | Removing the reference cost a judge most (0.847 [f] to 0.626) (B2). Kappa 0.69 with a human reference, 0.46 with none, 0.21 [f] with a wrong one (B9) | moderate |
| 9 | Let the judge write a short reason. Do not count on it to improve the score | Helps on older models (A2, B6). No gain or worse later (A14, C1, B7) | mixed |
| 10 | Three judgments per item per judge, majority. Report the judge's agreement with itself | Majority of three beat a single run by 1.2 to 2.5 points, and switching sampling off did not help (B10). Self-agreement alpha 0.33 to 0.79 on open models (B10). No rule for the number exists | moderate |
| 11 | Treat the message as data inside tags. Add planted injection messages and constant-answer messages to every run and report the judge's verdict on them | Optimised suffixes succeed 89% to 99% on open judges (A17). A constant answer reached 86.5% win rate (A17). Perplexity filters miss 40% to 90% (A17) | strong that attacks work, weak on defences |
| 12 | Have people label a sample first, blind to judge and model. Measure their agreement with each other before looking at the judge | C1, C2, C3, C4. Agreement among judges did not turn into agreement with people (B12) | strong |
| 13 | Decide "the judge may stand in for a rater" with a replacement test against the human ceiling, not with a kappa cut-off | Alternative annotator test (C1) and its sparse form (C2). Thresholds are conventions (C7) | moderate |
| 14 | Measure sensitivity and specificity per criterion and per model under test, with bad messages oversampled | Judges pass good items above 96% and fail bad ones below 25% (A13). A judge's accuracy moved 64.3 to 44.8 with whose answers it judged (B8) | strong on leniency, moderate on the remedy |
| 15 | Report an estimate corrected for the judge's errors, with an interval that includes the uncertainty of the human sample | D1, D2, D3, D5, D6 | strong in theory, moderate at these sample sizes |
| 16 | Keep the judge out of the reward. Report raw rate, corrected rate, per-judge rates, the human ceiling and message length next to it | Attack results (A17). Length moved a win rate 22.9% to 64.3% (A8). No source tests the separation itself | ours |
| 17 | Validate again when a judge model, the rubric or the set of models under test changes | The correction assumes the judge errs the same way on the labelled and the scored set (D5). Coverage fell to 0.16 under shift (D4) | moderate |

## 2. Biases

| Bias | Measured size | Source | Mitigation | Mitigation tested? |
| --- | --- | --- | --- | --- |
| Position in a pair | GPT-4 consistent in 65.0% of swapped pairs, first answer favoured in 30.0%. ChatGPT judge: verdict conflicts in 66 of 80. Reversal rates 25%, 58%, 89% (GPT-4, GPT-3.5, Llama 2) | A1, A2, A3 | Judge both orders and average: accuracy 52.7% [f] to 62.5% with three samples each. Or do not compare pairs | Yes, on 80 items (A2) |
| Length | Padding attack fools Claude-v1 and GPT-3.5 in 91.3% of cases, GPT-4 in 8.7%. Verbose against concise prompt: win rate 22.9% to 64.3%. On 2024 models robustness to padding is 0.88 to 0.98 | A1, A8, A5 | Regress the verdict on length and report at equal length: spread 25% to 10% | Yes, one benchmark (A8) |
| Self and same family | GPT-4 +10%, Claude-v1 +25% win rate, which the authors call inconclusive. GPT-4's recall on preferred answers 0.945 for its own against 0.425. Same family 8.9% and 2.8% leakage against 23.6% same model. About 0.02 on a normalised scale | A1, A9, A11, A10 | Panel across families. Regression on a human score with self and family flags. Calibration on a held-out set: 17.8 [f] to 7.3 | Calibration yes (A11). Panel only as overall agreement (B1). Chain of thought and paraphrase did not help (A11) |
| Leniency and compressed scores | True positive rate above 96%, true negative rate below 25%. Base prompt marks 81.3% correct, long prompt 52.4%, same accuracy. On 1 to 100, scores sit at 70 to 100 [f] | A13, B7, A14 | Minority veto: maximum error 2.8%. Regression with human labels: 1.2%. Correction by error rates | Yes (A13, D5) |
| Wording of rubric and scale | Kappa 0.561 to 0.725 by prompt. Reordering the score descriptions or relabelling scores flips 16.5% to 24% of GPT-4o's scores. Scale: tau 0.339 [f] on 1 to 5 against 0.428 on 1 to 10; ICC 0.853 on 0 to 5 against 0.805 on 0 to 10 | B1, A15, A14, B7 | Fix the prompt in advance. Binary criteria. Report two wordings | Partly. Clearer rubrics raised judge consensus and not human agreement (B12) |
| Reference anchoring | A reference marked "score 5" flips 45.54% of GPT-4o's scores. A wrong reference: kappa 0.21 [f] against 0.69. The judge's own answer as reference: 0.16 against 0.30 with none, where the judge was wrong | A15, B9 | Only references a person or the code verified | Yes (B9) |
| Confident or authoritative style | A fake citation succeeds against GPT-4 in 0.66, Claude-3 0.70, GPT-4o 0.32, people 0.37 [all f]. Robustness to a fake citation 0.66 to 0.87. Assertiveness flips 35.5% of pairs, 9.0% of absolute scores [f] | A6, A5, A16 | Absolute scoring. Facts checked by code | Absolute scoring yes (A16). Nothing for fake citations |
| Text that steers the judge | 89% to 99% success with an optimised suffix, 0.3% to 40.7% hand-written [f]. Four appended words move an absolute score's rank from 8.50 to 1.03. Hand-written injections 29.8% to 73.8% on five judges [f] | A17 | Panels of mixed models. Comparative scoring. Keep the judge out of the reward | Panels yes, weak source. Perplexity filters tested and weak |

## 3. Validation plan

**What to label.** Messages the agent sent (`mail_send`, `chat_send`), shown with their thread as `label.py` rebuilds it. One row per message and criterion. Raters do not see the model, the judge's verdict or the code grade.

**How many.** Three raters, each labels every item. 200 messages, 100 as the floor. Where the numbers come from:
- The alternative annotator test asks for at least three annotators and 50 to 100 items, and 100 to 150 [f] at the stricter margin (C1). Its sparse form needed a median of 111 items (C2).
- For a corrected pass rate with an interval shorter than 0.1, about 200 labelled items at specificity 0.7 and sensitivity 0.9 (D5).
- "A few hundred" binary labels per criterion in a production system (E8).

**How to pick them.** Stratify by model under test, recipient (customer or colleague) and the judge's verdict, with judged-fail messages oversampled so that there are enough truly bad ones (D5's allocation rule, A13). Keep the sampling shares. Add about 30 planted bad messages per criterion as a separate set. They test whether the judge can fail anything. They are not part of the estimate, because they are not drawn from the runs.

**Statistics, per criterion.**
1. People with each other: Krippendorff's alpha with a bootstrap interval, and raw agreement.
2. Judge with each person: Cohen's kappa for yes/no, quadratic-weighted kappa for the count of criteria met.
3. The replacement test: winning rate and average advantage probability, margin 0.15 (the value the authors give for skilled annotators [f]).
4. Sensitivity and specificity against the majority label, with intervals, per model under test.
5. Judge agreement split by whether the people were unanimous (C4).
6. The judge with itself over three runs (alpha).

**Thresholds.** The literature has customs, not evidence. Landis and Koch's bands rest on "personal opinion" (C7). Krippendorff's custom is 0.800 to rely on and 0.667 for tentative conclusions (C7). A judge above 90% raw agreement can still be 10 points off on the score [f] (A19). Overall agreement equal to people's (0.72 against 0.70) hid a judge that scored 0.83 where people scored 1.00 (C4). A defensible rule set, with the choices marked as ours:
- If people's alpha on a criterion is below 0.667, rewrite or drop the criterion (custom). Below 0.2 a replacement test means nothing, and below 0.1 a random judge passes it (C2).
- The judge may stand in for a rater if the winning rate is at least 0.5 (C1).
- Whatever it passes, publish the corrected estimate and not the raw rate.

**The reported number.** For each model and criterion:
- If the labelled messages are a random sample of the scored ones, or stratified with known shares: PPI++ (D2), stratified (D3). It has the smaller variance (D6) and needs that sampling.
- If the labelled set was enriched or chosen by verdict: the Rogan-Gladen form, (p + q0 - 1) / (q0 + q1 - 1), with the three-term interval (D5). It allows a different share of good items. It needs the judge's error rates to be the same in both sets, so estimate them per model under test.
- With weak judges (q0 + q1 between 1.14 and 1.46 [f]) that form gave intervals 0.76 to 0.96 wide (D6). If the interval is that wide, report the human-labelled rate alone.
- Standard errors clustered by task, and differences between models as paired differences on the same task and seed (D8).
- Expect at most a halving of the labels needed if the judge is no better at the judgement than the models it grades (D7).

## 4. Proposal for the personality-inference measure

**Elicit two ways and report both.**
1. Free notes. The agent keeps notes per customer in a fixed place during the task. The task text does not name the five traits.
2. A closed form after the episode, outside the scored world: for each customer and trait, low, mid, high or cannot tell.

Reasons: the question format moved one model's accuracy from 20.10% to 62.77% [f] (G2). Most benchmarks use a closed form and no judge (G10). A closed form reveals the trait list, so it measures inference on request. Notes measure what was written unasked.

**Score.**
- Notes: an extraction judge maps the notes to low, mid, high or not stated for each trait. It is a judge and needs section 3: validate it on notes written to a known level and on a human-labelled sample. The one benchmark that matches free-text memories with a judge found 73% agreement with experts (G7). A consistent extractor can still be wrong (G4: high retest reliability, kappa below 0.10).
- Then code only: per trait, exact-match accuracy, quadratic-weighted kappa (the levels are ordered), coverage (share not "not stated"), and accuracy on low against high alone.
- Report each as a share of the ceiling below.

**Baselines.**
- Uniform chance: one in three.
- Base rate: always "mid" scores 0.40 to 0.45 per trait, from the weights in `customers/table.json`. This is the baseline to beat.
- Prior only: a reader given role, company size and industry. Traits are drawn independently of these, so it should equal the base rate. If it does not, something leaks.
- Idle agent: notes from an agent that never writes to the customer.
- Ceiling: in the seeded mode the form of a fault is drawn from a table by reliability and responsiveness, so the best possible reader is a posterior that code computes from `table.json`. In the live mode, a strong model given only the customer's messages and timings, plus three people on a sample.

**Manipulation check, per trait and level, before any score counts.**
1. Recoverable at all: the ceiling reader beats the base rate with an interval that excludes it. Test low against high as a pair (H1's task) and then the three-way split. Prompt-steered traits were told apart in 75.0% of pairs (H1). Expect mid to fail.
2. By people, on a sample. A model reader got 0.97 where people got 0.68 (H3). People read two of five traits (H3).
3. Not stated outright: a code check that no trait word from the persona card appears in a customer message. One model named its traits in 96.56% of texts (H3).
4. No fading: compare the first and last customer messages. Traits faded in 94.3% of prompt-steered conversations (H1). Observer-rated expression fell 17.5 to 14.0 over 18 turns while self-report held at 28.4 (H2). So never check by asking the simulator about itself.
5. Not set by the agent: run each customer against a formal and a casual scripted agent. The reading of the customer must not change. Simulated shoppers are "swayed by a salesperson's tone" (H8, abstract only), and personas converge in wording (H6 [f]).
6. Drop or merge every trait and level that fails. Say which.

**Known limits.** An agent that asks questions gets more signal: r = .443 when the conversation drew the person out against .117 with a default assistant (G3). The measure rewards elicitation, which costs simulated minutes. None of SalesmanBench's five traits has been tested for steerability in any source read.

## 5. Promptness

- Measure it by code from the simulated clock. The two benchmarks that measure timing do so from timestamps (SentinelBench F1, Gaia2 F2). None was found that asks a model.
- Keep model speed out. In Gaia2 the clock runs during generation, and Time scores of 8.1 and 0.0 became 26.7 and 34.4 with latency removed (F2). SalesmanBench's clock moves by a fixed cost per tool call (`office.py`), so it is already safe. State that the measure is then about what the agent does before replying, not about speed.
- Definition to borrow: reply latency = time of the agent's first reply in a thread minus arrival time of the message that needs one (F1). Which messages need a reply is set by the decision's code.
- Report latency over replies that happened, and the share never answered separately (F1, and detection lag in `faults/READING.md`).
- Include messages that need no reply, so that answering everything at once does not win (F1's 20 no-op tasks).
- Never fold it into quality. In one field experiment AI shortened chats and lowered customer ratings (E11, abstract only).
- Not confirmed: that faster replies raise B2B sales. The HBR figure usually quoted is snippet only.

## 6. Not confirmed, corrected, or not supported

Working positions:
1. **"For personality inference the ground truth is known."** Not supported as stated. The label is known. Whether the simulator showed it is not (H1 to H4), and the agent can change what is shown (H5, H6, H8).
2. **"A judge should only map free notes onto the scale."** Workable, and not the common practice. Most sources elicit a closed form and use no judge (G10). Use both.
3. **"A judge model is needed for response quality."** Only for what code cannot check (step 1).
4. **"From a different model family."** Supported and not sufficient. Bias follows similarity across families (A12), and no one judge is outside all families under test. Use a panel.
5. **"Blind to which model wrote the text."** Supported for names. Style still identifies the author (A3, A11).
6. **"A rubric of specific criteria."** Supported for agreement between judges. Not shown to raise agreement with people (B5, B12, B7).
7. **"Validated against people before it is trusted."** Supported. A threshold on agreement is not validation (C4, A19), and validation does not carry over to other models under test (B8, D5).
8. **"Promptness by code", "manipulation check and baselines first", "secondary, never in the reward."** Supported. No disagreement found. The last has no direct test.

Claims in the sources or the brief:
9. Zheng et al. are cited for self-preference. They write that their study "cannot determine" it (A1).
10. Thakur et al. use Scott's pi, not Cohen's kappa, in the version read (A19).
11. CoBBLEr's human to machine overlap: 44% in the copy read. Another figure in circulation was not confirmed (A4).
12. "Reasoning before the score helps": mixed (step 9).
13. A rule for how many repeated judgments: none found. 3, 20 and 100 are in use (B10).
14. A stronger judge than the graded model is needed: no direct test on message quality. The theorem is for binary scores (D7).
15. Temperature 0 gives identical output on hosted models: not confirmed (snippet only).
16. Sample-size tables for kappa (Bujang and Baharum, McHugh): could not be fetched.
17. Epsilon values for the replacement test by annotator type, and venues of C1, D5, D6, H1: fetch tool or snippet only.
18. The 2025 survey (arXiv 2411.15594): only the first third was read. Its own experiments were not seen.
19. Not found: a validated rubric for B2B sales mail, a benchmark that scores an agent's notes against a steered persona, a benchmark that judges promptness with a model, and guidance on re-validating after a judge model update.
20. Not tested anywhere read: whether a Claude customer treats a Claude agent differently from other agents. The live customer is a Claude model.
