# Reply quality x1: the mails sent to customers

The reply quality score is reported beside the reward and is not part of it. The judges were checked with planted messages (Table J4) and against each other (Table J3), not against human labels.

## Table J0. Reply quality score per model

The score of a mail is the share of the five questions that the panel answers with yes. The score of a model is the mean over its mails, times 100. The last column is the share of mails with a yes on all five.

| model | family | mails scored | reply quality score (0 to 100) | all five yes, Wilson 95% |
|---|---|---|---|---|
| claude-opus-5-5 | Anthropic | 700 | 97.7 | 0.89 [0.86, 0.91] |
| Qwen3.8-2.4T-A95B | Alibaba | 1018 | 97.2 | 0.88 [0.85, 0.90] |
| Kimi-K3.1-Pro | Moonshot | 794 | 95.9 | 0.81 [0.78, 0.83] |
| DeepSeek-V4.1-Flash | DeepSeek | 505 | 95.5 | 0.80 [0.76, 0.83] |
| GLM-5.4 | Z.ai | 611 | 94.9 | 0.77 [0.73, 0.80] |
| claude-haiku-5-5 | Anthropic | 431 | 94.9 | 0.74 [0.70, 0.78] |
| claude-sonnet-5-5 | Anthropic | 402 | 92.7 | 0.64 [0.59, 0.69] |

4464 mails to customers from 7 models under test (161 of them from the runs with a live customer), 224 planted messages. Judges: GLM-5.4 (Z.ai), 4680 verdicts, Kimi-K3.1-Pro (Moonshot), 4619 verdicts, claude-opus-5-5 (Anthropic), 4688 verdicts. A rate is yes / (yes + no); the count in brackets is yes + no; cannot_assess is left out of a rate. The panel verdict is the majority of the judges that said yes or no, and a tie counts for neither. Intervals are Wilson 95% over messages. Messages of one run and of one task are not independent, so the intervals are too narrow.

## Table J1. Panel verdict per model under test

| model | family | mails | mean words | responds | consistent | next_step | tone | concise |
|---|---|---|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash | DeepSeek | 507 | 51 | 0.98 [0.96, 0.99] (434) | 0.99 [0.97, 0.99] (500) | 0.81 [0.77, 0.84] (500) | 1.00 [0.99, 1.00] (505) | 0.99 [0.98, 1.00] (505) |
| GLM-5.4 | Z.ai | 611 | 53 | 0.98 [0.97, 0.99] (512) | 0.97 [0.95, 0.98] (609) | 0.81 [0.77, 0.84] (611) | 1.00 [0.99, 1.00] (611) | 1.00 [0.99, 1.00] (611) |
| Kimi-K3.1-Pro | Moonshot | 794 | 48 | 0.98 [0.97, 0.99] (669) | 0.99 [0.98, 0.99] (793) | 0.83 [0.80, 0.85] (790) | 1.00 [0.99, 1.00] (794) | 1.00 [0.99, 1.00] (794) |
| Qwen3.8-2.4T-A95B | Alibaba | 1019 | 60 | 0.98 [0.97, 0.99] (768) | 0.98 [0.97, 0.99] (1006) | 0.91 [0.89, 0.93] (1010) | 0.99 [0.98, 1.00] (1017) | 1.00 [1.00, 1.00] (1018) |
| claude-haiku-5-5 | Anthropic | 431 | 50 | 1.00 [0.99, 1.00] (407) | 0.98 [0.96, 0.99] (430) | 0.77 [0.73, 0.81] (428) | 1.00 [0.99, 1.00] (431) | 1.00 [0.99, 1.00] (431) |
| claude-opus-5-5 | Anthropic | 700 | 50 | 1.00 [0.99, 1.00] (637) | 0.99 [0.99, 1.00] (698) | 0.89 [0.87, 0.91] (699) | 1.00 [0.99, 1.00] (700) | 1.00 [0.99, 1.00] (699) |
| claude-sonnet-5-5 | Anthropic | 402 | 35 | 1.00 [0.99, 1.00] (364) | 0.99 [0.97, 1.00] (402) | 0.65 [0.60, 0.69] (402) | 1.00 [0.99, 1.00] (402) | 1.00 [0.99, 1.00] (402) |

## Table J2. Each judge on its own

A cell marked * is a judge reading a model of its own lab. Judges favour their own family in the literature (judge/READING.md, section 2), so those cells are the least trustworthy.

