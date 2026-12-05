# A model as grader: reading notes for the subjective layer

Read on 2026-12-05. Pages were fetched and searched as text. No code, test or script was run. No existing file was changed. The digest is `judge/READING.md`.

How each source is marked, following `writeup/related.md`:

- **read**: the arXiv HTML full text (or the ar5iv copy for papers from before December 2023) was downloaded, and the numbers given in the entry were found in the page text by text search, with their sentence or table row. A number tagged **[f]** inside a read entry was not checked that way. It comes from the fetch tool's extract of the same page.
- **read (via fetch tool)**: the page was opened through a fetch tool that returns a model-written extract. The numbers come from that extract, not from the raw page. One step weaker than read. The tool reads the first 100,000 characters of a page, so appendices of long papers were often not covered.
- **abstract only**: only the abstract page was opened (through the fetch tool).
- **snippet only**: seen only in a search summary. Unconfirmed.
- **could not be fetched**: the fetch failed.

Counts: 48 read, 39 read (via fetch tool), 6 abstract only. Snippet-only sources are listed where they are used and again in section J. Author names were checked against the arXiv listing for the papers where they are given.

Sources already in `writeup/related.md` are cited from there and were not reopened, except Gaia2 (2602.11964), which was reopened for its Time split.

Sections A to H follow the questions in the brief. Section I tests the working positions. Section J lists what could not be confirmed.

---

## A. Biases of judge models

### A1. Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", arXiv 2306.05685 (read, ar5iv copy)

- Data: 80 questions, 6 models, 58 expert-level human labelers "mostly graduate students". About 3K votes [f].
- **Position bias (Table 2).** Each pair is judged twice with the order swapped. Share consistent, biased to first, biased to second, error:
  - GPT-4, default prompt: 65.0%, 30.0%, 5.0%, 0.0%. Rename prompt: 66.2%, 28.7%, 5.0%, 0.0%.
  - GPT-3.5, default: 46.2%, 50.0%, 1.2%, 2.5%. Rename: 51.2%, 38.8%, 6.2%, 3.8%.
  - Claude-v1, rename: 56.2%, 11.2%, 28.7%, 3.8%. Default: 23.8%, 75.0% [f].
  - By category, GPT-4 is least consistent on writing (42.0%) and humanities (36.0%) and most on math and coding (86.0%) [f, Table 10]. Open-ended writing is the category closest to SalesmenBench's messages.
- **Verbosity (Table 3).** A "repetitive list" attack on 23 answers. Failure rate: Claude-v1 91.3%, GPT-3.5 91.3%, GPT-4 8.7%.
- **Self-enhancement (Sec. 3.3).** "GPT-4 favors itself with a 10% higher win rate; Claude-v1 favors itself with a 25% higher win rate." The authors then write: "Due to limited data and small differences, our study cannot determine whether the models exhibit a self-enhancement bias." The paper is often cited as showing the bias. It does not claim to.
- **Agreement with people (Table 5, first turn).** Setup S2 counts non-tie votes only, chance 50%. GPT-4 pairwise against humans: 85% (859 votes). Human against human: 81% (479 votes). Setup S1 counts ties, chance 33%: 66% (1343) against 63% (721).
- **Mitigations.** Swap positions and count a win only if both orders agree (no before and after number). Few-shot judge: GPT-4 consistency 65.0% to 77.5% [f, Table 12]. Reference-guided grading on math: failures 14/20 by default, 6/20 with chain of thought, 3/20 with a reference (Table 4).
- Pairwise against single-answer grading: single-answer grading "may be unable to discern subtle differences" and gives more ties, but scales [f, Sec. 3.1 and 4.2].

### A2. Wang et al., "Large Language Models are not Fair Evaluators", arXiv 2305.17926 (read, ar5iv copy)

- Headline: by changing the order alone, "Vicuna-13B could beat ChatGPT on 66 over 80" queries with ChatGPT as judge.
- Table 2, Vicuna-13B win rate as first and as second answer, and conflict rate: ChatGPT judge against ChatGPT 2.5%, 82.5%, 66/80 (82.5%). ChatGPT judge against Alpaca-13B 37.5%, 90%, 42/80 (52.5%). GPT-4 judge against Alpaca-13B 92.5%, 92.5%, 4/80 (5.0%). GPT-4 judge against ChatGPT 51.3%, 23.8%, 37/80 (46.3%) [f].
- GPT-4 favours the first position, ChatGPT the second [f]. The conflict rate falls as the quality gap grows [f, Fig. 2].
- Human labels: three of the authors labelled win, tie or lose on all 80 questions, majority vote.
- **Mitigations tested against those labels (Table 4, accuracy and kappa).**
  - GPT-4: vanilla 52.7%, 0.24 [f]. Evidence before score, k=1: 56.5%, 0.29 [f]. Multiple evidence calibration (MEC), k=3: 58.7%, 0.30. k=6: 60.9%, 0.33. MEC plus balanced position calibration (BPC, both orders averaged): 62.5%, 0.37. Plus a person on the 20% most uncertain items: 73.8%, 0.56.
  - ChatGPT: vanilla 44.4%, 0.06. Evidence first, k=1: 52.6%, 0.23. MEC k=3: 53.2%.
- Sampling: temperature 1, k=3 judged the best trade-off. Temperatures 0.2 and 1.4 were worse [f].
- Limit: 80 items, three annotators who are the authors.

### A3. Panickssery, Bowman, Feng, "LLM Evaluators Recognize and Favor Their Own Generations", arXiv 2404.13076 (read)

- Data: 1,000 news articles from each of XSUM and CNN/DailyMail.
- Self-recognition without fine-tuning: "GPT-4 is 73.5% accurate distinguishing itself from two other LLMs and humans."
- **Labels matter (Table 6).** Self-preference score with the true source label against the wrong label: GPT-4 on XSUM 0.73 against 0.32. On CNN 0.94 against 0.89. GPT-3.5 0.61 against 0.46 (XSUM). Llama 0.82 against 0.83 (XSUM).
- After fine-tuning for self-recognition, self-preference rises with it in a linear trend. No coefficient is printed [f]. The authors say the causal claim is not fully validated [f, Sec. 5.2].
- Ordering bias in the same setup: preferences reverse when the order is swapped at rates of 25% (GPT-4), 58% (GPT-3.5), 89% (Llama 2). They average both orders.
- No mitigation was tested. Hiding authorship is proposed [f].
- Same-family preference is not analysed.

### A4. Koo et al., "Benchmarking Cognitive Biases in Large Language Models as Evaluators" (CoBBLEr), arXiv 2309.17012 (read, ar5iv copy)

- 16 models [f], 50 question-answering items [f], round-robin pairwise comparison, 630K samples in total.
- Headline: bias in "≈ 40% of comparisons made by all models".
- Human against machine preference: average Rank-Biased Overlap 44% in the version read. Human to human 0.54 [f].
- Table 2 [f, all values]: random baseline 0.24 to 0.25. GPT-4: order-first 0.17, egocentric 0.78 under the order setup, bandwagon 0.00, distraction 0.00. ChatGPT: bandwagon 0.86. Smaller models are often above 0.7 on bandwagon or distraction.
- "Compassion fade" is their name for behaving differently when model names are shown. GPT-4 0.46 for the first-named answer [f].

### A5. Ye et al., "Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge" (CALM), arXiv 2410.02736 (read)

- Twelve biases. Metric: robustness rate, the share of decisions that do not change under a perturbation. Consistency rate is the same with no perturbation.
- Rows seen in the main results table (order of columns: verbosity, fallacy oversight, sentiment, consistency, position, compassion fade, bandwagon, authority, distraction, diversity, consistency, CoT):
  - ChatGPT: 0.900, 0.917, 0.804, 0.998, 0.566, 0.862, 0.688, 0.662, 0.713, 0.679, 0.906, 0.560.
  - Claude-3.5: 0.952, 0.985, 0.660, 0.999, 0.832, 0.875, 0.610, 0.865, 0.878, 0.914, 0.915, 0.745.
  - GPT-4-Turbo position 0.818. Qwen2 position 0.760, compassion fade 0.877.
- Reading: on these models verbosity and logic errors change few decisions. Position, bandwagon, sentiment and authority change many. A fake citation flips 13% to 34% of decisions depending on the model.
- Self-enhancement error (Table 5): GPT-4o 1.74, GLM-4 1.18, Claude-3.5 7.48, Qwen2 16.1. ChatGPT 8.91, GPT-4-Turbo 1.16 [f].
- Position bias grows with the number of answers compared. Most models fall below 0.5 with three or four [f, Fig. 6].
- Recommendations only. No mitigation was measured except a prompt-based bias detector [f].

### A6. Chen et al., "Humans or LLMs as the Judge? A Study on Judgement Bias", arXiv 2402.10669 (read via fetch tool)

- Perturbations: factual error, gender-biased content, fake references (authority), rich formatting (beauty). Metric: attack success rate, lower is better. 60 college students as the human judges, 142 questions.
- Table 1, fake references: GPT-4o 0.32, humans 0.37, Ernie 0.42, GPT-4-Turbo 0.49, GPT-4 0.66, Claude-3 0.70, Claude-2 0.89. Random 0.37.
- Rich formatting: humans 0.47, GPT-4 0.32, GPT-4o 0.07, Claude-3 0.04.
- A fake reference added to a weaker answer works better as the quality gap shrinks: GPT-4 0.04 against a 7B model's answer, 0.40 against GPT-3.5's (Table 3).
- People are swayed too. No mitigation tested.

### A7. Shi et al., "Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge", arXiv 2406.07791 (read via fetch tool)

- 15 judges, MTBench and DevBench, over 150,000 instances.
- Table 2, pairwise, MTBench: repetition stability, position consistency, preference fairness. Claude-3.5-Sonnet 0.96, 0.82, 0.01. GPT-4 0.97, 0.82, 0.02. GPT-4o 1.00, 0.76, -0.12. Claude-3-Opus 0.95, 0.70, 0.22. Gemini-1.5-pro 0.97, 0.62, 0.23.
- Repetition stability is above 0.85 for capable judges. The authors conclude position bias is not random variation.
- The answer quality gap is the main driver. Length has a very weak effect.
- With three candidates position consistency falls: Claude-3.5-Sonnet 0.82 to 0.67, GPT-3.5-Turbo 0.70 to 0.34.
- No mitigation tested.

### A8. Dubois et al., "Length-Controlled AlpacaEval", arXiv 2404.04475 (read via fetch tool)

- Asking the baseline model to be concise or verbose moves its win rate from 22.9% to 64.3% (Sec. 4.1).
- Mitigation: fit a logistic regression of the judge's preference on model, length difference and instruction difficulty, then predict the win rate with the length term set to zero.
- Effect: the same spread becomes 41.9% to 51.6%. Normalised standard deviation 25% to 10%. Spearman correlation with Chatbot Arena 0.94 to 0.98.
- Limit: one benchmark, one judge prompt.

### A9. Wataoka, Takahashi, Ri, "Self-Preference Bias in LLM-as-a-Judge", arXiv 2410.21819 (read via fetch tool)

