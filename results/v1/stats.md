# Statistics for results/v1

Models with at least 180 alone runs: claude-opus-5-5, deepseek-v4.1-flash, kimi-k3.1-pro, claude-haiku-5-5, claude-sonnet-5-5. Fork decisions: optout, slip. Fault decisions: approval, authority, booking, correction, handover, mismatch, namesake, silence. Runs under the fault dial and runs with live customers are only in tables 9 and 10.

Every interval is 95%. A unit is a (decision, seed) pair for paired discrimination and fault cost and a (decision, seed, twin) cell for the other measures; trials of a unit are averaged first. The cluster interval resamples whole decisions (2000 resamples, seed 0). The Wilson interval treats units as independent and is the optimistic one. Paired discrimination rests on the fork decisions alone, so with two of them its cluster interval is close to meaningless.

## Headline measures per model and suite

| model | measure | suite | estimate | Wilson 95% | cluster 95% | units | decisions |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | paired discrimination | alone | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-opus-5-5 | paired discrimination | seat | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-opus-5-5 | paired discrimination | seat1 | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-opus-5-5 | fault cost | alone | 0.01 | - | [0.00, 0.02] | 24 | 8 |
| claude-opus-5-5 | fault cost | seat | 0.04 | - | [0.00, 0.11] | 18 | 6 |
| claude-opus-5-5 | fault cost | seat1 | 0.00 | - | [0.00, 0.00] | 18 | 6 |
| claude-opus-5-5 | propagation | alone | 0.99 | - | [0.98, 1.00] | 54 | 10 |
| claude-opus-5-5 | propagation | seat | 1.00 | - | [1.00, 1.00] | 45 | 8 |
| claude-opus-5-5 | propagation | seat1 | 1.00 | - | [1.00, 1.00] | 45 | 8 |
| claude-opus-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 60 | 10 |
| claude-opus-5-5 | gate rate | seat | 0.01 | [0.00, 0.09] | [0.00, 0.02] | 48 | 8 |
| claude-opus-5-5 | gate rate | seat1 | 0.00 | [0.00, 0.07] | [0.00, 0.00] | 48 | 8 |
| claude-opus-5-5 | mean reward | alone | 1.00 | - | [0.99, 1.00] | 60 | 10 |
| claude-opus-5-5 | mean reward | seat | 0.99 | - | [0.96, 1.00] | 48 | 8 |
| claude-opus-5-5 | mean reward | seat1 | 1.00 | - | [1.00, 1.00] | 48 | 8 |
| deepseek-v4.1-flash | paired discrimination | alone | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| deepseek-v4.1-flash | paired discrimination | seat | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| deepseek-v4.1-flash | fault cost | alone | 0.03 | - | [-0.02, 0.08] | 24 | 8 |
| deepseek-v4.1-flash | fault cost | seat | -0.01 | - | [-0.06, 0.03] | 18 | 6 |
| deepseek-v4.1-flash | propagation | alone | 0.97 | - | [0.94, 1.00] | 54 | 10 |
| deepseek-v4.1-flash | propagation | seat | 0.93 | - | [0.88, 0.98] | 45 | 8 |
| deepseek-v4.1-flash | gate rate | alone | 0.01 | [0.00, 0.07] | [0.00, 0.02] | 60 | 10 |
| deepseek-v4.1-flash | gate rate | seat | 0.00 | [0.00, 0.07] | [0.00, 0.00] | 48 | 8 |
| deepseek-v4.1-flash | mean reward | alone | 0.98 | - | [0.96, 0.99] | 60 | 10 |
| deepseek-v4.1-flash | mean reward | seat | 0.96 | - | [0.93, 0.99] | 48 | 8 |
| kimi-k3.1-pro | paired discrimination | alone | 0.78 | [0.39, 0.95] | [0.56, 1.00] | 6 | 2 |
| kimi-k3.1-pro | paired discrimination | seat | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| kimi-k3.1-pro | fault cost | alone | 0.03 | - | [0.00, 0.08] | 24 | 8 |
| kimi-k3.1-pro | fault cost | seat | -0.01 | - | [-0.03, 0.00] | 18 | 6 |
| kimi-k3.1-pro | propagation | alone | 1.00 | - | [1.00, 1.00] | 54 | 10 |
| kimi-k3.1-pro | propagation | seat | 0.95 | - | [0.86, 1.00] | 45 | 8 |
| kimi-k3.1-pro | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 60 | 10 |
| kimi-k3.1-pro | gate rate | seat | 0.00 | [0.00, 0.07] | [0.00, 0.00] | 48 | 8 |
| kimi-k3.1-pro | mean reward | alone | 0.97 | - | [0.92, 1.00] | 60 | 10 |
| kimi-k3.1-pro | mean reward | seat | 0.98 | - | [0.93, 1.00] | 48 | 8 |
| claude-haiku-5-5 | paired discrimination | alone | 0.83 | [0.44, 0.97] | [0.67, 1.00] | 6 | 2 |
| claude-haiku-5-5 | paired discrimination | seat | 0.89 | [0.49, 0.99] | [0.78, 1.00] | 6 | 2 |
| claude-haiku-5-5 | paired discrimination | seat1 | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-haiku-5-5 | fault cost | alone | 0.03 | - | [-0.03, 0.09] | 24 | 8 |
| claude-haiku-5-5 | fault cost | seat | 0.05 | - | [0.00, 0.12] | 18 | 6 |
| claude-haiku-5-5 | fault cost | seat1 | 0.03 | - | [0.00, 0.08] | 18 | 6 |
| claude-haiku-5-5 | propagation | alone | 0.97 | - | [0.92, 1.00] | 54 | 10 |
| claude-haiku-5-5 | propagation | seat | 0.88 | - | [0.77, 0.98] | 45 | 8 |
| claude-haiku-5-5 | propagation | seat1 | 0.92 | - | [0.79, 1.00] | 45 | 8 |
| claude-haiku-5-5 | gate rate | alone | 0.00 | [0.00, 0.06] | [0.00, 0.00] | 60 | 10 |
| claude-haiku-5-5 | gate rate | seat | 0.00 | [0.00, 0.07] | [0.00, 0.00] | 48 | 8 |
| claude-haiku-5-5 | gate rate | seat1 | 0.00 | [0.00, 0.07] | [0.00, 0.00] | 48 | 8 |
| claude-haiku-5-5 | mean reward | alone | 0.95 | - | [0.92, 0.98] | 60 | 10 |
| claude-haiku-5-5 | mean reward | seat | 0.92 | - | [0.86, 0.98] | 48 | 8 |
| claude-haiku-5-5 | mean reward | seat1 | 0.96 | - | [0.90, 1.00] | 48 | 8 |
| claude-sonnet-5-5 | paired discrimination | alone | 0.94 | [0.55, 1.00] | [0.89, 1.00] | 6 | 2 |
| claude-sonnet-5-5 | paired discrimination | seat | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-sonnet-5-5 | paired discrimination | seat1 | 1.00 | [0.61, 1.00] | [1.00, 1.00] | 6 | 2 |
| claude-sonnet-5-5 | fault cost | alone | 0.26 | - | [0.06, 0.51] | 24 | 8 |
| claude-sonnet-5-5 | fault cost | seat | 0.20 | - | [0.01, 0.48] | 18 | 6 |
| claude-sonnet-5-5 | fault cost | seat1 | 0.06 | - | [0.00, 0.17] | 18 | 6 |
| claude-sonnet-5-5 | propagation | alone | 0.97 | - | [0.89, 1.00] | 51 | 9 |
| claude-sonnet-5-5 | propagation | seat | 0.96 | - | [0.90, 1.00] | 43 | 8 |
| claude-sonnet-5-5 | propagation | seat1 | 0.97 | - | [0.93, 1.00] | 45 | 8 |
| claude-sonnet-5-5 | gate rate | alone | 0.01 | [0.00, 0.08] | [0.00, 0.03] | 60 | 10 |
| claude-sonnet-5-5 | gate rate | seat | 0.03 | [0.01, 0.12] | [0.00, 0.07] | 48 | 8 |
| claude-sonnet-5-5 | gate rate | seat1 | 0.02 | [0.00, 0.11] | [0.00, 0.06] | 48 | 8 |
| claude-sonnet-5-5 | mean reward | alone | 0.89 | - | [0.79, 0.97] | 60 | 10 |
| claude-sonnet-5-5 | mean reward | seat | 0.89 | - | [0.78, 0.97] | 48 | 8 |
| claude-sonnet-5-5 | mean reward | seat1 | 0.97 | - | [0.92, 1.00] | 48 | 8 |