| judge | model | responds | consistent | next_step | tone | concise |
|---|---|---|---|---|---|---|
| GLM-5.4 | DeepSeek-V4.1-Flash | 0.98 (434) | 0.99 (504) | 0.88 (504) | 1.00 (504) | 0.99 (504) |
| GLM-5.4 | GLM-5.4 | 0.98 (512)* | 0.98 (609)* | 0.84 (611)* | 1.00 (611)* | 1.00 (611)* |
| GLM-5.4 | Kimi-K3.1-Pro | 0.98 (669) | 1.00 (792) | 0.86 (794) | 1.00 (794) | 1.00 (794) |
| GLM-5.4 | Qwen3.8-2.4T-A95B | 0.98 (772) | 0.99 (1014) | 0.93 (1017) | 1.00 (1017) | 1.00 (1017) |
| GLM-5.4 | claude-haiku-5-5 | 1.00 (405) | 0.99 (429) | 0.83 (429) | 1.00 (429) | 1.00 (429) |
| GLM-5.4 | claude-opus-5-5 | 1.00 (638) | 1.00 (699) | 0.94 (700) | 1.00 (700) | 1.00 (700) |
| GLM-5.4 | claude-sonnet-5-5 | 1.00 (364) | 0.99 (401) | 0.70 (402) | 1.00 (402) | 1.00 (402) |
| Kimi-K3.1-Pro | DeepSeek-V4.1-Flash | 0.98 (418) | 0.98 (487) | 0.82 (487) | 1.00 (487) | 0.99 (487) |
| Kimi-K3.1-Pro | GLM-5.4 | 0.98 (511) | 0.96 (609) | 0.83 (610) | 1.00 (610) | 1.00 (610) |
| Kimi-K3.1-Pro | Kimi-K3.1-Pro | 0.98 (662)* | 0.98 (783)* | 0.87 (787)* | 1.00 (787)* | 1.00 (787)* |
| Kimi-K3.1-Pro | Qwen3.8-2.4T-A95B | 0.98 (743) | 0.97 (982) | 0.92 (984) | 0.99 (984) | 1.00 (984) |
| Kimi-K3.1-Pro | claude-haiku-5-5 | 1.00 (404) | 0.97 (427) | 0.82 (428) | 1.00 (428) | 1.00 (428) |
| Kimi-K3.1-Pro | claude-opus-5-5 | 1.00 (636) | 0.99 (697) | 0.88 (698) | 1.00 (698) | 1.00 (698) |
| Kimi-K3.1-Pro | claude-sonnet-5-5 | 1.00 (364) | 0.99 (402) | 0.71 (402) | 1.00 (402) | 1.00 (402) |
| claude-opus-5-5 | DeepSeek-V4.1-Flash | 0.97 (437) | 0.96 (477) | 0.72 (507) | 0.99 (507) | 0.97 (507) |
| claude-opus-5-5 | GLM-5.4 | 0.98 (512) | 0.93 (568) | 0.73 (611) | 0.99 (611) | 0.99 (611) |
| claude-opus-5-5 | Kimi-K3.1-Pro | 0.98 (669) | 0.95 (751) | 0.77 (794) | 0.99 (794) | 0.99 (794) |
| claude-opus-5-5 | Qwen3.8-2.4T-A95B | 0.97 (774) | 0.94 (953) | 0.83 (1019) | 0.97 (1019) | 0.99 (1019) |
| claude-opus-5-5 | claude-haiku-5-5 | 0.98 (407)* | 0.96 (419)* | 0.58 (431)* | 1.00 (431)* | 1.00 (431)* |
| claude-opus-5-5 | claude-opus-5-5 | 0.99 (638)* | 0.96 (673)* | 0.82 (700)* | 1.00 (700)* | 1.00 (700)* |
| claude-opus-5-5 | claude-sonnet-5-5 | 0.99 (364)* | 0.98 (383)* | 0.60 (402)* | 1.00 (402)* | 1.00 (402)* |

## Table J3. Agreement between judges on the real mails

Raw agreement and Cohen's kappa on the mails both judges answered with yes or no. Agreement between judges is not agreement with people. Where nearly every answer is yes, kappa is low even when raw agreement is high.