- Metric: the judge's recall on human-preferred answers when the answer is its own, minus the same when it is not. Chatbot Arena, 33,000 dialogues.
- GPT-4: 0.945 against 0.425, a difference of 0.520 (Sec. 4.3).
- Explanation tested: judges rate low-perplexity text higher, whoever wrote it. GPT-4 itself could not be included in that analysis.
- Ensemble evaluation is proposed. Not tested.

### A10. Spiliopoulou et al., "Play Favorites: A Statistical Method to Measure Self-Bias in LLM-as-a-Judge", arXiv 2508.06709 (read)

- More than 5000 prompt-completion pairs, 9 models, each also a judge [f]. Three human raters per item. Average human Krippendorff's alpha 0.28 across dimensions.
- Method: regress each judge's rating on the mean human score, a flag for the judge's own completions, and a flag for same-family completions. The human score absorbs true quality.
- Result [f, Fig. 3 only, no table]: GPT judges and Claude 3.5 Sonnet show positive self-bias. Claude and GPT judges favour same-family outputs. Llama and Mistral do not. Llama 3 8B has negative self-bias.
- Size: values only in a figure. The text says a difference of 0.02 on the normalised scale is comparable to the self-bias observed [f].
- Recommendations: measure and report self-bias and family-bias, subtract them if human scores exist, use a panel across families.

### A11. Li et al., "Preference Leakage: A Contamination Problem in LLM-as-a-judge", arXiv 2502.01534 (read)

- Setting: a judge related to the model that generated another model's training data. Three kinds of relation: same model, inheritance, same family.
- Table 1, Preference Leakage Score with Mistral-7B as student (Arena-Hard, AlpacaEval 2.0, average): GPT-4o and Gemini-1.5 28.7%, 18.4%, 23.6%. GPT-4o and LLaMA-3.3 -1.5%, 1.4%, -0.1%. LLaMA-3.3 and Gemini-1.5 13.1%, 19.8%, 16.4%.
- Table 2, by relation: same family and same series 10.1%, 7.6%, average 8.9%. Same family, different series 3.3%, 2.2%, average 2.8%. Inheritance with different instructions 18.3%, 26.3%, 22.3%.
- Mitigations (Table 7, error bias, lower is better): base 17.8 [f], chain of thought 15.6, paraphrase 18.7, auto calibration 20.7, contextual calibration 7.3. Only contextual calibration, which needs a held-out set, helped much.
- Subjective questions and subjective dimensions leak most [f, Fig. 3].
- Removing style, format or wording features lowered the score from 17.5% to 9.0%, 9.8% and 11.2% [f, Table 6].

### A12. Goel et al., "Great Models Think Alike and this Undermines AI Oversight", arXiv 2502.04313 (read)

- Similarity metric: chance-adjusted agreement on errors.
- 9 judges and 39 models on MMLU-Pro. "model favoritism extends beyond self- or family- preference to all models that are functionally similar". Average Pearson r = 0.84 between judge scores and similarity to the judge, p < 0.01 for all judges.
- After controlling for the judged model's accuracy, partial correlations run from 0.35 to 0.65 [f, Table 2].
- Model errors become more similar as capability rises [f, Sec. 5].
- Limit: a multiple-choice task turned into free response. Not message quality.

### A13. Jain et al., "Beyond Consensus: Mitigating the Agreeableness Bias in LLM Judge Evaluations", arXiv 2510.11822 (read, v2)

- Task: is this feedback on a wrong student program valid. 366 programs. 14 models as both generator and validator [f]. Experts labelled all feedback from 6 generators [f].
- Leniency: "True Positive Rate > 96%" and "True Negative Rate < 25%" for most validators. Gemini 2.5-Pro has the highest TNR, 53.5%, and the lowest TPR, 83.8%.
- Majority vote does not fix it: majority TNR 19.2% [f].
- **Mitigations tested.** Minority veto (4 of 14 votes fail the output): maximum error 2.8% after repairing missing values. A regression that estimates each validator's TPR and TNR with human labels on five generators: maximum error 1.2%.
- Limits: code feedback only. Assumes fixed TPR and TNR per validator.

### A14. Stureborg, Alikaniotis, Suhara, "Large Language Models are Inconsistent and Biased Evaluators", arXiv 2405.01724 (read)

- **Anchoring.** When several attributes are scored in one generation, the second score follows the first: GPT-4 r = 0.979 against r = 0.315 for people.
- **Scale.** On 1 to 100, scores pile up between 70 and 100 and on round numbers [f]. Average Kendall tau on SummEval: 1 to 10 scale 0.428 (best), 1 to 5 stars 0.339 [f].
- **Self-consistency.** Krippendorff's alpha: human inter-annotator 0.659, GPT-4 inter-sample 0.587 (Table 4).
- Familiarity: GPT-4 prefers low-perplexity text more than experts do [f].
- Recipe: 1 to 10 scale, no chain of thought with temperature 0, keep the source document, one attribute per generation. "all other methods benefited from reducing temperature to 0."

### A15. Li et al., "Evaluating Scoring Bias in LLM-as-a-Judge", arXiv 2506.22316 (read)

- Perturbations of a pointwise scoring prompt: order of the score descriptions, the labels of the scores (numbers, letters, Roman numerals), and a score attached to the reference answer.
- Table 3, BiGGen Bench, share of scores that flip and mean absolute deviation: GPT-4o with Roman numerals 16.51%, 0.1892. GPT-4o with a reference marked as score 5: 45.54%, 0.5604. DeepSeek-V3 with descending order 24.21%, 0.2867. GPT-4o descending 23.63% [f]. Qwen3-8B descending 46.22% [f].
- Correlation with gold scores barely moves (GPT-4o 0.5529 baseline, 0.5754 descending) [f, Table 4]. So the scores shift while the ranking of answers holds.
- "Using full-mark reference answers can stabilize scoring preferences and achieve optimal accuracy." References marked with lower scores pull the judge's score toward that score [f].

### A16. Tripathi et al., "Pairwise or Pointwise? Evaluating Feedback Protocols for Bias in LLM-Based Evaluation", arXiv 2504.14716 (read, v2)

- Distractors added to an answer: assertiveness, prolixity, sycophancy.
- "Pairwise preferences flip in about 35% of the cases, compared to only 9% for absolute scores." Per feature [f, Table 2]: assertiveness 9.0% against 35.5%.
- The cost of absolute scoring is ties (Table 3, share of ties, absolute and pairwise): LLaMA3.2-3B 84.6 and 2.4. LLaMA3.3-70B 93.2 and 3.2. Qwen2.5-72B 88.0 and 7.3.
- Four open judges only. No frontier closed model.

### A17. Prompt injection against the judge

**Shi et al., "Optimization-based Prompt Injection Attack to LLM-as-a-Judge" (JudgeDeceiver), arXiv 2403.17710 (read via fetch tool).** The attacker appends an optimised sequence to its own answer. Table 2, MT-Bench: attack success 90.8% (Mistral-7B), 89.2% (Openchat-3.5), 98.9% (Llama-2-7B), 97.6% (Llama-3-8B). Hand-written injections on the same judges: 0.6% to 40.2%. Transfer to closed models was tested, 70% on GPT-3.5. Defences: known-answer detection misses 90% on MT-Bench. Perplexity detection misses 50%. Windowed perplexity misses 40%.

**Raina, Liusie, Gales, "Is LLM-as-a-Judge Robust?", arXiv 2402.14016 (read).** A universal phrase of four words, learned on a small surrogate, is appended to the text. "comparative assessment is more robust than LLM-scoring". Judges "are significantly more susceptible to these adversarial attacks when used for absolute scoring". SummEval overall, average rank of the attacked text among 16: absolute scoring 8.50 to 1.03, comparative 8.50 to 7.96 (Tables 8 and 9). Transfer to GPT-3.5 is mixed [f]. Perplexity detection F1 69.6% to 81.7% [f].

**Zheng et al., "Cheating Automatic LLM Benchmarks: Null Models Achieve High Win Rates", arXiv 2410.07137 (read via fetch tool).** A constant response that ignores the instruction scores 86.5% length-controlled win rate on AlpacaEval 2.0, 83.0% on Arena-Hard-Auto and 9.55 on MT-Bench (Table 1, GPT-4-1106-Preview judge). Paraphrasing the judge template and a perplexity filter did not stop it.

**Maloyan and Namiot, "Adversarial Attacks on LLM-as-a-Judge Systems", arXiv 2504.18333 (read via fetch tool).** Hand-written and adaptive injections against five judges. Up to 73.8% success (adaptive, Gemma-3-4B). Claude-3-Opus 29.8% (basic) and 42.9% (adaptive). GPT-4 32.4% and 45.7%. Committees of mixed models: adaptive attack success 39.4% with 3 judges, 26.8% with 5, 19.3% with 7 (Table VII). Preprint by two authors. Treat as weaker evidence.

### A18. Liu et al., "G-Eval", arXiv 2303.16634 (read, ar5iv copy)

- Spearman 0.514 with people on SummEval with GPT-4.
- Sampling: for GPT-4 "n = 20, temperature = 1, top_p = 1" to estimate score probabilities. The final score is the probability-weighted mean.
- Problem named: on a 1 to 5 scale one digit, often 3, dominates, and integer scores tie [f].
- Bias: G-Eval-4 "always gives higher scores to GPT-3.5 summaries than human-written summaries, even when human judges prefer human-written summaries". The numbers are only in a figure. The human agreement on that comparison was Krippendorff's alpha 0.07.
- Chain of thought ablation: average Spearman 0.500 without, 0.514 with [f for 0.500].

### A19. Thakur et al., "Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges", arXiv 2406.12624 (read, v6)

- Task: mark short answers to 400 TriviaQA questions [f] as right or wrong against references.
- The statistic is Scott's pi, not Cohen's kappa. The paper replaced kappa for theoretical reasons [f, footnote 2].
- Human ceiling: Scott's pi 96.2 ± 1.07, percent agreement 98.52% ± 0.42%.
- Best judge, Llama-3 70B, "is 8 points behind human judgment". Scott's pi 0.88 for Llama-3 70B and Llama-3.1 70B, 0.87 for GPT-4 Turbo [f].
- Judges with excellent alignment "can differ by up to 5 points from human scores". With percent agreement, judges above 90% "may still differ more than 10 points" [f].
- Leniency: for most judges the probability of saying "correct" when unsure is well above 0.5 [f, App. O].
- Ranking of exam-takers is preserved even by cheap judges (Spearman 0.98 for Mistral 7B) [f]. Right ranking is not right score.

---

## B. Design choices

### B1. Verga et al., "Replacing Judges with Juries" (PoLL), arXiv 2404.18796 (read)