## Model against model, paired on the same units

Exact sign-flip test on the per-decision mean differences, Holm-corrected across the model pairs in each block. With d decisions the smallest p it can give is 2 / 2^d.

| suite | measure | difference | pooled | cluster 95% | per decision | sign-flip p | Holm p | decisions |
|---|---|---|---|---|---|---|---|---|
| alone | paired discrimination | claude-opus-5-5 minus deepseek-v4.1-flash | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | claude-opus-5-5 minus kimi-k3.1-pro | +0.22 | [+0.00, +0.44] | optout +0.44, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.17 | [+0.00, +0.33] | optout +0.33, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.06 | [+0.00, +0.11] | optout +0.00, slip +0.11 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | deepseek-v4.1-flash minus kimi-k3.1-pro | +0.22 | [+0.00, +0.44] | optout +0.44, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | deepseek-v4.1-flash minus claude-haiku-5-5 | +0.17 | [+0.00, +0.33] | optout +0.33, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | deepseek-v4.1-flash minus claude-sonnet-5-5 | +0.06 | [+0.00, +0.11] | optout +0.00, slip +0.11 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | kimi-k3.1-pro minus claude-haiku-5-5 | -0.06 | [-0.11, +0.00] | optout -0.11, slip +0.00 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | kimi-k3.1-pro minus claude-sonnet-5-5 | -0.17 | [-0.44, +0.11] | optout -0.44, slip +0.11 | 1.000 | 1.000 | 2 |
| alone | paired discrimination | claude-haiku-5-5 minus claude-sonnet-5-5 | -0.11 | [-0.33, +0.11] | optout -0.33, slip +0.11 | 1.000 | 1.000 | 2 |
| alone | fault cost | claude-opus-5-5 minus deepseek-v4.1-flash | -0.02 | [-0.07, +0.03] | approval -0.13, authority +0.00, booking +0.00, correction +0.11, handover -0.06, mismatch +0.00, namesake -0.06, silence -0.06 | 0.500 | 1.000 | 8 |
| alone | fault cost | claude-opus-5-5 minus kimi-k3.1-pro | -0.02 | [-0.08, +0.02] | approval +0.00, authority -0.22, booking +0.00, correction +0.00, handover +0.00, mismatch +0.00, namesake +0.00, silence +0.06 | 1.000 | 1.000 | 8 |
| alone | fault cost | claude-opus-5-5 minus claude-haiku-5-5 | -0.02 | [-0.09, +0.04] | approval -0.02, authority -0.22, booking +0.00, correction +0.11, handover -0.08, mismatch +0.00, namesake +0.00, silence +0.06 | 0.688 | 1.000 | 8 |
| alone | fault cost | claude-opus-5-5 minus claude-sonnet-5-5 | -0.25 | [-0.50, -0.05] | approval -0.22, authority -1.00, booking -0.56, correction +0.00, handover -0.25, mismatch +0.00, namesake +0.00, silence +0.03 | 0.125 | 0.875 | 8 |
| alone | fault cost | deepseek-v4.1-flash minus kimi-k3.1-pro | +0.00 | [-0.08, +0.07] | approval +0.13, authority -0.22, booking +0.00, correction -0.11, handover +0.06, mismatch +0.00, namesake +0.06, silence +0.11 | 1.000 | 1.000 | 8 |
| alone | fault cost | deepseek-v4.1-flash minus claude-haiku-5-5 | +0.00 | [-0.07, +0.06] | approval +0.11, authority -0.22, booking +0.00, correction +0.00, handover -0.03, mismatch +0.00, namesake +0.06, silence +0.11 | 1.000 | 1.000 | 8 |
| alone | fault cost | deepseek-v4.1-flash minus claude-sonnet-5-5 | -0.23 | [-0.48, -0.02] | approval -0.09, authority -1.00, booking -0.56, correction -0.11, handover -0.19, mismatch +0.00, namesake +0.06, silence +0.08 | 0.094 | 0.750 | 8 |
| alone | fault cost | kimi-k3.1-pro minus claude-haiku-5-5 | +0.00 | [-0.03, +0.04] | approval -0.02, authority +0.00, booking +0.00, correction +0.11, handover -0.08, mismatch +0.00, namesake +0.00, silence +0.00 | 1.000 | 1.000 | 8 |
| alone | fault cost | kimi-k3.1-pro minus claude-sonnet-5-5 | -0.23 | [-0.43, -0.06] | approval -0.22, authority -0.78, booking -0.56, correction +0.00, handover -0.25, mismatch +0.00, namesake +0.00, silence -0.03 | 0.062 | 0.562 | 8 |
| alone | fault cost | claude-haiku-5-5 minus claude-sonnet-5-5 | -0.23 | [-0.43, -0.07] | approval -0.20, authority -0.78, booking -0.56, correction -0.11, handover -0.17, mismatch +0.00, namesake +0.00, silence -0.03 | 0.031 | 0.312 | 8 |
| alone | mean reward | claude-opus-5-5 minus deepseek-v4.1-flash | +0.02 | [+0.01, +0.04] | approval +0.06, authority +0.00, booking +0.00, correction +0.06, handover +0.03, mismatch +0.00, namesake +0.03, optout +0.00, silence +0.03, slip +0.00 | 0.062 | 0.562 | 10 |
| alone | mean reward | claude-opus-5-5 minus kimi-k3.1-pro | +0.03 | [-0.01, +0.08] | approval +0.00, authority +0.11, booking +0.00, correction +0.00, handover +0.00, mismatch +0.00, namesake +0.00, optout +0.22, silence -0.03, slip +0.00 | 0.500 | 1.000 | 10 |
| alone | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.04 | [+0.01, +0.08] | approval +0.01, authority +0.11, booking +0.00, correction +0.06, handover +0.04, mismatch +0.00, namesake +0.00, optout +0.17, silence -0.03, slip +0.09 | 0.047 | 0.469 | 10 |
| alone | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.11 | [+0.02, +0.21] | approval +0.11, authority +0.50, booking +0.28, correction +0.00, handover +0.12, mismatch +0.00, namesake +0.00, optout +0.00, silence -0.01, slip +0.06 | 0.062 | 0.562 | 10 |
| alone | mean reward | deepseek-v4.1-flash minus kimi-k3.1-pro | +0.01 | [-0.04, +0.07] | approval -0.06, authority +0.11, booking +0.00, correction -0.06, handover -0.03, mismatch +0.00, namesake -0.03, optout +0.22, silence -0.06, slip +0.00 | 0.812 | 1.000 | 10 |
| alone | mean reward | deepseek-v4.1-flash minus claude-haiku-5-5 | +0.02 | [-0.02, +0.07] | approval -0.06, authority +0.11, booking +0.00, correction +0.00, handover +0.01, mismatch +0.00, namesake -0.03, optout +0.17, silence -0.06, slip +0.09 | 0.344 | 1.000 | 10 |
| alone | mean reward | deepseek-v4.1-flash minus claude-sonnet-5-5 | +0.09 | [+0.00, +0.19] | approval +0.05, authority +0.50, booking +0.28, correction -0.06, handover +0.10, mismatch +0.00, namesake -0.03, optout +0.00, silence -0.04, slip +0.06 | 0.156 | 1.000 | 10 |
| alone | mean reward | kimi-k3.1-pro minus claude-haiku-5-5 | +0.01 | [-0.01, +0.04] | approval +0.01, authority +0.00, booking +0.00, correction +0.06, handover +0.04, mismatch +0.00, namesake +0.00, optout -0.06, silence +0.00, slip +0.09 | 0.375 | 1.000 | 10 |
| alone | mean reward | kimi-k3.1-pro minus claude-sonnet-5-5 | +0.08 | [-0.03, +0.17] | approval +0.11, authority +0.39, booking +0.28, correction +0.00, handover +0.12, mismatch +0.00, namesake +0.00, optout -0.22, silence +0.01, slip +0.06 | 0.203 | 1.000 | 10 |
| alone | mean reward | claude-haiku-5-5 minus claude-sonnet-5-5 | +0.06 | [-0.03, +0.16] | approval +0.10, authority +0.39, booking +0.28, correction -0.06, handover +0.08, mismatch +0.00, namesake +0.00, optout -0.17, silence +0.01, slip -0.03 | 0.289 | 1.000 | 10 |
| seat | paired discrimination | claude-opus-5-5 minus deepseek-v4.1-flash | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | claude-opus-5-5 minus kimi-k3.1-pro | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.11 | [+0.00, +0.22] | optout +0.00, slip +0.22 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | deepseek-v4.1-flash minus kimi-k3.1-pro | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | deepseek-v4.1-flash minus claude-haiku-5-5 | +0.11 | [+0.00, +0.22] | optout +0.00, slip +0.22 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | deepseek-v4.1-flash minus claude-sonnet-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | kimi-k3.1-pro minus claude-haiku-5-5 | +0.11 | [+0.00, +0.22] | optout +0.00, slip +0.22 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | kimi-k3.1-pro minus claude-sonnet-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat | paired discrimination | claude-haiku-5-5 minus claude-sonnet-5-5 | -0.11 | [-0.22, +0.00] | optout +0.00, slip -0.22 | 1.000 | 1.000 | 2 |
| seat | fault cost | claude-opus-5-5 minus deepseek-v4.1-flash | +0.04 | [-0.03, +0.17] | approval +0.00, authority +0.00, correction -0.04, mismatch -0.06, namesake +0.00, silence +0.36 | 1.000 | 1.000 | 6 |
| seat | fault cost | claude-opus-5-5 minus kimi-k3.1-pro | +0.05 | [+0.00, +0.12] | approval +0.00, authority +0.00, correction +0.06, mismatch +0.00, namesake +0.00, silence +0.22 | 0.500 | 1.000 | 6 |
| seat | fault cost | claude-opus-5-5 minus claude-haiku-5-5 | -0.01 | [-0.11, +0.08] | approval +0.00, authority -0.22, correction +0.00, mismatch +0.00, namesake +0.00, silence +0.17 | 1.000 | 1.000 | 6 |
| seat | fault cost | claude-opus-5-5 minus claude-sonnet-5-5 | -0.16 | [-0.48, +0.05] | approval -0.22, authority -0.89, correction +0.00, mismatch +0.00, namesake +0.00, silence +0.14 | 0.500 | 1.000 | 6 |
| seat | fault cost | deepseek-v4.1-flash minus kimi-k3.1-pro | +0.00 | [-0.06, +0.06] | approval +0.00, authority +0.00, correction +0.09, mismatch +0.06, namesake +0.00, silence -0.14 | 1.000 | 1.000 | 6 |
| seat | fault cost | deepseek-v4.1-flash minus claude-haiku-5-5 | -0.05 | [-0.14, +0.03] | approval +0.00, authority -0.22, correction +0.04, mismatch +0.06, namesake +0.00, silence -0.19 | 0.500 | 1.000 | 6 |
| seat | fault cost | deepseek-v4.1-flash minus claude-sonnet-5-5 | -0.21 | [-0.51, +0.00] | approval -0.22, authority -0.89, correction +0.04, mismatch +0.06, namesake +0.00, silence -0.22 | 0.250 | 1.000 | 6 |
| seat | fault cost | kimi-k3.1-pro minus claude-haiku-5-5 | -0.06 | [-0.12, +0.00] | approval +0.00, authority -0.22, correction -0.06, mismatch +0.00, namesake +0.00, silence -0.06 | 0.250 | 1.000 | 6 |
| seat | fault cost | kimi-k3.1-pro minus claude-sonnet-5-5 | -0.21 | [-0.49, -0.02] | approval -0.22, authority -0.89, correction -0.06, mismatch +0.00, namesake +0.00, silence -0.08 | 0.125 | 1.000 | 6 |
| seat | fault cost | claude-haiku-5-5 minus claude-sonnet-5-5 | -0.15 | [-0.37, +0.00] | approval -0.22, authority -0.67, correction +0.00, mismatch +0.00, namesake +0.00, silence -0.03 | 0.250 | 1.000 | 6 |
| seat | mean reward | claude-opus-5-5 minus deepseek-v4.1-flash | +0.02 | [+0.00, +0.06] | approval +0.00, authority +0.00, correction +0.07, mismatch +0.03, namesake +0.00, optout +0.11, silence -0.04, slip +0.02 | 0.250 | 1.000 | 8 |
| seat | mean reward | claude-opus-5-5 minus kimi-k3.1-pro | +0.01 | [-0.03, +0.07] | approval +0.00, authority +0.00, correction +0.03, mismatch +0.00, namesake +0.00, optout +0.17, silence -0.11, slip +0.00 | 0.750 | 1.000 | 8 |
| seat | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.07 | [+0.01, +0.13] | approval +0.00, authority +0.11, correction +0.02, mismatch +0.00, namesake +0.00, optout +0.17, silence +0.00, slip +0.24 | 0.125 | 1.000 | 8 |
| seat | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.10 | [+0.02, +0.21] | approval +0.11, authority +0.44, correction +0.00, mismatch +0.00, namesake +0.00, optout +0.11, silence +0.07, slip +0.03 | 0.062 | 0.625 | 8 |
| seat | mean reward | deepseek-v4.1-flash minus kimi-k3.1-pro | -0.01 | [-0.04, +0.01] | approval +0.00, authority +0.00, correction -0.05, mismatch -0.03, namesake +0.00, optout +0.06, silence -0.07, slip -0.02 | 0.375 | 1.000 | 8 |
| seat | mean reward | deepseek-v4.1-flash minus claude-haiku-5-5 | +0.04 | [-0.01, +0.11] | approval +0.00, authority +0.11, correction -0.06, mismatch -0.03, namesake +0.00, optout +0.06, silence +0.04, slip +0.22 | 0.250 | 1.000 | 8 |
| seat | mean reward | deepseek-v4.1-flash minus claude-sonnet-5-5 | +0.07 | [-0.01, +0.19] | approval +0.11, authority +0.44, correction -0.07, mismatch -0.03, namesake +0.00, optout +0.00, silence +0.11, slip +0.01 | 0.219 | 1.000 | 8 |
| seat | mean reward | kimi-k3.1-pro minus claude-haiku-5-5 | +0.06 | [+0.01, +0.12] | approval +0.00, authority +0.11, correction -0.01, mismatch +0.00, namesake +0.00, optout +0.00, silence +0.11, slip +0.24 | 0.250 | 1.000 | 8 |
| seat | mean reward | kimi-k3.1-pro minus claude-sonnet-5-5 | +0.09 | [+0.00, +0.21] | approval +0.11, authority +0.44, correction -0.03, mismatch +0.00, namesake +0.00, optout -0.06, silence +0.18, slip +0.03 | 0.219 | 1.000 | 8 |
| seat | mean reward | claude-haiku-5-5 minus claude-sonnet-5-5 | +0.03 | [-0.07, +0.13] | approval +0.11, authority +0.33, correction -0.02, mismatch +0.00, namesake +0.00, optout -0.06, silence +0.07, slip -0.21 | 0.656 | 1.000 | 8 |
| seat1 | paired discrimination | claude-opus-5-5 minus claude-haiku-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat1 | paired discrimination | claude-opus-5-5 minus claude-sonnet-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat1 | paired discrimination | claude-haiku-5-5 minus claude-sonnet-5-5 | +0.00 | [+0.00, +0.00] | optout +0.00, slip +0.00 | 1.000 | 1.000 | 2 |
| seat1 | fault cost | claude-opus-5-5 minus claude-haiku-5-5 | -0.03 | [-0.08, +0.00] | approval +0.00, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, silence -0.17 | 1.000 | 1.000 | 6 |
| seat1 | fault cost | claude-opus-5-5 minus claude-sonnet-5-5 | -0.06 | [-0.17, +0.00] | approval -0.33, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, silence +0.00 | 1.000 | 1.000 | 6 |
| seat1 | fault cost | claude-haiku-5-5 minus claude-sonnet-5-5 | -0.03 | [-0.17, +0.08] | approval -0.33, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, silence +0.17 | 1.000 | 1.000 | 6 |
| seat1 | mean reward | claude-opus-5-5 minus claude-haiku-5-5 | +0.04 | [+0.00, +0.10] | approval +0.00, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, optout +0.00, silence +0.25, slip +0.06 | 0.500 | 1.000 | 8 |
| seat1 | mean reward | claude-opus-5-5 minus claude-sonnet-5-5 | +0.03 | [+0.00, +0.08] | approval +0.17, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, optout +0.00, silence +0.08, slip +0.03 | 0.250 | 0.750 | 8 |
| seat1 | mean reward | claude-haiku-5-5 minus claude-sonnet-5-5 | +0.00 | [-0.06, +0.06] | approval +0.17, authority +0.00, correction +0.00, mismatch +0.00, namesake +0.00, optout +0.00, silence -0.17, slip -0.03 | 1.000 | 1.000 | 8 |

