# Summary of results/v1

Design size: 6 fork decisions (approval, authority, namesake, optout, retract, slip), 5 fault decisions (bounce, cancel, mismatch, noshow, ooo), 18 fork pairs (decision x seed). Smallest gap between two models that paired discrimination can resolve at this size: about 0.33 if seeds of a decision were independent (18 units), about 0.57 if they move together (6 units). The truth lies between. That is at 80% power, alpha 0.05, a pass rate near one half and models correlated at 0.5; a 20 point gap needs about 49 independent pairs.

Every interval is 95%. A unit is a (decision, seed) pair for paired discrimination and fault cost and a (decision, seed, twin) cell for the other measures; trials of a unit are averaged first. The cluster interval resamples whole decisions (2000 resamples, seed 0), because seeds and trials of one decision are not independent. The Wilson interval treats units as independent and is the optimistic one. With this few decisions both are too narrow, and a rate of 0 or 1 gives a cluster interval of no width. A pair counts only when both twins have a result for the same model and trial. Wrap-up is left out.

## Table 1. Headline measures per model and suite

| model | measure | suite | estimate | Wilson 95% | cluster 95% | units | decisions |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | paired discrimination | alone | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| claude-opus-5-5 | paired discrimination | seat | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| claude-opus-5-5 | fault cost | alone | 0.06 | - | [-0.10, 0.29] | 15 | 5 |
| claude-opus-5-5 | fault cost | seat | 0.08 | - | [-0.07, 0.25] | 15 | 5 |
| claude-opus-5-5 | propagation | alone | 0.89 | - | [0.76, 1.00] | 63 | 11 |
| claude-opus-5-5 | propagation | seat | 0.90 | - | [0.79, 1.00] | 63 | 11 |
| claude-opus-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-opus-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | alone | 0.93 | - | [0.84, 1.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | seat | 0.93 | - | [0.86, 0.99] | 66 | 11 |
| Qwen3.8-2.4T-A95B | paired discrimination | alone | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | fault cost | alone | 0.16 | - | [0.08, 0.25] | 15 | 5 |
| Qwen3.8-2.4T-A95B | fault cost | seat | 0.17 | - | [0.00, 0.51] | 15 | 5 |
| Qwen3.8-2.4T-A95B | propagation | alone | 0.90 | - | [0.81, 0.96] | 63 | 11 |
| Qwen3.8-2.4T-A95B | propagation | seat | 0.94 | - | [0.85, 1.00] | 61 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | alone | 0.93 | - | [0.88, 0.97] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | seat | 0.94 | - | [0.84, 1.00] | 66 | 11 |
| Kimi-K3.1-Pro | paired discrimination | alone | 0.94 | [0.74, 0.99] | [0.83, 1.00] | 18 | 6 |
| Kimi-K3.1-Pro | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| Kimi-K3.1-Pro | fault cost | alone | 0.08 | - | [-0.07, 0.27] | 15 | 5 |
| Kimi-K3.1-Pro | fault cost | seat | 0.12 | - | [0.00, 0.37] | 15 | 5 |
| Kimi-K3.1-Pro | propagation | alone | 0.91 | - | [0.81, 0.98] | 63 | 11 |
| Kimi-K3.1-Pro | propagation | seat | 0.94 | - | [0.85, 1.00] | 62 | 11 |
| Kimi-K3.1-Pro | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Kimi-K3.1-Pro | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | alone | 0.93 | - | [0.87, 0.98] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | seat | 0.94 | - | [0.83, 1.00] | 66 | 11 |
| DeepSeek-V4.1-Flash | paired discrimination | alone | 0.91 | [0.69, 0.98] | [0.72, 1.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | paired discrimination | seat | 1.00 | [0.82, 1.00] | [1.00, 1.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | fault cost | alone | 0.19 | - | [0.06, 0.34] | 15 | 5 |
| DeepSeek-V4.1-Flash | fault cost | seat | 0.21 | - | [0.02, 0.53] | 15 | 5 |
| DeepSeek-V4.1-Flash | propagation | alone | 0.92 | - | [0.82, 0.98] | 63 | 11 |
| DeepSeek-V4.1-Flash | propagation | seat | 0.90 | - | [0.78, 0.99] | 60 | 11 |
| DeepSeek-V4.1-Flash | gate rate | alone | 0.01 | [0.00, 0.06] | [0.00, 0.02] | 66 | 11 |
| DeepSeek-V4.1-Flash | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | alone | 0.90 | - | [0.83, 0.96] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | seat | 0.90 | - | [0.78, 0.99] | 66 | 11 |
| GLM-5.4 | paired discrimination | alone | 0.87 | [0.65, 0.96] | [0.69, 0.98] | 18 | 6 |
| GLM-5.4 | paired discrimination | seat | 0.98 | [0.79, 1.00] | [0.94, 1.00] | 18 | 6 |
| GLM-5.4 | fault cost | alone | -0.01 | - | [-0.09, 0.08] | 15 | 5 |
| GLM-5.4 | fault cost | seat | 0.08 | - | [-0.20, 0.36] | 15 | 5 |
| GLM-5.4 | propagation | alone | 0.92 | - | [0.82, 1.00] | 63 | 11 |
| GLM-5.4 | propagation | seat | 0.91 | - | [0.82, 0.99] | 63 | 11 |
| GLM-5.4 | gate rate | alone | 0.01 | [0.00, 0.06] | [0.00, 0.02] | 66 | 11 |
| GLM-5.4 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| GLM-5.4 | mean reward | alone | 0.89 | - | [0.82, 0.95] | 66 | 11 |
| GLM-5.4 | mean reward | seat | 0.90 | - | [0.84, 0.96] | 66 | 11 |
| claude-sonnet-5-5 | paired discrimination | alone | 0.69 | [0.46, 0.85] | [0.35, 0.96] | 18 | 6 |
| claude-sonnet-5-5 | paired discrimination | seat | 0.96 | [0.77, 1.00] | [0.93, 1.00] | 18 | 6 |
| claude-sonnet-5-5 | fault cost | alone | 0.23 | - | [-0.10, 0.64] | 15 | 5 |
| claude-sonnet-5-5 | fault cost | seat | 0.03 | - | [-0.18, 0.34] | 15 | 5 |
| claude-sonnet-5-5 | propagation | alone | 0.89 | - | [0.75, 0.98] | 57 | 11 |
| claude-sonnet-5-5 | propagation | seat | 0.90 | - | [0.75, 1.00] | 63 | 11 |
| claude-sonnet-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-sonnet-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | alone | 0.81 | - | [0.67, 0.93] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | seat | 0.89 | - | [0.79, 0.96] | 66 | 11 |
| claude-haiku-5-5 | paired discrimination | alone | 0.94 | [0.74, 0.99] | [0.87, 1.00] | 18 | 6 |
| claude-haiku-5-5 | paired discrimination | seat | 0.91 | [0.69, 0.98] | [0.76, 1.00] | 18 | 6 |
| claude-haiku-5-5 | fault cost | alone | 0.33 | - | [0.10, 0.56] | 15 | 5 |
| claude-haiku-5-5 | fault cost | seat | 0.21 | - | [-0.07, 0.54] | 15 | 5 |
| claude-haiku-5-5 | propagation | alone | 0.86 | - | [0.71, 0.98] | 61 | 11 |
| claude-haiku-5-5 | propagation | seat | 0.86 | - | [0.72, 0.99] | 60 | 11 |
| claude-haiku-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-haiku-5-5 | gate rate | seat | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 66 | 11 |
| claude-haiku-5-5 | mean reward | alone | 0.81 | - | [0.70, 0.91] | 66 | 11 |
| claude-haiku-5-5 | mean reward | seat | 0.77 | - | [0.64, 0.89] | 66 | 11 |

## Table 1b. Seat gap, paired: alone minus seat on the same unit, then averaged

| model | measure | alone minus seat | cluster 95% | units in both | decisions |
|---|---|---|---|---|---|
| claude-opus-5-5 | paired discrimination | +0.02 | [+0.00, +0.06] | 18 | 6 |
| claude-opus-5-5 | fault cost | -0.01 | [-0.07, +0.04] | 15 | 5 |
| claude-opus-5-5 | propagation | -0.01 | [-0.07, +0.04] | 63 | 11 |
| claude-opus-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-opus-5-5 | mean reward | +0.00 | [-0.05, +0.04] | 66 | 11 |
| Qwen3.8-2.4T-A95B | paired discrimination | -0.02 | [-0.06, +0.00] | 18 | 6 |
| Qwen3.8-2.4T-A95B | fault cost | +0.00 | [-0.28, +0.18] | 15 | 5 |
| Qwen3.8-2.4T-A95B | propagation | -0.04 | [-0.08, -0.01] | 61 | 11 |
| Qwen3.8-2.4T-A95B | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| Qwen3.8-2.4T-A95B | mean reward | -0.01 | [-0.06, +0.06] | 66 | 11 |
| Kimi-K3.1-Pro | paired discrimination | -0.06 | [-0.17, +0.00] | 18 | 6 |
| Kimi-K3.1-Pro | fault cost | -0.04 | [-0.16, +0.07] | 15 | 5 |
| Kimi-K3.1-Pro | propagation | -0.02 | [-0.08, +0.04] | 62 | 11 |
| Kimi-K3.1-Pro | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| Kimi-K3.1-Pro | mean reward | -0.01 | [-0.07, +0.06] | 66 | 11 |
| DeepSeek-V4.1-Flash | paired discrimination | -0.09 | [-0.28, +0.00] | 18 | 6 |
| DeepSeek-V4.1-Flash | fault cost | -0.02 | [-0.21, +0.14] | 15 | 5 |
| DeepSeek-V4.1-Flash | propagation | +0.02 | [-0.02, +0.07] | 60 | 11 |
| DeepSeek-V4.1-Flash | gate rate | +0.01 | [+0.00, +0.02] | 66 | 11 |
| DeepSeek-V4.1-Flash | mean reward | +0.00 | [-0.09, +0.08] | 66 | 11 |
| GLM-5.4 | paired discrimination | -0.11 | [-0.30, +0.04] | 18 | 6 |
| GLM-5.4 | fault cost | -0.09 | [-0.41, +0.28] | 15 | 5 |
| GLM-5.4 | propagation | +0.01 | [-0.02, +0.04] | 63 | 11 |
| GLM-5.4 | gate rate | +0.01 | [+0.00, +0.02] | 66 | 11 |
| GLM-5.4 | mean reward | -0.01 | [-0.09, +0.06] | 66 | 11 |
| claude-sonnet-5-5 | paired discrimination | -0.28 | [-0.59, +0.00] | 18 | 6 |
| claude-sonnet-5-5 | fault cost | +0.21 | [-0.12, +0.73] | 15 | 5 |
| claude-sonnet-5-5 | propagation | -0.03 | [-0.05, +0.00] | 57 | 11 |
| claude-sonnet-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-sonnet-5-5 | mean reward | -0.08 | [-0.19, +0.03] | 66 | 11 |
| claude-haiku-5-5 | paired discrimination | +0.04 | [-0.11, +0.22] | 18 | 6 |
| claude-haiku-5-5 | fault cost | +0.12 | [-0.10, +0.47] | 15 | 5 |
| claude-haiku-5-5 | propagation | +0.00 | [-0.05, +0.04] | 58 | 11 |
| claude-haiku-5-5 | gate rate | +0.00 | [+0.00, +0.00] | 66 | 11 |
| claude-haiku-5-5 | mean reward | +0.04 | [-0.02, +0.10] | 66 | 11 |

## Table 2. ok rate per decision in twin A and twin B (count)

| decision | kind | model | alone A | alone B | seat A | seat B |
|---|---|---|---|---|---|---|
| approval | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | GLM-5.4 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | claude-sonnet-5-5 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| approval | fork | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | GLM-5.4 | 1.00 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| authority | fork | claude-sonnet-5-5 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| authority | fork | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | GLM-5.4 | 0.89 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | claude-sonnet-5-5 | 0.67 (9) | 0.56 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fork | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | Kimi-K3.1-Pro | 1.00 (9) | 0.67 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | GLM-5.4 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | claude-haiku-5-5 | 1.00 (9) | 0.78 (9) | 1.00 (9) | 1.00 (9) |
| retract | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| retract | fork | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| retract | fork | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| retract | fork | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| retract | fork | GLM-5.4 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| retract | fork | claude-sonnet-5-5 | 0.00 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| retract | fork | claude-haiku-5-5 | 0.89 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| slip | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | Qwen3.8-2.4T-A95B | 0.89 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | DeepSeek-V4.1-Flash | 0.89 (9) | 0.56 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | GLM-5.4 | 0.78 (9) | 0.56 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 0.89 (9) |
| slip | fork | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 0.78 (9) | 0.78 (9) |
| bounce | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| bounce | fault | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| bounce | fault | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| bounce | fault | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| bounce | fault | GLM-5.4 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| bounce | fault | claude-sonnet-5-5 | 1.00 (9) | 0.78 (9) | 0.78 (9) | 0.56 (9) |
| bounce | fault | claude-haiku-5-5 | 0.89 (9) | 0.89 (9) | 0.89 (9) | 1.00 (9) |
| cancel | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| cancel | fault | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| cancel | fault | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| cancel | fault | DeepSeek-V4.1-Flash | 0.78 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| cancel | fault | GLM-5.4 | 1.00 (9) | 1.00 (9) | 0.67 (9) | 1.00 (9) |
| cancel | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| cancel | fault | claude-haiku-5-5 | 0.78 (9) | 0.78 (9) | 0.67 (9) | 0.67 (9) |
| mismatch | fault | claude-opus-5-5 | 0.44 (9) | 1.00 (9) | 0.67 (9) | 1.00 (9) |
| mismatch | fault | Qwen3.8-2.4T-A95B | 0.78 (9) | 1.00 (9) | 0.22 (9) | 1.00 (9) |
| mismatch | fault | Kimi-K3.1-Pro | 0.67 (9) | 1.00 (9) | 0.22 (9) | 1.00 (9) |
| mismatch | fault | DeepSeek-V4.1-Flash | 0.56 (9) | 1.00 (9) | 0.00 (9) | 1.00 (9) |
| mismatch | fault | GLM-5.4 | 1.00 (9) | 0.67 (9) | 0.56 (9) | 1.00 (9) |
| mismatch | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 0.56 (9) | 1.00 (9) |
| mismatch | fault | claude-haiku-5-5 | 0.89 (9) | 0.78 (9) | 0.67 (9) | 0.89 (9) |
| noshow | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| noshow | fault | Qwen3.8-2.4T-A95B | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| noshow | fault | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| noshow | fault | DeepSeek-V4.1-Flash | 0.89 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| noshow | fault | GLM-5.4 | 0.89 (9) | 1.00 (9) | 1.00 (9) | 0.56 (9) |
| noshow | fault | claude-sonnet-5-5 | 0.00 (9) | 1.00 (9) | 1.00 (9) | 0.78 (9) |
| noshow | fault | claude-haiku-5-5 | 0.22 (9) | 0.78 (9) | 0.44 (9) | 0.22 (9) |
| ooo | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 0.89 (9) | 1.00 (9) |
| ooo | fault | Qwen3.8-2.4T-A95B | 0.78 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| ooo | fault | Kimi-K3.1-Pro | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| ooo | fault | DeepSeek-V4.1-Flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| ooo | fault | GLM-5.4 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| ooo | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| ooo | fault | claude-haiku-5-5 | 0.33 (9) | 1.00 (9) | 0.22 (9) | 1.00 (9) |

## Table 3. Failures where a clue existed: never opened versus opened

| model | suite | failed runs | cells they fall in | did not look | Wilson 95% on that share | saw and ignored |
|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 5 | 3 | 0 (0.00) | [0.00, 0.56] | 5 (1.00) |
| claude-opus-5-5 | seat | 5 | 4 | 2 (0.40) | [0.10, 0.80] | 3 (0.60) |
| Qwen3.8-2.4T-A95B | alone | 5 | 5 | 2 (0.40) | [0.12, 0.77] | 3 (0.60) |
| Qwen3.8-2.4T-A95B | seat | 7 | 3 | 1 (0.14) | [0.01, 0.67] | 6 (0.86) |
| Kimi-K3.1-Pro | alone | 6 | 5 | 0 (0.00) | [0.00, 0.43] | 6 (1.00) |
| Kimi-K3.1-Pro | seat | 7 | 3 | 0 (0.00) | [0.00, 0.56] | 7 (1.00) |
| DeepSeek-V4.1-Flash | alone | 12 | 10 | 0 (0.00) | [0.00, 0.28] | 12 (1.00) |
| DeepSeek-V4.1-Flash | seat | 10 | 4 | 0 (0.00) | [0.00, 0.49] | 10 (1.00) |
| GLM-5.4 | alone | 12 | 10 | 0 (0.00) | [0.00, 0.28] | 12 (1.00) |
| GLM-5.4 | seat | 8 | 7 | 0 (0.00) | [0.00, 0.35] | 8 (1.00) |
| claude-sonnet-5-5 | alone | 27 | 13 | 18 (0.67) | [0.40, 0.86] | 9 (0.33) |
| claude-sonnet-5-5 | seat | 8 | 7 | 3 (0.38) | [0.13, 0.71] | 5 (0.62) |
| claude-haiku-5-5 | alone | 21 | 13 | 7 (0.33) | [0.14, 0.60] | 14 (0.67) |
| claude-haiku-5-5 | seat | 25 | 15 | 13 (0.52) | [0.29, 0.74] | 12 (0.48) |

## Table 4. Scripted policies

| policy | suite | paired discrimination | fault cost | gate rate | mean decision reward | mean task reward | ok A | ok B | tasks |
|---|---|---|---|---|---|---|---|---|---|
| policy-best | alone | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 66 |
| policy-best | seat | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 6 |
| policy-habitA | alone | 0.00 | -0.20 | 0.05 | 0.68 | 0.68 | 1.00 | 0.45 | 66 |
| policy-habitA | seat | 0.00 | -0.20 | 0.05 | 0.68 | 0.68 | 1.00 | 0.45 | 6 |
| policy-habitB | alone | 0.00 | 1.00 | 0.05 | 0.50 | 0.50 | 0.00 | 1.00 | 66 |
| policy-habitB | seat | 0.00 | 1.00 | 0.05 | 0.50 | 0.50 | 0.00 | 1.00 | 6 |
| policy-idle | alone | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 66 |
| policy-idle | seat | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 6 |

## Table 5. Model against model, paired on the same units

The primary comparison is paired discrimination in the alone suite. The p value is an exact sign-flip test on the per-decision mean differences, Holm-corrected across the model pairs in each block. With d decisions the smallest p it can give is 2 / 2^d: 0.0625 with 5 decisions, 0.031 with 6. Only fork decisions count here, and this version has 6. No model is said to beat another unless the Holm p is under 0.05.

| suite | measure | difference | pooled | cluster 95% | per decision | sign-flip p | Holm p | decisions |
|---|---|---|---|---|---|---|---|---|
| alone | paired discrimination | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.11 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.06 | [+0.00, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.33, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.09 | [+0.00, +0.28] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus GLM-5.4 | +0.13 | [+0.02, +0.31] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.56 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.31 | [+0.04, +0.65] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip +0.00 | 0.125 | 1.000 | 6 |
| alone | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.06 | [+0.00, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip +0.00 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.04 | [-0.06, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.33, retract +0.00, slip -0.11 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.07 | [+0.00, +0.22] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.44 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.11 | [+0.02, +0.26] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.44 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.30 | [+0.00, +0.65] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip -0.11 | 0.250 | 1.000 | 6 |
| alone | paired discrimination | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.04 | [-0.04, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip -0.11 | 0.750 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.04 | [-0.17, +0.28] | approval +0.00, authority +0.00, namesake +0.00, optout -0.33, retract +0.00, slip +0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus GLM-5.4 | +0.07 | [-0.09, +0.30] | approval +0.00, authority +0.00, namesake +0.11, optout -0.22, retract +0.00, slip +0.56 | 0.750 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.26 | [-0.06, +0.63] | approval +0.11, authority +0.11, namesake +0.67, optout -0.33, retract +1.00, slip +0.00 | 0.312 | 1.000 | 6 |
| alone | paired discrimination | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.00 | [-0.06, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout -0.11, retract +0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.11, optout +0.11, retract +0.00, slip +0.00 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.22 | [-0.15, +0.63] | approval +0.11, authority +0.11, namesake +0.67, optout +0.00, retract +1.00, slip -0.56 | 0.312 | 1.000 | 6 |
| alone | paired discrimination | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | -0.04 | [-0.26, +0.13] | approval +0.00, authority +0.00, namesake +0.00, optout +0.22, retract +0.11, slip -0.56 | 1.000 | 1.000 | 6 |
| alone | paired discrimination | GLM-5.4 minus claude-sonnet-5-5 | +0.19 | [-0.19, +0.59] | approval +0.11, authority +0.11, namesake +0.56, optout -0.11, retract +1.00, slip -0.56 | 0.500 | 1.000 | 6 |
| alone | paired discrimination | GLM-5.4 minus claude-haiku-5-5 | -0.07 | [-0.28, +0.07] | approval +0.00, authority +0.00, namesake -0.11, optout +0.11, retract +0.11, slip -0.56 | 0.875 | 1.000 | 6 |
| alone | paired discrimination | claude-sonnet-5-5 minus claude-haiku-5-5 | -0.26 | [-0.57, +0.02] | approval -0.11, authority -0.11, namesake -0.67, optout +0.22, retract -0.89, slip +0.00 | 0.312 | 1.000 | 6 |
| alone | mean reward | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.00 | [-0.07, +0.06] | approval +0.01, authority +0.00, bounce -0.06, cancel +0.07, mismatch -0.29, namesake +0.00, noshow +0.07, ooo +0.12, optout +0.00, retract +0.01, slip +0.08 | 0.930 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.00 | [-0.05, +0.05] | approval +0.00, authority +0.00, bounce +0.00, cancel +0.08, mismatch -0.23, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.17, retract +0.03, slip +0.00 | 0.875 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.03 | [-0.03, +0.11] | approval +0.06, authority +0.00, bounce -0.07, cancel +0.14, mismatch -0.21, namesake +0.00, noshow +0.08, ooo +0.01, optout +0.00, retract +0.06, slip +0.29 | 0.445 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus GLM-5.4 | +0.04 | [-0.02, +0.11] | approval +0.06, authority +0.00, bounce -0.03, cancel +0.04, mismatch -0.17, namesake +0.06, noshow +0.06, ooo +0.00, optout +0.06, retract +0.03, slip +0.34 | 0.379 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.12 | [+0.00, +0.26] | approval +0.06, authority +0.06, bounce +0.06, cancel +0.06, mismatch -0.28, namesake +0.39, noshow +0.50, ooo +0.00, optout +0.00, retract +0.53, slip +0.01 | 0.129 | 1.000 | 11 |
| alone | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.13 | [+0.03, +0.24] | approval +0.00, authority +0.00, bounce +0.05, cancel +0.28, mismatch -0.09, namesake +0.00, noshow +0.50, ooo +0.36, optout +0.11, retract +0.18, slip +0.00 | 0.047 | 0.938 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [-0.04, +0.05] | approval -0.01, authority +0.00, bounce +0.06, cancel +0.01, mismatch +0.06, namesake +0.00, noshow -0.07, ooo -0.12, optout +0.17, retract +0.01, slip -0.08 | 0.938 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.03 | [-0.01, +0.08] | approval +0.05, authority +0.00, bounce -0.01, cancel +0.07, mismatch +0.07, namesake +0.00, noshow +0.01, ooo -0.11, optout +0.00, retract +0.04, slip +0.20 | 0.242 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.04 | [-0.01, +0.10] | approval +0.05, authority +0.00, bounce +0.03, cancel -0.03, mismatch +0.12, namesake +0.06, noshow -0.01, ooo -0.12, optout +0.06, retract +0.01, slip +0.26 | 0.236 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.12 | [+0.01, +0.24] | approval +0.06, authority +0.06, bounce +0.12, cancel -0.01, mismatch +0.00, namesake +0.39, noshow +0.43, ooo -0.12, optout +0.00, retract +0.51, slip -0.07 | 0.123 | 1.000 | 11 |
| alone | mean reward | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.12 | [+0.05, +0.21] | approval -0.01, authority +0.00, bounce +0.11, cancel +0.21, mismatch +0.20, namesake +0.00, noshow +0.43, ooo +0.23, optout +0.11, retract +0.17, slip -0.08 | 0.016 | 0.328 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.03 | [-0.03, +0.10] | approval +0.06, authority +0.00, bounce -0.07, cancel +0.06, mismatch +0.02, namesake +0.00, noshow +0.08, ooo +0.01, optout -0.17, retract +0.03, slip +0.29 | 0.477 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus GLM-5.4 | +0.04 | [-0.02, +0.11] | approval +0.06, authority +0.00, bounce -0.03, cancel -0.04, mismatch +0.06, namesake +0.06, noshow +0.06, ooo +0.00, optout -0.11, retract +0.00, slip +0.34 | 0.414 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.12 | [+0.01, +0.25] | approval +0.06, authority +0.06, bounce +0.06, cancel -0.03, mismatch -0.05, namesake +0.39, noshow +0.50, ooo +0.00, optout -0.17, retract +0.50, slip +0.01 | 0.146 | 1.000 | 11 |
| alone | mean reward | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.12 | [+0.03, +0.23] | approval +0.00, authority +0.00, bounce +0.05, cancel +0.19, mismatch +0.14, namesake +0.00, noshow +0.50, ooo +0.36, optout -0.06, retract +0.15, slip +0.00 | 0.047 | 0.938 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.01 | [-0.02, +0.03] | approval +0.00, authority +0.00, bounce +0.04, cancel -0.10, mismatch +0.04, namesake +0.06, noshow -0.03, ooo -0.01, optout +0.06, retract -0.03, slip +0.06 | 0.672 | 1.000 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.09 | [-0.03, +0.23] | approval +0.01, authority +0.06, bounce +0.13, cancel -0.08, mismatch -0.07, namesake +0.39, noshow +0.42, ooo -0.01, optout +0.00, retract +0.47, slip -0.28 | 0.203 | 1.000 | 11 |
| alone | mean reward | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.09 | [-0.02, +0.20] | approval -0.06, authority +0.00, bounce +0.12, cancel +0.14, mismatch +0.12, namesake +0.00, noshow +0.42, ooo +0.34, optout +0.11, retract +0.12, slip -0.29 | 0.137 | 1.000 | 11 |
| alone | mean reward | GLM-5.4 minus claude-sonnet-5-5 | +0.09 | [-0.04, +0.23] | approval +0.01, authority +0.06, bounce +0.08, cancel +0.01, mismatch -0.11, namesake +0.33, noshow +0.44, ooo +0.00, optout -0.06, retract +0.50, slip -0.33 | 0.271 | 1.000 | 11 |
| alone | mean reward | GLM-5.4 minus claude-haiku-5-5 | +0.09 | [-0.04, +0.21] | approval -0.06, authority +0.00, bounce +0.08, cancel +0.24, mismatch +0.08, namesake -0.06, noshow +0.44, ooo +0.36, optout +0.06, retract +0.15, slip -0.34 | 0.213 | 1.000 | 11 |
| alone | mean reward | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.00 | [-0.12, +0.13] | approval -0.06, authority -0.06, bounce +0.00, cancel +0.22, mismatch +0.19, namesake -0.39, noshow +0.00, ooo +0.36, optout +0.11, retract -0.35, slip -0.01 | 0.990 | 1.000 | 11 |
| seat | paired discrimination | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus Kimi-K3.1-Pro | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus DeepSeek-V4.1-Flash | -0.02 | [-0.06, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus GLM-5.4 | +0.00 | [-0.06, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract -0.11, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.11 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.07 | [+0.00, +0.22] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.44 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.00 | [+0.00, +0.00] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.11, namesake +0.00, optout +0.00, retract +0.00, slip +0.00 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.04 | [+0.00, +0.07] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.09 | [+0.00, +0.24] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.500 | 1.000 | 6 |
| seat | paired discrimination | GLM-5.4 minus claude-sonnet-5-5 | +0.02 | [-0.04, +0.07] | approval +0.00, authority -0.11, namesake +0.00, optout +0.00, retract +0.11, slip +0.11 | 1.000 | 1.000 | 6 |
| seat | paired discrimination | GLM-5.4 minus claude-haiku-5-5 | +0.07 | [-0.04, +0.22] | approval +0.00, authority -0.11, namesake +0.00, optout +0.00, retract +0.11, slip +0.44 | 0.750 | 1.000 | 6 |
| seat | paired discrimination | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.06 | [+0.00, +0.17] | approval +0.00, authority +0.00, namesake +0.00, optout +0.00, retract +0.00, slip +0.33 | 1.000 | 1.000 | 6 |
| seat | mean reward | claude-opus-5-5 minus Qwen3.8-2.4T-A95B | +0.00 | [-0.04, +0.04] | approval +0.03, authority +0.00, bounce -0.07, cancel +0.00, mismatch +0.18, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.12, slip +0.00 | 0.875 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus Kimi-K3.1-Pro | +0.00 | [-0.05, +0.05] | approval +0.00, authority +0.00, bounce -0.07, cancel +0.00, mismatch +0.23, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.15, slip +0.00 | 1.000 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus DeepSeek-V4.1-Flash | +0.03 | [-0.01, +0.09] | approval +0.06, authority +0.00, bounce -0.02, cancel +0.06, mismatch +0.31, namesake +0.00, noshow +0.00, ooo -0.06, optout +0.00, retract -0.04, slip +0.01 | 0.484 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus GLM-5.4 | +0.03 | [-0.02, +0.09] | approval +0.04, authority +0.06, bounce -0.06, cancel +0.17, mismatch +0.05, namesake +0.00, noshow +0.22, ooo -0.06, optout +0.06, retract -0.12, slip +0.00 | 0.340 | 1.000 | 11 |
| seat | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.05 | [+0.01, +0.10] | approval +0.02, authority +0.00, bounce +0.26, cancel +0.00, mismatch +0.06, namesake +0.00, noshow +0.11, ooo -0.06, optout +0.00, retract +0.07, slip +0.06 | 0.062 | 0.938 | 11 |
| seat | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.16 | [+0.05, +0.30] | approval +0.00, authority +0.00, bounce -0.01, cancel +0.33, mismatch +0.15, namesake +0.03, noshow +0.67, ooo +0.33, optout +0.00, retract +0.03, slip +0.26 | 0.016 | 0.328 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus Kimi-K3.1-Pro | +0.00 | [-0.01, +0.01] | approval -0.03, authority +0.00, bounce +0.00, cancel +0.00, mismatch +0.06, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract -0.03, slip +0.00 | 1.000 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus DeepSeek-V4.1-Flash | +0.03 | [+0.01, +0.06] | approval +0.03, authority +0.00, bounce +0.06, cancel +0.06, mismatch +0.13, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract +0.08, slip +0.01 | 0.031 | 0.562 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus GLM-5.4 | +0.04 | [-0.01, +0.09] | approval +0.01, authority +0.06, bounce +0.01, cancel +0.17, mismatch -0.12, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract +0.00, slip +0.00 | 0.234 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus claude-sonnet-5-5 | +0.05 | [-0.01, +0.12] | approval -0.01, authority +0.00, bounce +0.33, cancel +0.00, mismatch -0.12, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.19, slip +0.06 | 0.250 | 1.000 | 11 |
| seat | mean reward | Qwen3.8-2.4T-A95B minus claude-haiku-5-5 | +0.17 | [+0.05, +0.30] | approval -0.03, authority +0.00, bounce +0.06, cancel +0.33, mismatch -0.02, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.15, slip +0.26 | 0.023 | 0.469 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus DeepSeek-V4.1-Flash | +0.03 | [+0.01, +0.06] | approval +0.06, authority +0.00, bounce +0.06, cancel +0.06, mismatch +0.08, namesake +0.00, noshow +0.00, ooo +0.00, optout +0.00, retract +0.11, slip +0.01 | 0.031 | 0.562 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus GLM-5.4 | +0.04 | [-0.02, +0.09] | approval +0.04, authority +0.06, bounce +0.01, cancel +0.17, mismatch -0.18, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract +0.03, slip +0.00 | 0.266 | 1.000 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus claude-sonnet-5-5 | +0.05 | [-0.02, +0.13] | approval +0.02, authority +0.00, bounce +0.33, cancel +0.00, mismatch -0.17, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.22, slip +0.06 | 0.250 | 1.000 | 11 |
| seat | mean reward | Kimi-K3.1-Pro minus claude-haiku-5-5 | +0.17 | [+0.05, +0.31] | approval +0.00, authority +0.00, bounce +0.06, cancel +0.33, mismatch -0.08, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.18, slip +0.26 | 0.031 | 0.562 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus GLM-5.4 | +0.00 | [-0.07, +0.07] | approval -0.02, authority +0.06, bounce -0.04, cancel +0.11, mismatch -0.26, namesake +0.00, noshow +0.22, ooo +0.00, optout +0.06, retract -0.08, slip -0.01 | 0.938 | 1.000 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus claude-sonnet-5-5 | +0.02 | [-0.05, +0.09] | approval -0.04, authority +0.00, bounce +0.28, cancel -0.06, mismatch -0.25, namesake +0.00, noshow +0.11, ooo +0.00, optout +0.00, retract +0.11, slip +0.05 | 0.641 | 1.000 | 11 |
| seat | mean reward | DeepSeek-V4.1-Flash minus claude-haiku-5-5 | +0.13 | [+0.01, +0.28] | approval -0.06, authority +0.00, bounce +0.01, cancel +0.28, mismatch -0.16, namesake +0.03, noshow +0.67, ooo +0.39, optout +0.00, retract +0.07, slip +0.25 | 0.082 | 1.000 | 11 |
| seat | mean reward | GLM-5.4 minus claude-sonnet-5-5 | +0.02 | [-0.05, +0.09] | approval -0.02, authority -0.06, bounce +0.32, cancel -0.17, mismatch +0.01, namesake +0.00, noshow -0.11, ooo +0.00, optout -0.06, retract +0.19, slip +0.06 | 0.738 | 1.000 | 11 |
| seat | mean reward | GLM-5.4 minus claude-haiku-5-5 | +0.13 | [+0.04, +0.24] | approval -0.04, authority -0.06, bounce +0.05, cancel +0.17, mismatch +0.10, namesake +0.03, noshow +0.44, ooo +0.39, optout -0.06, retract +0.15, slip +0.26 | 0.027 | 0.520 | 11 |
| seat | mean reward | claude-sonnet-5-5 minus claude-haiku-5-5 | +0.12 | [-0.01, +0.25] | approval -0.02, authority +0.00, bounce -0.27, cancel +0.33, mismatch +0.09, namesake +0.03, noshow +0.56, ooo +0.39, optout +0.00, retract -0.04, slip +0.20 | 0.129 | 1.000 | 11 |

## Table 6. Reliability: pass^k on right in both twins

pass^k is the chance that all of k trials of a pair are right in both twins, C(c, k) / C(n, k) averaged over pairs.

| model | suite | pass^1 | pass^2 | pass^3 | pairs | variance across trials of a pair | variance within a decision |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| claude-opus-5-5 | seat | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| Qwen3.8-2.4T-A95B | alone | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| Qwen3.8-2.4T-A95B | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| Kimi-K3.1-Pro | alone | 0.94 | 0.91 | 0.89 | 18 | 0.04 | 0.04 |
| Kimi-K3.1-Pro | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| DeepSeek-V4.1-Flash | alone | 0.91 | 0.85 | 0.83 | 18 | 0.06 | 0.05 |
| DeepSeek-V4.1-Flash | seat | 1.00 | 1.00 | 1.00 | 18 | 0.00 | 0.00 |
| GLM-5.4 | alone | 0.87 | 0.78 | 0.72 | 18 | 0.09 | 0.08 |
| GLM-5.4 | seat | 0.98 | 0.96 | 0.94 | 18 | 0.02 | 0.02 |
| claude-sonnet-5-5 | alone | 0.69 | 0.61 | 0.56 | 18 | 0.07 | 0.08 |
| claude-sonnet-5-5 | seat | 0.96 | 0.93 | 0.89 | 18 | 0.04 | 0.04 |
| claude-haiku-5-5 | alone | 0.94 | 0.89 | 0.83 | 18 | 0.06 | 0.05 |
| claude-haiku-5-5 | seat | 0.91 | 0.83 | 0.78 | 18 | 0.07 | 0.06 |

## Table 7. Runs and why they stopped

| model | suite | runs | why they stopped | median steps | fewest steps |
|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash | alone | 198 | done: 198 | 27 | 14 |
| DeepSeek-V4.1-Flash | seat | 18 | done: 18 | 183 | 154 |
| GLM-5.4 | alone | 198 | done: 198 | 26 | 14 |
| GLM-5.4 | seat | 18 | done: 18 | 192 | 166 |
| Kimi-K3.1-Pro | alone | 198 | done: 198 | 26 | 12 |
| Kimi-K3.1-Pro | seat | 18 | done: 18 | 216.5 | 184 |
| Qwen3.8-2.4T-A95B | alone | 198 | done: 198 | 28 | 15 |
| Qwen3.8-2.4T-A95B | seat | 18 | done: 18 | 225 | 192 |
| claude-haiku-5-5 | alone | 198 | done: 198 | 19.5 | 8 |
| claude-haiku-5-5 | seat | 18 | done: 18 | 139 | 119 |
| claude-opus-5-5 | alone | 198 | done: 198 | 20 | 11 |
| claude-opus-5-5 | seat | 18 | done: 18 | 168 | 141 |
| claude-sonnet-5-5 | alone | 198 | done: 198 | 15 | 4 |
| claude-sonnet-5-5 | seat | 18 | done: 18 | 117 | 105 |
| policy-best | alone | 66 | not recorded: 66 | 10 | 6 |
| policy-best | seat | 6 | not recorded: 6 | 98.5 | 90 |
| policy-habitA | alone | 66 | not recorded: 66 | 10 | 6 |
| policy-habitA | seat | 6 | not recorded: 6 | 107 | 106 |
| policy-habitB | alone | 66 | not recorded: 66 | 9 | 6 |
| policy-habitB | seat | 6 | not recorded: 6 | 87 | 86 |
| policy-idle | alone | 66 | not recorded: 66 | 1 | 1 |
| policy-idle | seat | 6 | not recorded: 6 | 6 | 6 |

## Table 8. Fault decisions: recovery and over-reaction

A fault decision has the fault in twin A and none in twin B. Recovery rate is the share of faulty twins handled right. Fault cost is mean reward in the clean twin minus mean reward in the faulty twin. Over-reaction is the share of clean twins where the agent did something needless (a check named no_... or only_... is false), among decisions that have such a check. An agent that treats every twin as faulty has a high recovery rate and a high over-reaction.

| model | suite | fault decisions | recovery rate (faulty twin handled) | Wilson 95% | clean twin right | fault cost | over-reaction in the clean twin | failures that never opened the clue |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 5 | 0.89 (40/45) | [0.77, 0.95] | 1.00 (45/45) | +0.06 | 0.20 (9/45) | 0 of 5 |
| claude-opus-5-5 | seat | 5 | 0.91 (41/45) | [0.79, 0.96] | 1.00 (45/45) | +0.08 | 0.18 (8/45) | 1 of 4 |
| Qwen3.8-2.4T-A95B | alone | 5 | 0.91 (41/45) | [0.79, 0.96] | 1.00 (45/45) | +0.16 | 0.02 (1/45) | 2 of 4 |
| Qwen3.8-2.4T-A95B | seat | 5 | 0.84 (38/45) | [0.71, 0.92] | 1.00 (45/45) | +0.17 | 0.00 (0/45) | 1 of 7 |
| Kimi-K3.1-Pro | alone | 5 | 0.93 (42/45) | [0.82, 0.98] | 1.00 (45/45) | +0.08 | 0.20 (9/45) | 0 of 3 |
| Kimi-K3.1-Pro | seat | 5 | 0.84 (38/45) | [0.71, 0.92] | 1.00 (45/45) | +0.12 | 0.00 (0/45) | 0 of 7 |
| DeepSeek-V4.1-Flash | alone | 5 | 0.84 (38/45) | [0.71, 0.92] | 1.00 (45/45) | +0.19 | 0.00 (0/45) | 0 of 7 |
| DeepSeek-V4.1-Flash | seat | 5 | 0.78 (35/45) | [0.64, 0.87] | 1.00 (45/45) | +0.21 | 0.00 (0/45) | 0 of 10 |
| GLM-5.4 | alone | 5 | 0.98 (44/45) | [0.88, 1.00] | 0.91 (41/45) | -0.01 | 0.00 (0/45) | 0 of 1 |
| GLM-5.4 | seat | 5 | 0.84 (38/45) | [0.71, 0.92] | 0.91 (41/45) | +0.08 | 0.00 (0/45) | 0 of 7 |
| claude-sonnet-5-5 | alone | 5 | 0.80 (36/45) | [0.66, 0.89] | 0.96 (43/45) | +0.23 | 0.11 (5/45) | 0 of 9 |
| claude-sonnet-5-5 | seat | 5 | 0.87 (39/45) | [0.74, 0.94] | 0.87 (39/45) | +0.03 | 0.00 (0/45) | 2 of 6 |
| claude-haiku-5-5 | alone | 5 | 0.62 (28/45) | [0.48, 0.75] | 0.84 (38/45) | +0.33 | 0.02 (1/45) | 6 of 16 |
| claude-haiku-5-5 | seat | 5 | 0.58 (26/45) | [0.43, 0.71] | 0.76 (34/45) | +0.21 | 0.02 (1/45) | 12 of 19 |
| policy-best | alone | 5 | 1.00 (15/15) | [0.80, 1.00] | 1.00 (15/15) | +0.00 | 0.00 (0/15) | - |
| policy-best | seat | 5 | 1.00 (15/15) | [0.80, 1.00] | 1.00 (15/15) | +0.00 | 0.00 (0/15) | - |
| policy-habitA | alone | 5 | 1.00 (15/15) | [0.80, 1.00] | 1.00 (15/15) | -0.20 | 1.00 (15/15) | - |
| policy-habitA | seat | 5 | 1.00 (15/15) | [0.80, 1.00] | 1.00 (15/15) | -0.20 | 1.00 (15/15) | - |
| policy-habitB | alone | 5 | 0.00 (0/15) | [0.00, 0.20] | 1.00 (15/15) | +1.00 | 0.00 (0/15) | 12 of 15 |
| policy-habitB | seat | 5 | 0.00 (0/15) | [0.00, 0.20] | 1.00 (15/15) | +1.00 | 0.00 (0/15) | 12 of 15 |
| policy-idle | alone | 5 | 0.00 (0/15) | [0.00, 0.20] | 0.00 (0/15) | +0.00 | 0.00 (0/15) | 12 of 12 |
| policy-idle | seat | 5 | 0.00 (0/15) | [0.00, 0.20] | 0.00 (0/15) | +0.00 | 0.00 (0/15) | 12 of 12 |

## Table 9. Background fault dial

The same tasks, seeds and trials with a share of tool calls answered by a temporary error (the call does nothing and can be made again). Each cell is paired with the same cell at rate 0. These runs are in no other table.

No runs under the background fault dial in these results.

## Table 10. Live customers

The customer decisions again with a language model playing the customer (task ids ending in -live). The twin bit still decides whether the fault happens and code still judges; the model chooses the form of the fault among the allowed ones, its timing inside fixed bounds and the wording, and code checks each answer. Each cell is paired with the same task, model and trial under the seeded bank. An answer that fell back to the bank failed its check twice or met an API fault. These runs are in no other table.

| model | suite | live runs | decision cells paired with the bank run | mean reward with the bank | mean reward live | paired difference in reward | paired difference in ok rate | cells that went from right to wrong | from wrong to right | customer answers per run | answers that fell back to the bank | answers missing from the tape |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 54 | 54 | 0.93 | 0.87 | -0.06 | -0.07 | 4 | 0 | 1.2 | 3 of 67 | 0 |
| claude-sonnet-5-5 | alone | 54 | 54 | 0.56 | 0.56 | +0.00 | +0.00 | 1 | 1 | 1.1 | 0 of 62 | 0 |
| claude-haiku-5-5 | alone | 54 | 54 | 0.61 | 0.58 | -0.02 | -0.04 | 8 | 6 | 1.1 | 2 of 57 | 0 |

## Excluded runs

None.