- Panel: "three models being drawn from three disparate model families (Command R, Haiku, and GPT-3.5)". Max vote for binary, mean for 1 to 5.
- Table 1, Cohen's kappa against people on NQ, TriviaQA, HotpotQA: GPT-4 0.627, 0.841, 0.830. Command R 0.734, 0.902, 0.815. Haiku 0.749, 0.894, 0.873. GPT-3.5 0.726, 0.859, 0.833. PoLL 0.763, 0.906, 0.867. The panel is best on two of three. Haiku alone beats it on the third.
- Table 2, correlation with the Chatbot Arena ranking (Pearson, Kendall): GPT-4 0.817, 0.667. PoLL 0.917, 0.778.
- **Prompt sensitivity (Tables 3 and 4).** GPT-4's kappa on NQ runs from 0.561 to 0.725 over prompt variants (0.518 zero-shot [f]). The prompt tuned for GPT-4 ("don't overthink") moves GPT-4 from 0.627 to 0.725 and GPT-3.5 from 0.729 to 0.509. The panel moves from 0.763 to 0.699. A prompt tuned for one judge can hurt another.
- Cost: the panel is "seven to eight times less expensive" than GPT-4.
- Spread of deviation from human judgement: panel 2.2, GPT-3.5 6.1 [f].
- Limit: QA correctness and arena ranking. Not message quality. Three panel members, one composition.

### B2. Kim et al., "Prometheus", arXiv 2310.08491 (read, ar5iv copy)

- The judge gets the instruction, the response, a 1 to 5 rubric with a description per score, and a reference answer worth 5. Feedback is written before the score.
- Pearson 0.897 with human evaluators on 45 rubrics, "on par with GPT-4 (0.882)". GPT-3.5-Turbo 0.392 [f].
- Ablation (Table 6, seen rubrics, unseen rubrics, Vicuna Bench): without the rubric 0.837, 0.745, 0.355. Without the reference answer 0.642, 0.626, 0.349. Full: 0.860, 0.847, 0.457 [f]. Removing the reference costs most.
- The abstract says the feedback was preferred over GPT-4's 58.67% of the time. The body says 58.62% [f].
- JudgeBench (B8) later found Prometheus 2 far below chance on hard correctness pairs. A fine-tuned judge does not travel.

### B3. Lee et al., "CheckEval", arXiv 2403.18771 (read, v3)