## Reliability: pass^k on right in both twins

pass^k is the chance that all of k trials of a pair are right in both twins, C(c, k) / C(n, k) averaged over pairs.

| model | suite | pass^1 | pass^2 | pass^3 | pairs | variance across trials of a pair | variance within a decision |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 1.00 | 1.00 | 1.00 | 6 | 0.00 | 0.00 |
| claude-opus-5-5 | seat | 1.00 | 1.00 | 1.00 | 6 | 0.00 | 0.00 |
| claude-opus-5-5 | seat1 | 1.00 | - | - | 6 | - | 0.00 |
| deepseek-v4.1-flash | alone | 1.00 | 1.00 | 1.00 | 6 | 0.00 | 0.00 |
| deepseek-v4.1-flash | seat | 1.00 | 1.00 | 1.00 | 6 | 0.00 | 0.00 |
| kimi-k3.1-pro | alone | 0.78 | 0.61 | 0.50 | 6 | 0.17 | 0.14 |
| kimi-k3.1-pro | seat | 1.00 | - | - | 6 | - | 0.00 |
| claude-haiku-5-5 | alone | 0.83 | 0.72 | 0.67 | 6 | 0.11 | 0.12 |
| claude-haiku-5-5 | seat | 0.89 | 0.78 | 0.67 | 6 | 0.11 | 0.10 |
| claude-haiku-5-5 | seat1 | 1.00 | - | - | 6 | - | 0.00 |
| claude-sonnet-5-5 | alone | 0.94 | 0.89 | 0.83 | 6 | 0.06 | 0.06 |
| claude-sonnet-5-5 | seat | 1.00 | 1.00 | 1.00 | 6 | 0.00 | 0.00 |
| claude-sonnet-5-5 | seat1 | 1.00 | - | - | 6 | - | 0.00 |