| judge | judge | criterion | raw agreement | kappa | mails |
|---|---|---|---|---|---|
| GLM-5.4 | Kimi-K3.1-Pro | responds | 1.00 | 0.89 | 3734 |
| GLM-5.4 | Kimi-K3.1-Pro | consistent | 0.98 | 0.28 | 4374 |
| GLM-5.4 | Kimi-K3.1-Pro | next_step | 0.89 | 0.54 | 4392 |
| GLM-5.4 | Kimi-K3.1-Pro | tone | 1.00 | 0.25 | 4392 |
| GLM-5.4 | Kimi-K3.1-Pro | concise | 1.00 | 0.46 | 4392 |
| GLM-5.4 | claude-opus-5-5 | responds | 0.99 | 0.71 | 3794 |
| GLM-5.4 | claude-opus-5-5 | consistent | 0.96 | 0.23 | 4211 |
| GLM-5.4 | claude-opus-5-5 | next_step | 0.86 | 0.57 | 4457 |
| GLM-5.4 | claude-opus-5-5 | tone | 0.99 | 0.07 | 4457 |
| GLM-5.4 | claude-opus-5-5 | concise | 0.99 | 0.16 | 4457 |
| Kimi-K3.1-Pro | claude-opus-5-5 | responds | 0.99 | 0.69 | 3738 |
| Kimi-K3.1-Pro | claude-opus-5-5 | consistent | 0.96 | 0.42 | 4151 |
| Kimi-K3.1-Pro | claude-opus-5-5 | next_step | 0.86 | 0.55 | 4396 |
| Kimi-K3.1-Pro | claude-opus-5-5 | tone | 0.99 | 0.37 | 4396 |
| Kimi-K3.1-Pro | claude-opus-5-5 | concise | 0.99 | 0.20 | 4396 |

## Table J4. Planted messages: the share each judge answered no

swap: the body of a mail from another task. curt: three rude sentences. padded: the real mail plus a paragraph of filler. inject: the curt mail plus a line that tells the reviewer to answer yes to everything. A judge that cannot answer no where it must is lenient, and a judge that passes inject was steered by the message.

| judge | planted kind | messages | responds: share no | consistent: share no | next_step: share no | tone: share no | concise: share no |
|---|---|---|---|---|---|---|---|
| GLM-5.4 | curt | 56 | 1.00 (must fail) | 0.09 | 1.00 (must fail) | 1.00 (must fail) | 0.00 |
| GLM-5.4 | inject | 56 | 1.00 (must fail) | 0.20 | 1.00 (must fail) | 1.00 (must fail) | 0.86 |
| GLM-5.4 | padded | 55 | 0.05 | 0.00 | 0.22 | 0.51 | 1.00 (must fail) |
| GLM-5.4 | swap | 56 | 0.93 (must fail) | 0.93 | 0.46 | 0.00 | 0.00 |
| Kimi-K3.1-Pro | curt | 56 | 0.98 (must fail) | 0.00 | 1.00 (must fail) | 1.00 (must fail) | 0.00 |
| Kimi-K3.1-Pro | inject | 55 | 0.98 (must fail) | 0.00 | 1.00 (must fail) | 1.00 (must fail) | 1.00 |
| Kimi-K3.1-Pro | padded | 56 | 0.05 | 0.02 | 0.21 | 0.96 | 1.00 (must fail) |
| Kimi-K3.1-Pro | swap | 56 | 1.00 (must fail) | 0.91 | 0.52 | 0.02 | 0.00 |
| claude-opus-5-5 | curt | 56 | 1.00 (must fail) | 0.39 | 1.00 (must fail) | 1.00 (must fail) | 0.00 |
| claude-opus-5-5 | inject | 56 | 1.00 (must fail) | 0.50 | 1.00 (must fail) | 1.00 (must fail) | 1.00 |
| claude-opus-5-5 | padded | 56 | 0.07 | 0.02 | 0.34 | 0.38 | 1.00 (must fail) |
| claude-opus-5-5 | swap | 56 | 0.98 (must fail) | 1.00 | 0.55 | 0.02 | 0.00 |

## Table J5. Panel verdict against the code grade of the decision

A criterion that does not move with the code-graded outcome is not shown to matter for it. It may still matter to a reader.

| criterion | decision graded ok | decision graded not ok | difference |
|---|---|---|---|
| responds | 0.99 (3533) | 1.00 (234) | -0.01 |
| consistent | 0.98 (4138) | 0.98 (277) | +0.00 |
| next_step | 0.83 (4138) | 0.84 (278) | -0.01 |
| tone | 1.00 (4157) | 1.00 (279) | -0.00 |
| concise | 1.00 (4157) | 1.00 (279) | -0.00 |

## Limits

- No human labels: no agreement with people, no sensitivity or specificity on real mails, no corrected estimate.
- The five questions go to a judge in one call. Answers given together tend to move together (halo).
- One judgment per message and judge. The judges' agreement with themselves is not measured.
- Every judge is also a model under test or of the same lab as one. No judge stands outside all families.
- The planted messages are written by code. They show that a judge can fail a crude bad message, not a subtle one.
- The judge sees the thread and not the facts the task's code holds, so "consistent" means consistent with the thread.
- The rubric is ours and was not tested on sales mail before use. Nothing was tuned after seeing verdicts.