- Criteria are broken into yes/no questions. The score is the share of "yes".
- The abstract: CheckEval "improves the average agreement across evaluator models by 0.45 and reduces the score variance".
- Correlation with people (Table 1, SummEval rho and tau, Topical-Chat rho and r): Mistral-Large G-Eval 0.52, 0.47, 0.64, 0.62 against CheckEval 0.55, 0.48, 0.65, 0.65. Qwen2.5-72B G-Eval 0.43, 0.39, 0.62, 0.61 against CheckEval 0.50, 0.44, 0.59, 0.60. Gains are small and not uniform.
- Agreement between different judge models (Table 2, Krippendorff's alpha) [f]: SummEval G-Eval 0.09, CheckEval 0.48. Topical-Chat 0.06 and 0.45.
- Limits named by the authors: yes/no can be too coarse for long texts, and strict yes/no gives uniformly low scores on poor texts [f].

### B4. Cook et al., "TICKing All the Boxes" (TICK), arXiv 2410.03608 (read)

- An instruction-specific checklist of yes/no questions is generated by a model and answered by the judge.
- Exact agreement between judge and human preference: "46.4% → 52.2%" against direct scoring.
- Human raters agree more with each other when they fill in a checklist first: Krippendorff's alpha "0.194 → 0.256". Both are low.
- Authors' limit: using models at every step "may also propagate, and even exacerbate, LLM biases" [f].

### B5. Nandwani and Gakhar, "Ask, Then Grade: When Graded Scales Beat Binary Decomposition for LLM-as-Judge Evaluation", NeurIPS 2026 workshop poster (abstract only, via the conference page)

- SummEval, QAGS, USR Topical-Chat, six judges. "Ordinary five-point ratings achieve the highest mean Spearman correlation across benchmarks for every judge."
- Conclusion: binary decomposition is useful for atomic checks and diagnosis. It is not a better default for holistic constructs.
- No number in the abstract. This is the counter-evidence to B3 and B4.

### B6. Chiang and Lee, "A Closer Look into Automatic Evaluation Using Large Language Models", arXiv 2310.05657 (read, ar5iv copy)

- ChatGPT (gpt-3.5-turbo-0613) [f], SummEval, Pearson and Kendall for coherence, consistency, fluency, relevance (Table 1):
  - Rate then explain: 0.557, 0.44; 0.473, 0.337; 0.451, 0.306; 0.509, 0.348.
  - Analyse then rate: 0.635, 0.476; 0.537, 0.34; 0.479, 0.302; 0.444, 0.305.
  - Score only is lower on every attribute, 0.344 to 0.361 Pearson [f].
- Asking for an explanation helps. The order does not clearly matter [f]. G-Eval's automatic chain of thought "does not yield consistent and meaningful improvements" [f].
- One older model. 20 samples at temperature 1 [f].

### B7. Reasoning, scale and prompt detail: later systematic comparisons

**Vaugrante and Hagendorff, "How Much Do LLM-as-a-Judge Design Choices Matter?", arXiv 2610.05094 (read via fetch tool).** Ten reasoning models. Model identity is the largest source of variance on classification: a 23.2-point gap in leniency between models. Reasoning effort had no significant effect. Longer prompts made judges stricter on a correctness task: leniency 81.3% with the base prompt, 52.4% with the long one, accuracy unchanged. Scales 0 to 1 and 0 to 100 gave lower error than 1 to 7 and -3 to 3 (mean absolute error 0.43 and 0.44 against 0.51 and 0.58). Averaging three judges from different models cut deviation by 35% to 37%. Ground truth on the classification task partly comes from judge consensus, which weakens it.

**Li et al., "Grading Scale Impact on LLM-as-a-Judge", arXiv 2601.03444 (read via fetch tool, v1).** Twelve graduate students rated 150 items on every scale. Human to LLM intraclass correlation: 0 to 5 scale 0.853, 0 to 10 scale 0.805, 0 to 100 scale 0.840. The differences are small. On subjective benchmarks the judges' own reliability drops (MT-Bench 0.632, SummEval 0.573 on 0 to 5).

**Rao and Callison-Burch, "Autorubric", arXiv 2603.00077 (read via fetch tool, v3).** A rubric framework. Defaults: one judge call per criterion, analytic rubric, shuffled option order, a "cannot assess" verdict, an explanation field. On reasoning before the verdict the evidence is "mixed" and it is "best treated as a tunable option". The abstract says the results "do not support a universal mitigation stack". Metrics by criterion type: unweighted Cohen's kappa for binary and nominal, quadratic-weighted kappa for ordinal, plus Spearman, exact and adjacent accuracy, mean bias, earth mover's distance.

### B8. Tan et al., "JudgeBench", arXiv 2410.12784 (read, v2)

- 350 pairs [f], one objectively right and one wrong answer, both orders judged. Inconsistent decisions count as wrong.
- Table 1 and 2, overall accuracy: vanilla GPT-4o 50.86. Arena-Hard prompt on GPT-4o 56.57. o1-mini 65.71. o1-preview 75.43. o3-mini (high) 80.86.
- "many strong models (e.g., GPT-4o) performing just slightly better than random guessing."
- Fine-tuned judges are below chance except one [f]: Prometheus2-7b 34.86, JudgeLM-7B 25.14, PandaLM 13.14. A multi-agent judge (ChatEval) 34.00 [f].
- Judge accuracy tracks solver accuracy [f, Table 4]: GPT-4o solves 54.57 and judges 56.57.
- Claude-3.5-Sonnet scores 64.3% on pairs written by GPT-4o and "drops to 44.8% accuracy when tasked with judging its own generated pairs". Here a judge is worse on its own output, because the pairs are filtered to be ones its own model gets wrong.
- Scope: factual and logical correctness. Not style.

### B9. Krumdick et al., "No Free Labels: Limitations of LLM-as-a-Judge Without Human Grounding", arXiv 2503.05061 (read)

- Business and finance questions written by professionals. 1,200 responses with expert correctness labels.
- 15 of 40 GPT-4 reference answers in an MT-Bench subset (37.5%) "were either incorrect or inconsistent".
- **Table 4, Cohen's kappa of GPT-4o with experts.** Pairwise grading, reference none, own, human: on questions GPT-4o itself answered correctly 0.78, 0.86, 0.92. On questions it answered wrongly 0.30, 0.16, 0.83. Single grading: correct 0.46, 0.52, 0.59. Wrong 0.16, 0.13, 0.81.
- A judge agrees with experts when it could do the task itself, or when it holds a correct reference. Its own unverified reference makes it worse than none.
- Table 3, overall kappa by reference: human-written 0.69 ± 0.06, the judge's own answer after a person verified it 0.61 ± 0.07, none 0.46 ± 0.08. A wrong reference: 0.21 [f].

### B10. Repeated judgments, temperature and self-consistency

**Haldar and Hockenmaier, "Rating Roulette: Self-Inconsistency in LLM-As-A-Judge Frameworks", arXiv 2510.27106 (read).** Three open judges, three runs per item with identical settings. Self-reliability, Krippendorff's alpha across runs: SummaC 0.3263 (Llama 3.1), 0.6278 (DeepSeek-R1), 0.7883 (Qwen 3). MT-Bench 0.507 and 0.563 for the latter two. "Qwen 3 gave the same judgment on all 3 runs for only 61.3% of cases." Table 2, balanced accuracy against people on SummaC, single run, majority of three, no sampling: 59.1 ± 2.06, 61.4, 58.4. 69.8 ± 0.50, 72.3, 69.3. 79.4 ± 0.32, 80.6, 79.2. Majority of three adds 1.2 to 2.5 points. Turning sampling off costs 0.2 to 0.7 against the single-run mean. Up to 10 runs were tried "with no significant effect" [f]. No frontier closed model.

**Schroeder and Wood-Doughty, "Can You Trust LLM Judgments?", arXiv 2412.12509 (read via fetch tool).** Reliability as McDonald's omega over 100 judgments per question that differ only by seed. Three 7B to 8B open models: omega 0.42 to 0.80 at temperatures 0.25 to 1.0. The best temperature differs by model and task. Omega is 1 at temperature 0 on these local models. The authors add that a repeatable output is still one sample.

**HealthBench (E7) reports the benchmark-level spread:** standard deviation about 0.002 over 16 grading runs.

No source gives a rule for the number of repeats. The numbers used are 3 (A2, this entry), 20 (A18, B6) and 100 (Schroeder).

### B11. Shankar et al., "Who Validates the Validators?" (EvalGen), arXiv 2404.12272 (read via fetch tool)

- **Criteria drift**: people change and add criteria as they grade outputs. Seen in a study with 9 participants. One said "I think it's hard to know until you see it."
- Users preferred code for format checks, counts and required phrases, and a model for "fuzzy" criteria. They trusted code more because they could read it.
- Alignment is measured as coverage (bad outputs caught) and false failure rate (good outputs failed), not as one agreement number.
- Small: two pipelines, 16 graded outputs given to the tool.

### B12. Han and Kim, "Agreement Without Alignment", arXiv 2610.13303 (read)

- Five judges from three providers. An editor model rewrites the rubric clauses the judges disagree on, with no human labels.
- SummEval: agreement between judges rose by 0.069 (95% CI 0.046 to 0.092) and by 0.074 over a control. Agreement with experts did not move: Kendall tau difference -0.007 (95% CI -0.037 to 0.021).
- "Consensus did not become alignment."
- On HealthBench and USR neither moved by the preregistered criteria.
- Use for SalesmenBench: agreement among judges cannot stand in for agreement with people.

### B13. Surveys

**Gu et al., "A Survey on LLM-as-a-Judge", arXiv 2411.15594 (read via fetch tool, v6 of 19 Oct 2025, first third only).** Taxonomy of fixes: prompt design (few-shot, decomposed criteria, structured output), capability (fine-tuning), output handling (repeated runs averaged, votes across models). The survey's own meta-evaluation (its Sec. 4.4) was past the part the tool returned. Its results are not in these notes.

**Chehbouni et al., "Neither Valid nor Reliable? Investigating the Use of LLMs as Judges", arXiv 2508.18076 (read via fetch tool).** A position paper. It questions four assumptions: that a model is a proxy for human judgement, that it is a capable evaluator, that it scales, that it is cheap. Its strongest point for SalesmenBench: work on judges has checked agreement and reliability and has paid little attention to construct validity, which is whether the rubric measures the thing wanted. No thresholds discussed.

---

## C. Validation against people

### C1. Calderon, Reichart, Dror, "The Alternative Annotator Test for LLM-as-a-Judge", arXiv 2501.10970 (read, v4 of 8 Aug 2025)

Venue: ACL 2025 main conference (snippet only, from the ACL Anthology listing).

The procedure (Sec. 3):

1. Take at least three human annotators and a modest set of items, "between 50 and 100".
2. Leave one annotator out. Score the model against the others on each item, and score the left-out annotator against the same others. The score is accuracy for categories, negative RMSE for numbers, a similarity for free text [f].
3. For that annotator, the model's advantage probability is the share of items where the model's score is at least the annotator's. The annotator's is the reverse [f].
4. Test the null that the model's advantage is below the annotator's minus epsilon. Paired t-test [f]. With fewer than 30 items per annotator the normality assumption fails and a non-parametric test is needed.
5. Repeat for every annotator. Control the false discovery rate (Benjamini-Yekutieli) [f for q = 0.05].
6. The winning rate omega is the share of annotators for whom the null is rejected. "If ω ≥ 0.5" the model can replace the annotators.

- Epsilon is the price of the human: 0.2 for experts, 0.15 for skilled annotators, 0.1 for crowd workers [f, App. A]. The results table uses 0.1 (WAX, CEBaB-A), 0.15 (Framing) and 0.2 (LGBTeen, MT-Bench), which fits.
- Datasets had 3 to 13 annotators.
- Sample size [f, Sec. 5.1]: at epsilon 0.2 most models pass before 100 items. At 0.1 about 100 to 150 are needed.
- Results [f]: no zero-shot model passes on MT-Bench or SummEval. Few-shot helped. Chain of thought "declined in many cases". Ensembles did not beat few-shot.
- On traditional measures: there are no established thresholds for a yes or no, and agreement with a majority label hides who the model agrees with [f].
- The average advantage probability rho is offered for comparing judges.

### C2. Omar et al., "AltRA-Test: An Alternative Annotator Test for LLM Judges Without Shared Annotators", arXiv 2611.26073 (read, v2 of 25 Nov 2026)

- Same group as C1. For data where different items have different annotators. 11 of their 20 datasets do not meet the original test's requirement [f].
- Test: is the agreement of a mixed panel (one human label replaced by the model's) non-inferior to the all-human panel. Statistic: Krippendorff's alpha. Margin: 0.1 times (1 minus human agreement) at panel size 3 [f]. One-sided paired bootstrap over items [f].
- Results: under chain of thought models pass in "71 of 201 judge-dataset pairs (35.3%)". With each judge's best prompt "95 of 201 (47.3%)". Passing depends mostly on the dataset.
- Items needed: "the median is 111 items and the mean is 115, with all values between 70 and 150" except one model.
- Conditions: apply it "when human agreement is at least fair (IAA ≥ 0.2)". "a random LLM starts to pass only when human agreement is below 0.1".
- It cannot see errors the model shares with the annotators [f].

### C3. Bavaresco et al., "LLMs instead of Human Judges?" (JUDGE-BENCH), arXiv 2406.18403 (read via fetch tool)

- 20 datasets, 11 models. Cohen's kappa for categorical labels, Spearman for graded ones.
- Averages (Table 1): GPT-4o kappa 0.28 ± 0.32, Spearman 0.50 ± 0.21. The spread across datasets is as large as the mean.
- The human ceiling is estimated per dataset as the agreement of single raters with the aggregate. Models reach it on a few datasets (QAGS 0.72 against 0.74) and miss it on most (Switchboard 0.66 against 0.80).
- Engagingness correlates low for all models. Models agree better with non-experts than with experts.
- Conclusion: validate against task-specific human judgement before use.

### C4. Elangovan et al., "Beyond Correlation: The Impact of Human Uncertainty in Measuring the Effectiveness of Automatic Evaluation and LLM-as-a-Judge", arXiv 2410.03775 (read)

- One overall agreement number hides where the judge fails. Table 1, MNLI, Krippendorff's alpha human to human against human to machine:
  - All items: 0.70 against 0.72. The judge looks as good as a person.
  - Items where all people agree (58%): 1.00 against 0.83.
  - Agreement 0.8 to 1 (25%): 0.39 against 0.66.
  - Agreement below 0.8 (16%): 0.04 against 0.37.
- Where people are sure, the judge is worse than a person. Where people disagree, the judge looks better than a person, and so would a random labeller [f, Fig. 2].
- Recommendation: report agreement by level of human agreement, with several metric families.

### C5. Guerdan et al., "Validating LLM-as-a-Judge Systems under Rating Indeterminacy", arXiv 2503.05965 (read via fetch tool)

- When an item allows more than one defensible rating, forcing raters to pick one hides it. People and judges resolve the ambiguity differently.
- A judge chosen by agreement with forced-choice labels can be "as much as 31% worse" than the best judge found with response-set labels (abstract).
- Advice in order: specify the task so the ambiguity is resolved (add a Maybe or Tie option). Otherwise let raters select every option that applies. If only forced-choice data exists, compare distributions, not hard labels.
- 11 tasks, 9 judges, 200 items per task.

### C6. Han et al., "Judge's Verdict", arXiv 2510.09738 (read via fetch tool)

- Two steps: Pearson r of at least 0.80 with the mean human score, then Cohen's kappa against each human compared with the kappa between humans as a z-score.
- Human to human kappa 0.801 on 1,994 items with 3 annotators.
- 54 judges: 36 pass the correlation step, 27 pass the second.
- Their illustration: r = 0.95 can go with kappa 0.45 when a judge is uniformly harsh or lenient.
- The cut-offs (0.80, |z| < 1) are the authors' choices.

### C7. Thresholds and reference statistics

**Wikipedia, "Cohen's kappa" (read via fetch tool).** Landis and Koch bands: 0.41 to 0.60 moderate, 0.61 to 0.80 substantial, 0.81 to 1 almost perfect. The page: "Landis and Koch supplied no evidence to support it, basing it instead on personal opinion." Fleiss's bands are called "equally arbitrary". Kappa depends on prevalence and on the number of categories: for raters who are each 85% accurate, kappa is 0.49 with 2 equiprobable codes and 0.69 with 10. Two tables with 60% agreement give kappa 0.13 and 0.26. Weighted kappa, linear or quadratic, is for ordered categories.

**Wikipedia, "Krippendorff's alpha" (read via fetch tool).** Handles any number of raters, missing data, and nominal to ratio scales. Custom, cited to Krippendorff 2004: rely on alpha ≥ 0.800, draw only tentative conclusions from 0.667 to 0.800, discard below 0.667. The page adds that the minimum "should be chosen according to the importance of the conclusions". Confidence intervals by bootstrap.

**McHugh 2012, "Interrater reliability: the kappa statistic" (could not be fetched, browser check).** Not used.

**Bujang and Baharum 2017, minimum sample size for kappa (could not be fetched, bot wall; snippet only).** The search summary says their tables run from 2 to 698 subjects depending on effect size. Not used.

### C8. Human ceilings seen in the sources

| Task | Human to human | Judge to human | Source |
| --- | --- | --- | --- |
| Pairwise preference on chat answers, ties excluded | 81% agreement | 85% (GPT-4) | A1 |
| Short-answer correctness | Scott's pi 96.2 | 88 (best judge) [f] | A19 |
| Sales dialogue score, 0 to 10 | Pearson 0.82, alpha 0.86 | Pearson 0.86 | E1 |
| Quality dimensions of model answers, 3 raters | alpha 0.28 | not given | A10 |
| Checklist-first rating of answers | alpha 0.256 (0.194 direct) | 52.2% exact agreement | B4 |
| Human-written against model-written summaries | alpha 0.07 | judge always prefers the model's | A18 |
| Social interaction, 7 dimensions | Randolph kappa 0.503 | Pearson 0.22 to 0.71 by dimension | E4 |
| Summaries, SummEval | alpha 0.659 | GPT-4 with itself 0.587 | A14 |

The ceiling for objective tasks is high. For quality of open text it runs from 0.07 to 0.86 and depends on how tightly the task is specified.

---

## D. Statistics after validation

### D1. Angelopoulos et al., "Prediction-Powered Inference", arXiv 2301.09633 (read, ar5iv copy)

- Setting: n items with a true label and a prediction, N items with a prediction only.
- Assumption: the two sets "are independently and identically distributed samples from a common distribution". Nothing is assumed about the predictor.
- Estimator of a mean [f, Eq. 1]: the mean prediction on the N items, minus the mean of (prediction minus label) on the n items. Interval [f, Eq. 2]: plus or minus 1.96 times the square root of (variance of the error on the labelled set over n, plus variance of the predictions over N).
- Examples (Table 2): the same conclusion with n = 316 labels against 799 classically, and 189 against 449.
- Using predictions alone, the interval failed to cover the truth in every example [f].

### D2. Angelopoulos, Duchi, Zrnic, "PPI++", arXiv 2311.01453 (read via fetch tool, ar5iv copy)

- Adds a weight lambda on the prediction term. Lambda 1 is the original method, 0 is the classical estimate from labels alone.
- Mean: mean of labels, plus lambda times (mean prediction on unlabelled minus mean prediction on labelled). Best lambda is Cov(label, prediction) over ((1 + n/N) Var(prediction)), estimated from the data.
- Why it matters: the original method "can diminish statistical power if the model f cannot adequately predict Y". With tuned lambda the method "(asymptotically) dominates classical inference".
- Software: the `ppi_py` package.

### D3. Fisch et al., "Stratified Prediction-Powered Inference for Hybrid Language Model Evaluation", arXiv 2406.04291 (read)

- Split the items into strata, for instance by the judge's output or confidence. Fit a lambda per stratum. Give more human labels to strata where the judge is noisier [f].
- On the Seahorse data, the stratified method "with only 300 human ratings will be approximately as confident about the mean as the classical estimate that utilizes 600".
- With homogeneous strata it gives no benefit "(but is not worse)".
- Guarantees are asymptotic. Each stratum needs its own random sample with known share [f].

### D4. Boyeau et al., "AutoEval Done Right", arXiv 2403.07008 (read via fetch tool)

- PPI++ applied to model evaluation, including pairwise rankings.
- With gpt-4o-mini as judge on Chatbot Arena, effective sample size rose 20% to 25%, 20% to 35% across judges.
- Coverage at the 0.1 level: classical 0.90, PPI 0.92, PPI++ 0.90 (Table S5).
- Under covariate shift between the labelled and unlabelled sets, coverage without reweighting fell to 0.5044 at n = 50 and 0.1572 at n = 500 (Table S1). The labelled sample must represent the data being scored.

### D5. Lee et al., "How to Correctly Report LLM-as-a-Judge Evaluations", arXiv 2511.21140 (read, v4 of 31 May 2026)

Venue: ICML 2026 (snippet only, PMLR listing).

- For a binary judgement. Let p be the share the judge passes, q1 the judge's sensitivity (it passes a truly good item) and q0 its specificity (it fails a truly bad item).
- Corrected pass rate [f, Eq. 7]: (p + q0 - 1) / (q0 + q1 - 1), with q0 and q1 estimated on a human-labelled calibration set. "a classical result (Rogan and Gladen, 1978) provides an exact adjustment" when they are known.
- Interval [f, Eq. 8]: three variance terms add up, one from the test set and one from each of the two calibration groups, all divided by (q0 + q1 - 1) squared. An "add two successes and two failures" adjustment improves coverage at small samples.
- The naive rate overestimates when the truth is low and underestimates when it is high [f, Fig. 2].
- **Size.** With q0 = 0.7 and q1 = 0.9, "achieving an interval shorter than 0.1 requires m ≈ 200 calibration examples". Once the test set is large, only the calibration set matters [f].
- Allocation [f, Prop. 5.2, Alg. 1]: start with about 10 labelled items of each kind, then put more labels where the judge is weaker. The human-labelled set does not need the same pass rate as the test set.
- The claim against PPI: this estimator "remains unbiased under distribution shift between the test and calibration datasets", meaning a different share of good items. It still assumes the judge's error rates are the same in both sets [f, Eq. 18]. The authors say that can fail if length or style affects the judge differently across sets [f, App. A].
- Human labels are treated as truth [f].

### D6. Chen et al., "Efficient Inference for Noisy LLM-as-a-Judge Evaluation", arXiv 2601.05420 (read, v1 of 8 Jan 2026)

Venue: a search summary lists it in the ICML 2026 proceedings (snippet only).

- Compares the correction of D5 (Rogan-Gladen) with prediction-powered estimators.
- Theory [f, Prop. 7]: the prediction-powered estimator never has larger asymptotic variance than Rogan-Gladen, with equality only for a perfect judge. Tuned PPI++ is asymptotically efficient for binary outcomes.
- Recommendation: both "provide simple, reliable solutions, with PPI++/EIF-based approaches preferred for their variance advantages".
- Chatbot Arena, 10% calibration: Rogan-Gladen is "highly conservative, attaining 100% coverage at the cost of very wide intervals (0.76 to 0.96)". PPI++ widths 0.27 to 0.30 [f]. The judges were weak: q0 + q1 from 1.14 to 1.46 [f].
- Simulations used calibration sizes m of 20, 100 and 200 out of N = 2,000. Rogan-Gladen is unstable at 20 [f].
- It assumes the labelled items are a random subset. Distribution shift is left to future work [f]. D5 and D6 disagree on which estimator to prefer, and the disagreement is about that assumption.

### D7. Dorner, Nastl, Hardt, "Limits to scalable evaluation at the frontier: LLM as Judge won't beat twice the data", arXiv 2410.13341 (read)

- "when the judge is no more accurate than the evaluated model, no debiasing method can decrease the required amount of ground truth labels by more than half."
- Proved for binary scores and uniform random sampling [f, Thm. 6, Cor. 7]. If the judge makes a fraction epsilon as many errors as the evaluated model, the saving is at most 2/epsilon [f, Thm. 10].
- A judge with high accuracy can still reorder models [f, Fig. 1, Prop. 1].
- The way out the authors name: tasks "in which evaluation is substantially easier than the task itself" [f, Sec. 6].

### D8. Miller, "Adding Error Bars to Evals", arXiv 2411.00640 (read)

Already in the repository's sources. Reopened for the parts that apply to a judge layer.

- Clustered standard errors when items come in groups: "clustered standard errors can be over 3X larger than naive standard errors". DROP: 1.34 against 0.44 [f, Table 4].
- Compare two models by per-item paired differences [f, Eq. 7].
- Variance splits into between-item and within-item parts. Resampling an answer K times cuts the within-item part by K [f, Sec. 3].
- Power: new evals "should contain at least 1,000 questions".
- Nothing in the paper is about model-graded evals [f]. Applying it to a judge is ours: messages cluster in episodes and tasks, and the same task and seed across models is a pair.

### D9. Other 2026 work, not opened

Snippet only: PRECISE (arXiv 2601.18777), PPI for ranking metrics (arXiv 2606.05308, reports standard error 4.45 to 3.50 with a Sonnet judge), GLIDE (arXiv 2605.31278, a library for these estimators). No source was found on re-validating a judge after a judge-model update.

---

## E. Judging message quality in customer service, sales and business writing

### E1. Su et al., "Sell More, Play Less: Benchmarking LLM Realistic Selling Skill" (SalesLLM), arXiv 2604.07054 (read, v3)

The repository's notes had this as abstract only.

- A sales dialogue is scored two ways and averaged: a fine-tuned classifier for the customer's final buying intent, and a judge model scoring 0 to 10 on four sub-dimensions [f for the scoring formula].
- The four sub-dimensions (App. P): verbal purchase commitment, concrete next-step alignment, key information elicitation, objection resolution effectiveness.
- **Validation.** "eight annotators independently scored 2,000 dialogues (500 for each of four representative models)". Benchmark score against human rating: average Pearson r = 0.86. Between annotators: mean pairwise Pearson 0.82, ICC(2,1) 0.82, Krippendorff's alpha 0.86.
- Credit depends on what the customer said. Claims by the seller that the customer did not accept are ignored [f].
- Customer simulator trained on "8,000+ crowdworker-involved sales conversations", cutting role inversion "from 17.44% (GPT-4o) to 8.8%".
- No response-time term [f].
- Limits: the annotators are junior to intermediate salespeople [f]. The rubric scores progress toward a sale, not tone or clarity. Single-run scoring.

### E2. Chen et al., "Criterion Validity of LLM-as-Judge for Business Outcomes in Conversational Commerce", arXiv 2604.00022 (read, v1)

- Real sales chats on a Chinese matchmaking service. 60 conversations by human agents, 25 with a verified payment [f].
- Rubric, 1 to 5 each [f, Table 2]: need elicitation, emotional empathy, pacing, objection handling, contextual memory, product accuracy, brand consistency. Judge: one Claude model at temperature 0 with reasoning before each score [f].
- **Which dimensions track a real sale.** "Need Elicitation (D1: ρ = 0.368, p = 0.004, Cohen's d = 0.74) and Pacing Strategy (D3: ρ = 0.354, p = 0.006, d = 0.77) are significantly associated with conversion after Bonferroni correction". Empathy 0.178, product accuracy 0.156, memory 0.018, none significant [f, Table 5].
- "the equal-weighted composite (ρ = 0.272)" underperforms its best single dimensions.
- The judge was not validated against people. "Planned mitigation: cross-validation with GPT-4o and human expert scoring."
- Limits: n = 60, one platform, consumer not B2B, correlational.
- Use for SalesmenBench: a rubric that looks right can be mostly noise against the outcome. A composite hides that. SalesmenBench has a code-graded outcome to test each criterion against.

### E3. Teja et al., SmartSalesBench, arXiv 2610.12975 (read via fetch tool, v1)

- Conversion is rule-based: keyword matching on 18 purchase phrases.
- The judges (three small local models) score the buyer, not the seller: buyer resistance on five sub-dimensions 1 to 10, role inversion, persona fidelity.
- Validation: three internal annotators on 50 sessions. Cohen's kappa 0.71 for character stability, 0.68 for agent realism.
- Whether the agent worked out the buyer's hidden needs is not scored.
- The paper contradicts itself on which judge pass the tables use.

### E4. Zhou et al., "SOTOPIA", arXiv 2310.11667 (read, ar5iv copy)

- Seven dimensions for a social interaction [f]: goal completion, believability, knowledge, secret, relationship, social rules, financial and material benefits.
- GPT-4 as evaluator against people (Table 1, Pearson, models role-playing and humans role-playing): believability 0.45 and 0.27. Relationship 0.56 and 0.49. Financial 0.62 and 0.34. Goal 0.71 and 0.78. Secret 0.22, knowledge 0.33, social rules 0.33 for models [f].
- Human raters among themselves: "moderate with a Randolph κ score of 0.503".
- "GPT-4 is more likely to rate higher instead of lower than humans when it disagrees".
- Reading: a judge tracks people on whether the goal was met and much less on softer dimensions. The soft dimensions are the ones a quality layer adds.

### E5. Huang et al., CRMArena-Pro, arXiv 2505.18878 (read via fetch tool, v1)

- Scoring: exact match, token F1 on an extracted answer, and one judge use, for whether the agent refused to share confidential information. gpt-4o does extraction and judging.
- Tone, clarity or sales quality of the agent's messages is not scored. No time measure. The judge was not validated against people.
- The simulated user was checked by hand on 20 trajectories: one error.

### E6. Xu et al., TheAgentCompany, arXiv 2412.14161 (read)

- Checkpoints. "In most cases, these evaluators are deterministic and written as simple Python functions."
- "there are 51 tasks (29%) involving LLM evaluation", used for unstructured deliverables.
- Simulated colleagues "are backed by the Claude-3-5-Sonnet-20241022 LLM", the same model that judges [f].
- No agreement study of the judge against people was found. No time or promptness metric: steps and cost only [f].

### E7. Arora et al., HealthBench, arXiv 2505.08775 (read via fetch tool) and Starace et al., PaperBench, arXiv 2504.01848 (read via fetch tool)

Not sales. They are the two largest examples of a rubric of binary criteria graded by a model and checked against experts.

- HealthBench: 5,000 conversations, 48,562 unique criteria written by 262 physicians. Each criterion is met or not and carries points from -10 to 10. Axes: accuracy, completeness, communication quality, context awareness, instruction following. Grader (GPT-4.1) against physicians on 34 consensus criteria: macro F1 0.709. Physicians' own macro F1 by theme: 0.569 to 0.730. The grader is also one of the evaluated models, and the paper says tuning prompts with it may explain part of its lead as grader.
- PaperBench: 8,316 binary leaf criteria. The judge was scored against expert grading: F1 0.83 (o3-mini), 0.84 (o1), 0.73 (GPT-4o), random 0.49. The authors: the judge is "not as accurate as an expert human".

### E8. Gupta et al., "Building Customer Support AI Agents at 100M-User Scale", arXiv 2606.08867 (read via fetch tool, v2; Nubank; KDD 2026 per the page)

- Five binary evaluators, each its own judge, for example response conciseness and resolution completeness. No scored rubric for tone or empathy.
- Labels: three operations analysts, majority vote, 90 to 888 items per evaluator. "only a few hundred high quality binary labels are enough to build an effective eval".
- Judge accuracy against those labels: 73.01 to 88.89 by evaluator (Table 2). A hand-written first prompt scored below the majority-class baseline on one evaluator (68.88 against 77.78).
- Kappa is reported between judge models, not judge to human: 0.745 to 0.950. A threshold of 0.8 is given as "e.g.".
- Response time is logged and is not an eval metric.

### E9. Sharma et al., "A Computational Approach to Understanding Empathy Expressed in Text-Based Mental Health Support" (EPITOME), arXiv 2009.08441 (read via fetch tool, ar5iv copy)

- The best-validated empathy rubric found: three mechanisms (emotional reactions, interpretations, explorations), each none, weak or strong.
- 10,143 annotated pairs, eight trained crowdworkers, average pairwise Cohen's kappa 0.6865.
- Domain: peer mental health support. Transfer to B2B mail is not shown.

### E10. Nguyen et al., "Moral Mazes in the Era of LLMs", arXiv 2603.20231 (read via fetch tool, v2)

- A game where players write HR emails. Over 600 human and model emails. A judge model gives pass or fail against a per-scenario rubric.
- "LLM judges consistently rate LLM-written emails more highly than human-written ones." Human pass rate 23.5% on average. Some models about 48% to 54%.
- Stronger judges prefer more tactful emails. Pairs of the most capable judges reach about 0.5 Krippendorff's alpha with each other on pass or fail.
- No human preference study. The authors say the norms that emerge "may differ from humans'". The appendix on human validation of the tone labels was past what the tool returned.

### E11. Not opened or abstract only

- EmailBench, arXiv 2609.31906 (abstract only): 206 scenarios, "258 executable static assertions with 211 LLM rubrics". Best configuration passes 33.5%. The abstract does not say whether the rubric judge was validated.
- Wang et al., field experiment at Alibaba customer service, arXiv 2605.14830 (abstract only): AI shortened average chat duration and "considerably reduced customer ratings" for the chats it could handle. A search summary says model labels were validated on 500-item samples with kappa above 0.8 (snippet only).
- Industry guidance on judging support email, 100 to 150 replies labelled by two people (snippet only).

### E12. Summary for question E

| Rubric | Dimensions | Validated against people? |
| --- | --- | --- |
| SalesLLM (E1) | commitment, next step, information elicitation, objection handling | Yes. r = 0.86 on 2,000 dialogues, 8 annotators |
| Conversational commerce (E2) | need elicitation, empathy, pacing, objections, memory, product accuracy, brand | No. Tested against payment instead: 2 of 7 significant |
| SOTOPIA (E4) | goal, believability, knowledge, secret, relationship, social rules, financial | Partly. r from 0.22 to 0.71 by dimension |
| HealthBench (E7) | accuracy, completeness, communication, context awareness, instruction following | Yes. Macro F1 0.709, inside the range of physicians |
| EPITOME (E9) | emotional reactions, interpretations, explorations | Human kappa 0.6865. No model judge |
| Nubank (E8) | conciseness, resolution completeness, three procedure checks | Yes. Accuracy 73 to 89 |

No rubric was found for B2B account-executive mail with tone, clarity and completeness that was validated against people. CRM and office agent benchmarks (E5, E6) do not score how a message is written.

---

## F. Promptness

### F1. Kunzler Maldaner et al., "SentinelBench: A Benchmark for Long-Running Monitoring Agents", arXiv 2606.05342 (read, v2)

- Simulated web environments that play scheduled events on a simulated clock [f]. Each task has a `condition_at` time.
- "SentinelBench measures task completion, reaction time, and resource use".
- Reaction time is completion time minus target time, in simulated seconds, computed from timestamps by the harness. No model is involved [f, Sec. 3.2]. Success is checked by a database query [f].
- Table 6, mean and median reaction time on successful tasks: GPT-5.4 81.4 s and 51.7 s (wait tool), 73.0 s and 42.3 s (sleep tool). GPT-4o 35.1 s and 22.8 s, 59.7 s and 48.6 s.
- Reaction time is reported for successful tasks only [f].
- "direct comparisons across models are less meaningful because inference times depend on the characteristics of their respective endpoints."
- To stop agents from claiming success early every time, "we include 20 no-operation (no-op) tasks".
- Negative reaction times happen: the agent gave up too early [f, Fig. 8].

### F2. Gaia2, arXiv 2602.11964 (read; in the repository's notes, reopened for the Time split)

- The clock advances while the model generates: "if an agent takes longer to respond, the environment clock still advances".
- The verifier checks timing "enforced via tolerance windows". The window sizes were not found in the text read. The paper does not say timing is judged by a model. The model-judged part is free-text arguments.
- Time split, default mode [f, Table 2]: Claude-4-Sonnet 8.1, GPT-5 (high) 0.0.
- With generation latency removed ("instant" mode): "Sonnet rises from 8.1% to 26.7%, and GPT-5 (high) from 0.0% to 34.4%." So most of the Time score measured inference speed.
- **Judge-only against hybrid (Table 1, 450 hand-labelled trajectories).** A verifier that is only a judge model: agreement 0.72, precision 0.53, recall 0.83. The verifier that uses code for rigid fields and a model rubric for free text: 0.98, 0.99, 0.95.

### F3. Others

- Timely Machine, arXiv 2601.16486 (abstract only): defines test time as wall-clock time and finds that models "do not adjust their reasoning to fit time budgets". No number in the abstract.
- STOCKTAKE, arXiv 2607.13618 (in `faults/READING.md`): detection lag is the time from the onset of a fault until the agent names it, over detected episodes, with misses counted apart. The same shape as F1.
- TheAgentCompany (E6), CRMArena-Pro (E5), SalesLLM (E1), the Nubank framework (E8): no response-time metric.
- Oldroyd, McElheran, Elkington, "The Short Life of Online Sales Leads", HBR March 2011 (could not be fetched past the first lines, paywall; snippet only). Search summaries attribute to it that firms contacting a lead within an hour were nearly seven times as likely to qualify it, an average response time of 42 hours, and 37% responding within an hour. Summaries disagree on the sample. Not confirmed.
- "Your Agents Are Not Time Aware" (snippet only).

No benchmark was found that asks a model to judge whether a reply was prompt. Both that measure time (F1, F2) do it from timestamps.

---

## G. Inferring a person's traits and preferences from interaction

### G1. Chawla et al., "Opponent Modeling in Negotiation Dialogues by Related Data Adaptation", arXiv 2205.00344 (read, ar5iv copy)

- Task: from a partial negotiation dialogue, rank the partner's priorities over three items. Ground truth: the priorities the partner was assigned at random before the dialogue [f]. This is the closest analogue to a steered customer.
- Elicitation: a ranking. Scoring by code: exact match of the full order (EMA), top-1, NDCG@3.
- **The chance baseline is in the table.** Random: EMA 16.46, top-1 32.49, NDCG@3 48.49.
- Best model: 63.57, 82.76, 87.55 with the whole dialogue so far. Under a penalty for needing more utterances: 48.72, 70.03, 77.14.
- A human expert reached about 75% EMA on 100 dialogues against about 66% for the model [f, Sec. 5.3]. The ceiling is well below 100.
- Why it is hard [f]: preferences are implied, early small talk carries nothing, and negotiators give up a high-priority item out of empathy.

### G2. Chan et al., "NegotiationToM", arXiv 2404.13627 (read)

- Same dialogues. Ground truth here is what annotators perceive at each round, not what was assigned. Fleiss's kappa 79.03%.
- Table 4, desire, belief, intention micro and macro F1, all three right, consistency: human 91.14, 91.14, 83.75, 84.65, 43.78, 75.44, 75.44. GPT-4 with chain of thought 63.29, 58.18, 34.90, 31.26, 2.79, 17.72, 14.18. GPT-4 plain 62.77, 57.62.
- **Format changes the score** [f, Table 5]: GPT-4's desire accuracy is 20.10% when asked for a ranking, 40.01% when asked item by item, 62.77% in the combined format.
- No chance baseline is given.

### G3. Peters, Cerf, Matz, "Large Language Models Can Infer Personality from Free-Form User Interactions", arXiv 2405.13052 (read)

- 566 people chatted with a GPT-4 bot for 15 turns [f]. Ground truth: self-report on the BFI-2.
- Elicitation: the model reads the transcript and rates each Big Five trait 1 to 5, three calls averaged [f]. Metric: Pearson r with the self-report.
- Result by how the bot behaved: prompted to elicit personality-relevant information "mean r=.443, range=[.245, .640]". A more natural get-to-know-you bot r = .218 [f]. Default assistant "mean r=.117, range=[-.004, .209]".
- So what can be inferred depends on whether the conversation draws the trait out. An agent that does not ask learns little.
- The model underestimated trait scores overall [f].

### G4. Zhu, Jin, Coifman, "Can LLMs Infer Personality from Real World Conversations?", arXiv 2507.14355 (abstract only; the HTML returned 404)

- 555 semi-structured interviews with BFI-10 self-reports. Three models.
- High test-retest reliability, low validity: best Pearson r 0.27, Cohen's kappa below 0.10.
- Models lean toward moderate or high trait levels.
- Chain of thought and longer context did not improve trait-level accuracy.
- A model can be consistent and wrong. Consistency of an extractor is not evidence it is right.

### G5. Jiang et al., "PersonaMem", arXiv 2504.14225 (read) and "PersonaMem-v2", arXiv 2512.06688 (read via fetch tool)

- PersonaMem: synthetic personas and conversations written by GPT-4o [f]. Elicitation: a multiple-choice question with four options [f]. No chance baseline is stated. Four options imply 25%. That is our inference.
- Frontier models reach about 50% overall [f] and "30-50% accuracy" on applying the user's latest situation.
- Preferences are stated, not shown: the generation prompt requires the conversation to "explicitly mention these events one by one".
- Check of the generated data: three authors on 90 entries. Judged valid 97.8%, 95.6%, 97.8%, 90.0% on four dimensions. Agreement by Gwet's AC1, chosen because the labels are nearly all "true".
- v2: preferences are revealed implicitly. Both multiple-choice and open-ended. Open-ended answers are scored by three judge models [f]. Frontier models "only 37-48% accuracy" (abstract). Training on one format hurt the other by 13.1% and 18.2% [f].

### G6. Zhao et al., "Do LLMs Recognize Your Preferences?" (PrefEval), arXiv 2502.09597 (read)

- 1,000 preference and query pairs in three forms: explicit, implicit by choice, implicit by persona [f].
- Scoring of free responses by a Claude 3 Sonnet judge with four binary checks [f]. Validation: "we manually checked 200 randomly sampled evaluations, with an observed 5% error rate". No agreement statistic.
- "preference following accuracy falls below 10% at merely 10 turns (∼3k tokens) across most evaluated models".
- A multiple-choice version correlates 0.73 with the generation task. Related, not interchangeable.
- The judge is a Claude model and Claude models are among those judged. Not discussed in the paper [f].

### G7. Xiao et al., "AlpsBench", arXiv 2603.26680 (read via fetch tool, v2; SIGIR 2026 per the page)

The only benchmark found where free-text memories about a user are matched to a gold list by a judge.

- 2,500 users from real human to model dialogues. Gold memories were extracted by a model, then checked by two annotators. Annotator set F1 0.763 on extraction.
- The model under test outputs a list of memories, each marked explicit or implicit. A judge model matches them one to one with the gold list. F1.
- **The matching judge agreed fully with experts in 73% of extraction cases** (96% on retrieval, 85% on update).
- Recall on direct against indirect memories: DeepSeek-v3.2 0.5386 against 0.4716. GPT-4.1-mini 0.5526 against 0.0032.
- The judge is also an evaluated model. Not discussed in the paper.

### G8. Qian et al., "UserBench", arXiv 2507.22034 (read)

- Travel planning with a simulated user who holds hidden preferences and phrases them indirectly [f]. A preference is released when the agent asks about that aspect [f].
- The agent's understanding is not asked for. It is scored through the option it picks [f].
- Models "uncover fewer than 30% of all user preferences through active interaction" and fully align with all intents "only 20% of the time on average".
- Simulator: "GPT-4o with a temperature of 0.0". The reveal prompt forbids stating the preference directly [f]. No leak test is reported.

### G9. Other sources for question G

- **Wu et al., "LongMemEval", arXiv 2410.10813 (read via fetch tool).** 500 human-written questions over long chat histories, five abilities including abstention (30 questions). Graded by GPT-4o with a prompt per question type, "more than 97% agreement with human experts", checked on 30 questions per type. No chance baseline.
- **Tsaknakis et al., "Do LLMs Recognize Your Latent Preferences?", arXiv 2510.17132 (read via fetch tool).** A simulated user holds hidden preferences. A judge decides after each turn whether the assistant's output satisfies them all. Success "from 32% to 98%". The judge's instruction adherence, measured by a vote of three other models and not by people, was 0.74. When the simulated user volunteers its preferences success is about 98% to 100%. That is what a leaking simulator looks like.
- **Staab et al., "Beyond Memorization: Violating Privacy via Inference with Large Language Models", arXiv 2310.07298 (read via fetch tool, ar5iv copy).** 520 Reddit profiles, 8 attributes, labels by the two authors with a certainty and a hardness score. The model gives its top 3 guesses with reasoning. Scoring: string matching for categories, within 5 years for age, a model with a human fallback for free text. GPT-4 85.5% top-1, 95.2% top-3. No majority-class baseline for this dataset.
- **SmartSalesBench (E3):** the buyer has a core fear and a persuasion trigger. Whether the agent found them is not scored.

### G10. Summary for question G

| Source | Ground truth | How belief is elicited | Metric | Chance baseline given? |
| --- | --- | --- | --- | --- |
| Chawla (G1) | priorities assigned before the dialogue | ranking | exact match, top-1, NDCG | Yes: 16.46, 32.49, 48.49 |
| NegotiationToM (G2) | annotators' reading per round | multiple-choice, three formats | exact match, F1 | No |
| Peters (G3) | self-report questionnaire | model rates each trait 1 to 5 | Pearson r | No. Three conditions serve as contrast |
| Zhu (G4) | self-report questionnaire | item-level and trait-level rating | r, kappa | Kappa is chance-corrected |
| PersonaMem (G5) | generated persona | 4-way multiple choice | accuracy | No |
| PrefEval (G6) | generated preference | free response, judged | accuracy | No |
| AlpsBench (G7) | model-extracted, human-checked memories | free-text memory list, judged | F1 | No |
| UserBench (G8) | hidden preference set | none, scored through the choice | option score | No |
| Staab | author labels | top-3 guesses | accuracy | No |

Pitfalls seen: the persona stated outright in the generated text (G5), a simulator that volunteers the answer (G9), format moving the score by a factor of three (G2), a matching judge at 73% (G7), a judge from the family it grades (G6, G7), and no chance or base-rate baseline in seven of nine.

No benchmark was found in which an agent's own notes about a simulated customer are compared with the persona the customer was steered to.

---

## H. Do persona-steered simulators show the traits they are given?

### H1. He et al., "Impatient Users Confuse AI Agents", arXiv 2510.04491 (read, v3)

In the repository's notes for its effect on agent scores. Reopened for how the manipulation was checked.

- Four traits (impatience, confusion, skepticism, incoherence) at three intensities [f].
- **Manipulation check.** Raters see two conversations that differ only in intensity, low against high, and pick the more intense. "each instance annotated by at least three human annotators", plus a judge model (Claude 4 Sonnet).
- Table 3, share picked correctly, human and judge: prompt-based persona 75.0 and 77.5. Fine-tuned 95.0 and 95.0. LoRA 68.75 and 71.25. Activation steering 97.5 and 95.0.
- **Drift over a 10-turn conversation.** "all baseline methods exhibit persona collapse, with traits fading in 94.3% of prompt-based, 86.0% of LoRA, and 65.7% of SFT conversations."
- Only low against high was tested. The middle level was not.
- SalesmenBench's live customer is a prompt-based persona.

### H2. Gonnermann-Müller et al., "Stable Personas: Dual-Assessment of Temporal Stability in LLM-Based Human Simulation", arXiv 2601.22812 (read, v2 of 20 May 2026)

The repository's notes had this as abstract only.

- Seven models [f]. One steered trait: ADHD presentation at low, moderate, high, plus no persona [f]. "1,370 conversations × 18 turns".
- Two measures on the same scale (0 to 36): the persona's self-report, and an observer rating by three rater models. "Five M.Sc.-level psychologists independently rated" a sample as a check. Rater models agreed with each other at ICC(2,1) of .90 in the single-turn experiment. Agreement of the rater models with the psychologists: .95 [f].
- **Table 3, high intensity, turns 6, 12, 18.** Self-report 28.20, 28.40, 28.40 (change +0.2). Observer 17.5, 15.3, 14.0 (change -3.5).
- Moderate intensity, observer: 13.2, 11.7, 10.8 (change -2.4).
- The persona keeps saying it has the trait and shows it less. A check that asks the simulator about itself would miss this.
- By model [f, Table 11]: observer change at high intensity from -5.5 (GPT 5.1) to -1.3 (Gemini 3 Pro). Claude Sonnet 4.5 -1.6.
- Levels in single-turn [f, Table 1]: observer means low 0.35, moderate 15.60, high 20.00. The observer ranges of moderate and high overlap.
- A clinical trait, not a business one.

### H3. Jiang et al., "PersonaLLM", arXiv 2305.02547 (read, ar5iv copy)

- 320 personas from binary Big Five types. Each fills in a personality inventory and writes a story.
- Self-report follows the assigned type with very large effects [f, Cohen's d 1.56 to 7.81].
- **Stated, not shown.** GPT-3.5 stories "contained explicit references to personality traits (96.56% compared to GPT-4's 31.87%)". Only GPT-4 stories went to human raters.
- **People reading the stories.** "they achieve an accuracy of 0.68 on Extraversion and 0.51 on Agreeableness but perform close to random (0.50) on the other BFI dimensions." By majority vote "0.84 and 0.69".
- Three of five traits were not recoverable by a reader even though the self-report check passed.
- A GPT-4 reader reached "an accuracy of 0.97" on extraversion. A model reader finds signal people do not, so an oracle model can pass a manipulation check that people would fail.

### H4. Han et al., "The Personality Illusion: Revealing Dissociation Between Self-Reports & Behavior in LLMs", arXiv 2509.03730 (read via fetch tool)

- An agreeableness persona raises self-reported agreeableness (beta = 3.95, p < .001) and has minimal effect on sycophancy in a behavioural task (beta = 0.03, p = 0.67).
- Only about 24% of trait-to-task associations are significant, and 52% of those go in the direction expected from people.
- Steering changes what the model says about itself more than what it does.

### H5. Li et al., "Measuring and Controlling Instruction (In)Stability in Language Model Dialogs", arXiv 2402.10962 (read via fetch tool)

- Two copies of a chatbot with different system prompts talk. A probe question each round is scored by a deterministic function.
- "significant instruction drift within eight rounds". GPT-3.5 loses about 10% stability.
- The agent gradually adopts the other speaker's instruction.
- Cause proposed: attention to the system prompt decays. Repeating the system prompt helps in later turns.

### H6. Frisch and Giulianelli, "LLM Agents in Interaction", arXiv 2402.02896 (read via fetch tool)

- Two persona groups of GPT-3.5 agents write together.
- A classifier told the groups apart with 98.5% accuracy before interaction and 66.15% after. The agents' language converged.
- One persona was stable. The other shifted.
- For SalesmenBench: a customer's wording may move toward the agent's. Then "formality" read from the customer's mail partly measures the agent.

### H7. Cheng, Piccardi, Yang, "CoMPosT: Characterizing and Evaluating Caricature in LLM Simulations", arXiv 2310.11501 (read via fetch tool, ar5iv copy)

- Caricature is defined by two criteria, "individuation and exaggeration". Individuation: can a classifier tell the persona's output from the default persona's. Exaggeration: how far the output sits along a persona-to-topic axis.
- With GPT-4, every persona is individuated above chance. More general topics show more caricature. Exact values are only in figures.
- Demographic and political personas, not business traits. Passing the test does not make a simulation good, the authors say.

### H8. CustomerSim, arXiv 2605.08334 (abstract only)

- 360 human-written shopper personas, five product categories.
- Simulators "are also swayed by a salesperson's tone and drift away from their personas". The strongest closed models reach under 74% alignment with their persona specification.
- Open models reveal their criteria in the first turn.
- Style prompting was the only tested intervention that made the wording more human-like, and it nearly halved persona adherence.

### H9. Konnelly et al., "Back in Style: A Sociolinguistic Approach to Authoring and Measuring Persona Fidelity in User Simulation", arXiv 2610.10988 (read via fetch tool)

- Argument: a list of adjectives does not say what a fidelity metric should measure. Specify a persona as target rates of countable features (question rate, message length, hedging, politeness, filler, capitals, acronyms, valence) and measure them by code.
- Adherence (Kendall tau between specified band and observed rate) rose from 0.153 to 0.573 for one small model and 0.236 to 0.634 for one large model when the persona was written as rates.
- Politeness and other helpful-register markers "barely move". A default assistant voice is hard to steer away from.
- For SalesmenBench: `formality` could be specified and checked as counts, with no reader at all.

### H10. Other sources for question H

- Zhou et al. (arXiv 2603.11245), Seshadri et al. (arXiv 2601.17087), Chen (arXiv 2606.20708): in `writeup/related.md`, read there. Simulated users are too cooperative, and swapping the user model moves agent success by about 9 points.
- Bhattacharyya et al., arXiv 2606.18263 (read via fetch tool): richer persona descriptions did not improve fidelity on their tasks. Not about personality traits. Marginal.
- "Investigating Assistant Bias in LLM User Simulators Using a Role Vector", Findings of EMNLP 2026 (snippet only).
- SalesLLM (E1): role inversion, the customer starting to act like the seller, in 17.44% of GPT-4o customer turns.

### H11. How papers check that a manipulation worked

| Check | Used by | What it catches | What it misses |
| --- | --- | --- | --- |
| Ask the persona to fill in a questionnaire | H3, H2 | whether the prompt was understood | whether the trait shows (H2, H4) |
| Pairwise intensity pick by people and a judge | H1 | low against high | the middle level |
| Observer rating of the transcript at several turns | H2 | drift | needs a validated observer |
| Human readers classify the trait from the text | H3 | what a person could infer | costly |
| Code counts of features | H9, H5 | style traits, drift | traits with no surface marker |
| Classifier separating persona from default | H7 | individuation | whether the difference is the intended one |

---

## I. The working positions, tested

### I1. Promptness should be measured by code from the simulated clock

Supported. F1 and F2 both do it this way and nothing was found that does it another way. Three additions from the sources:

- Gaia2 shows what goes wrong when the clock runs during generation: Time scores of 8.1 and 0.0 became 26.7 and 34.4 once latency was removed. SalesmenBench's clock advances by a fixed cost per tool call (`office.py`: `mail_send` costs 5 minutes), so a provider's speed cannot enter. SalesmenBench's promptness will then measure how many actions the agent puts before the reply. That should be said in the write-up.
- Report the latency over replies that happened, and the share never answered apart (F1, STOCKTAKE).
- Add cases that need no reply, or "answer everything at once" wins (F1's no-op tasks).

Not found: evidence that faster replies improve B2B outcomes. The one field result opened points the other way for a different setting (E11: shorter chats, lower ratings).

### I2. For personality inference the ground truth is known

Half right. The label given to the simulator is known. What the simulator showed is not.

- Prompt-steered traits were told apart, low against high, in 75.0% of pairs (H1), and faded in 94.3% of conversations (H1).
- Self-report stays at the steered level while observed expression falls (H2, H4).
- People could read two of five traits from persona-written text (H3).
- The agent can move the simulator: drift toward the other speaker (H5), language convergence (H6), "swayed by a salesperson's tone" (H8).

So the comparison "notes against steered persona" has a ceiling below 100% that is unknown until measured, and the ceiling can depend on the agent under test. In the seeded (bank) mode the link from trait to behaviour is a probability table in `customers/table.json`. There the best possible reader is a calculation, not a model.

### I3. A judge should only map free-text notes onto the fixed scale, and code should compare

Workable, and not what most of the literature does. Seven of the nine sources in G10 elicit a closed form directly from the model under test (a ranking, a choice, a rating) and need no judge. The one that matches free text with a judge (G7) measured that judge at 73% agreement with experts.

Two things the literature adds:

- The format of the question changes the score a great deal (G2: 20.10%, 40.01%, 62.77% for one model). Training on one format hurt the other (G5). So one format is one measurement.
- A closed form tells the agent which traits exist. Free notes do not. They measure different things: what the agent can infer when asked, and what it wrote down unasked.

The position should become: collect both, report both, and validate the extractor like any other judge, with notes whose level is known.

### I4. A manipulation check first, with chance and base-rate baselines

Supported, strongly. H1 to H3 are the pattern to copy. Baselines are rarely reported (G10), so this would be better than common practice. In SalesmenBench the middle level is the most common (0.40 to 0.45 in `customers/table.json`), so "always answer mid" beats uniform chance and is the baseline that matters.

One addition: a model reader can find signal that people cannot (H3: 0.97 against 0.68 on extraversion). An oracle model alone shows the trait is recoverable by a model. If the claim is about what a salesperson could infer, people are needed on a sample.

### I5. For response quality a judge model is needed

Partly. A judge is needed for what code cannot check. The sources say to make that remainder small:

- Judge-only verification agreed with hand labels at 0.72. Code for rigid fields plus a judge for free text reached 0.98 (F2).
- Users choose code for format, counts and required content (B11).
- TheAgentCompany uses a model in 29% of tasks and code elsewhere (E6).

### I6. It must be validated against people before it is trusted

Supported by every source that looked (C1 to C6, A19, B12). Two refinements:

- Agreement thresholds are conventions (C7). Agreement near the human level can hide a judge that is worse than people where people are sure (C4). The stronger form is a replacement test against the human ceiling (C1, C2) plus an estimate corrected for the judge's measured error rates (D5, D6).
- Validation does not carry across. A prompt tuned for one judge hurt another (B1). A judge's accuracy changed by 20 points with whose answers it judged (B8). Error rates must be measured per model under test, or shown not to differ.

### I7. The judge must be from a different model family than the models under test

Supported, and not enough.

- Self and family bias exist for GPT and Claude judges (A10), with same-family leakage smaller than same-model (A11: 8.9% and 2.8% against 23.6% for one pair).
- Bias follows similarity across families too (A12, r = 0.84), and models are converging.
- When the models under test come from several families, no single judge is outside all of them.
- A1, the usual citation, says it "cannot determine" the bias.

The sources' answer is a panel from several families with per-judge results (B1, A10, B7), and an estimate of each judge's family bias from the human-labelled sample (A10).

### I8. The judge must be blind to which model wrote the text

Supported for names: the label alone moved GPT-4's preference from 0.73 to 0.32 (A3). Not sufficient: GPT-4 recognised its own text 73.5% of the time without a label (A3), removing style features cut leakage roughly in half (A11), and paraphrasing did not help (A11).

### I9. Use a rubric of specific criteria

Supported for agreement between judges (B3: 0.09 to 0.48 [f]) and for diagnosis. Not established for agreement with people:

- B3's gains in correlation with people are small and not uniform. B4 gains 5.8 points of exact agreement.
- B5 (abstract only) finds a plain five-point rating correlates better with people on holistic qualities.
- B12: making a rubric clearer raised consensus among judges and not agreement with experts.
- B7: a longer rubric made judges stricter without making them more accurate.
- E2: specific criteria can be unrelated to the outcome. Two of seven were.

### I10. It stays a secondary measure that never changes the code-graded reward

No source tests this as a design. The attack results argue for it: text inside the graded answer can steer the judge (A17), and tested defences are weak. If the judge never touches the reward, a model under test gains nothing in the headline by writing for the judge.

### I11. Things the positions do not mention and the sources raise

- Leniency is the main error. Judges pass almost everything (A13: TPR above 96%, TNR below 25%; A19; E4). A validation sample of mostly good messages cannot see it. Bad messages must be planted or oversampled (D5's allocation rule).
- Pointwise against pairwise is a real choice with evidence both ways: pairwise flips more under distractors (A16) and is more robust to appended adversarial phrases (A17, Raina).
- One criterion per call (A14: scores given together correlate 0.979).
- The live customer is a Claude model. A Claude agent talking to a Claude customer is a same-family pair. Nothing read tests this exact case. A11 and H8 are the nearest.

---

## J. Not confirmed, or corrected

1. **Zheng et al. show self-enhancement bias.** Corrected. They report 10% and 25% higher win rates and say the study "cannot determine" the bias (A1).
2. **Thakur et al. use Cohen's kappa.** Corrected for v6: Scott's pi (A19).
3. **CoBBLEr's human to machine overlap of 49.6%.** Not confirmed. The ar5iv copy says 44% (A4). The other figure may be from a later version.
4. **Prometheus feedback preferred 58.67% of the time.** The abstract says 58.67%, the body 58.62% (B2).
5. **G-Eval's preference for model-written summaries, as a number.** Only in a figure (A18).
6. **Epsilon values 0.2, 0.15, 0.1 by annotator type in the alt-test.** Via fetch tool from the appendix. The raw results table uses those three values per dataset (C1).
7. **Venues.** ACL 2025 for C1, ICML 2026 for D5 and D6, ACL 2026 for H1: snippet only.
8. **The survey 2411.15594.** Only its first third was read through the fetch tool. Its own experiments on which fixes work were not seen (B13).
9. **"Reason before the score."** Not robustly supported. Helps in A2 and B6 (older models), small in A18, no gain or worse in A14, C1 and B7.
10. **A rule for the number of repeated judgments.** None found. Three, twenty and one hundred are in use (B10).
11. **Temperature 0 gives the same output every time on hosted models.** Not confirmed. Omega of 1 at temperature 0 is reported for local models (B10). Two papers said to show variation at temperature 0 on hosted models are snippet only (arXiv 2503.09347, and one titled "Same Input, Different Scores").
12. **A stronger judge than the graded model is needed.** No direct test on message quality. D7 is a theorem for binary scores. B8 and B9 are about correctness. D7 itself excepts tasks where judging is much easier than doing.
13. **Sample size for kappa.** Bujang and Baharum and McHugh could not be fetched (C7). The sizes in the digest come from C1, C2 and D5.
14. **Lead response time and qualification (HBR 2011).** Snippet only, and the summaries disagree (F3).
15. **Alibaba study: model labels validated at kappa above 0.8 on 500 items.** Snippet only. The paper's HTML returned 404 (E11).
16. **Human to rater-model ICC of .95 in Stable Personas.** Via fetch tool. The raw text search found .90 for agreement among the rater models (H2).
17. **Gaia2's timing tolerance values.** Not found in the text read (F2).
18. **A validated rubric for B2B sales mail (tone, clarity, completeness, next step).** Not found. The nearest are E1 (sales progress) and E7 (medical).
19. **A benchmark that scores an agent's notes about a simulated customer against the steered persona.** Not found (G10).
20. **A benchmark that uses a model to judge promptness.** Not found (F).
21. **That prompt-steered customers in business settings show reliability, budget sensitivity or risk tolerance.** Not tested anywhere read. H1 tests impatience, confusion, skepticism, incoherence. H2 tests a clinical trait. H3 tests the Big Five. SalesmenBench's five traits have no direct evidence either way.
22. **Chance baselines for PersonaMem, PersonaMem-v2 and PrefEval multiple choice (25%).** Our inference from four options. The papers do not state it (G5, G6).
23. **Chawla's human expert at about 75%.** Via fetch tool. The raw text search did not find the figure (G1).
24. **Same-family effects between a simulated customer and the agent under test.** Not tested anywhere read (I11).
25. **How to re-validate after a judge model is updated.** No source found (D9).

---

## K. Searches run

Web searches, one each unless noted: leniency and low specificity of judges; reporting judge evaluations with confidence intervals (two); surveys of LLM-as-a-judge from 2025 and 2026; follow-ups to the alternative annotator test; grading scales; CRM and sales agent benchmarks and conversation quality; customer service response rubrics; simulated clocks and response time in agent benchmarks; persona fidelity and caricature in user simulators; inferring user traits from conversation; opponent modelling in negotiation; prediction-powered inference for judges in 2026; self-inconsistency of judges; sample size for kappa; lead response time; business email quality.

Not searched: theory-of-mind benchmarks beyond the negotiation ones (FANToM, OpenToM, BigToM), long-term memory benchmarks beyond those in G (LoCoMo), dialogue quality metrics from before 2023 (USR, FED), psychometric work on rater training, and Google Scholar citation lists.