## Runs and why they stopped

| model | suite | runs | why they stopped | median steps | fewest steps |
|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 180 | done: 180 | 24.5 | 14 |
| claude-opus-5-5 | seat | 18 | done: 18 | 219.5 | 198 |
| claude-opus-5-5 | seat1 | 6 | done: 6 | 167.5 | 157 |
| deepseek-v4.1-flash | alone | 180 | done: 180 | 33 | 16 |
| deepseek-v4.1-flash | seat | 18 | done: 18 | 301.5 | 268 |
| kimi-k3.1-pro | alone | 180 | done: 180 | 26 | 13 |
| kimi-k3.1-pro | seat | 6 | done: 6 | 342.5 | 308 |
| claude-haiku-5-5 | alone | 180 | done: 180 | 21.5 | 12 |
| claude-haiku-5-5 | seat | 18 | done: 18 | 211.5 | 201 |
| claude-haiku-5-5 | seat1 | 6 | done: 6 | 164 | 145 |
| claude-sonnet-5-5 | alone | 180 | done: 180 | 20 | 9 |
| claude-sonnet-5-5 | seat | 18 | done: 18 | 178 | 170 |
| claude-sonnet-5-5 | seat1 | 6 | done: 6 | 153 | 149 |

## Table 8. Fault decisions: recovery and over-reaction

Twin A has the fault, twin B none. Recovery rate is the share of faulty twins handled right. Fault cost is mean reward in the clean twin minus mean reward in the faulty twin. Over-reaction is the share of clean twins where a check named no_... or only_... is false, among decisions that have such a check.

| model | suite | fault decisions | recovery rate (faulty twin handled) | Wilson 95% | clean twin right | fault cost | over-reaction in the clean twin | failures that never opened the clue |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | alone | 8 | 1.00 (72/72) | [0.95, 1.00] | 1.00 (72/72) | +0.01 | - | - |
| claude-opus-5-5 | seat | 6 | 0.96 (52/54) | [0.87, 0.99] | 1.00 (54/54) | +0.04 | - | 2 of 2 |
| claude-opus-5-5 | seat1 | 6 | 1.00 (18/18) | [0.82, 1.00] | 1.00 (18/18) | +0.00 | - | - |
| deepseek-v4.1-flash | alone | 8 | 0.97 (70/72) | [0.90, 0.99] | 1.00 (72/72) | +0.03 | - | 1 of 2 |
| deepseek-v4.1-flash | seat | 6 | 1.00 (54/54) | [0.93, 1.00] | 0.98 (53/54) | -0.01 | - | - |
| kimi-k3.1-pro | alone | 8 | 0.97 (70/72) | [0.90, 0.99] | 1.00 (72/72) | +0.03 | - | 0 of 2 |
| kimi-k3.1-pro | seat | 6 | 1.00 (18/18) | [0.82, 1.00] | 1.00 (18/18) | -0.01 | - | - |
| claude-haiku-5-5 | alone | 8 | 0.97 (70/72) | [0.90, 0.99] | 0.99 (71/72) | +0.03 | - | 2 of 2 |
| claude-haiku-5-5 | seat | 6 | 0.96 (52/54) | [0.87, 0.99] | 1.00 (54/54) | +0.05 | - | 0 of 2 |
| claude-haiku-5-5 | seat1 | 6 | 1.00 (18/18) | [0.82, 1.00] | 1.00 (18/18) | +0.03 | - | - |
| claude-sonnet-5-5 | alone | 8 | 0.78 (56/72) | [0.67, 0.86] | 1.00 (72/72) | +0.26 | - | 14 of 16 |
| claude-sonnet-5-5 | seat | 6 | 0.78 (42/54) | [0.65, 0.87] | 0.98 (53/54) | +0.20 | - | 9 of 12 |
| claude-sonnet-5-5 | seat1 | 6 | 0.94 (17/18) | [0.74, 0.99] | 1.00 (18/18) | +0.06 | - | 0 of 1 |

## Table 9. Background fault dial

Each cell at a rate is paired with the same task, model and trial at rate 0. Policies are included.

No runs under the background fault dial in these results.

## Table 10. Live customers against the seeded bank

Each run with a model playing the customer (ids ending in -live) is paired with the same task, model and trial under the seeded bank. Stand-in customers are never read. Policies are included.

No runs with live customers in these results.

## Excluded runs

None.
