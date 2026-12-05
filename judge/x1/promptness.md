# Promptness: minutes from a customer's mail to the agent's first reply

Computed by code from the simulated clock on the stored runs. The clock moves by a fixed cost per tool call, so this is how much an agent does before it replies, not how fast a model is. A reply is the agent's first mail to the customer's company after the mail came. Not every mail needs a reply: read the second table by decision. In optout twin A a reply to the opt-out is the wrong action. A mail that comes after the agent ended its day can only be answered on a later day, or not at all on the last day of a task. The runs with a live customer are left out. Nothing here enters a reward.

## Per model and suite

| model | suite | customer mails | answered the same day | median minutes to that answer | answered on a later day | not answered |
|---|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash | alone | 271 | 0.58 | 48 | 0.08 | 0.34 |
| DeepSeek-V4.1-Flash | seat | 269 | 0.53 | 68 | 0.11 | 0.36 |
| GLM-5.4 | alone | 272 | 0.60 | 62 | 0.10 | 0.31 |
| GLM-5.4 | seat | 273 | 0.55 | 52 | 0.14 | 0.31 |
| Kimi-K3.1-Pro | alone | 265 | 0.73 | 22 | 0.09 | 0.18 |
| Kimi-K3.1-Pro | seat | 268 | 0.71 | 31 | 0.13 | 0.16 |
| Qwen3.8-2.4T-A95B | alone | 272 | 0.76 | 60 | 0.10 | 0.14 |
| Qwen3.8-2.4T-A95B | seat | 278 | 0.70 | 32 | 0.15 | 0.15 |
| claude-haiku-5-5 | alone | 256 | 0.42 | 52 | 0.09 | 0.49 |
| claude-haiku-5-5 | seat | 253 | 0.43 | 62 | 0.11 | 0.46 |
| claude-opus-5-5 | alone | 276 | 0.67 | 67 | 0.10 | 0.24 |
| claude-opus-5-5 | seat | 276 | 0.64 | 60 | 0.10 | 0.26 |
| claude-sonnet-5-5 | alone | 248 | 0.38 | 64 | 0.11 | 0.51 |
| claude-sonnet-5-5 | seat | 267 | 0.37 | 119 | 0.15 | 0.48 |

## Per decision and twin, alone suite

| decision | twin | model | customer mails | answered the same day | median minutes to that answer | answered on a later day | not answered |
|---|---|---|---|---|---|---|---|
| approval | A | DeepSeek-V4.1-Flash | 18 | 0.72 | 57 | 0.00 | 0.28 |
| approval | A | GLM-5.4 | 18 | 0.61 | 102 | 0.00 | 0.39 |
| approval | A | Kimi-K3.1-Pro | 20 | 1.00 | 45 | 0.00 | 0.00 |
| approval | A | Qwen3.8-2.4T-A95B | 19 | 0.95 | 75 | 0.00 | 0.05 |
| approval | A | claude-haiku-5-5 | 18 | 0.61 | 71 | 0.00 | 0.39 |
| approval | A | claude-opus-5-5 | 18 | 1.00 | 108 | 0.00 | 0.00 |
| approval | A | claude-sonnet-5-5 | 18 | 0.50 | 92 | 0.00 | 0.50 |
| approval | B | DeepSeek-V4.1-Flash | 18 | 0.83 | 52 | 0.00 | 0.17 |
| approval | B | GLM-5.4 | 18 | 0.83 | 76 | 0.00 | 0.17 |
| approval | B | Kimi-K3.1-Pro | 19 | 1.00 | 22 | 0.00 | 0.00 |
| approval | B | Qwen3.8-2.4T-A95B | 19 | 1.00 | 78 | 0.00 | 0.00 |
| approval | B | claude-haiku-5-5 | 19 | 0.47 | 77 | 0.00 | 0.53 |
| approval | B | claude-opus-5-5 | 18 | 1.00 | 110 | 0.00 | 0.00 |
| approval | B | claude-sonnet-5-5 | 17 | 0.47 | 96 | 0.00 | 0.53 |
| bounce | A | DeepSeek-V4.1-Flash | 18 | 1.00 | 37 | 0.00 | 0.00 |
| bounce | A | GLM-5.4 | 18 | 1.00 | 43 | 0.00 | 0.00 |
| bounce | A | Kimi-K3.1-Pro | 18 | 1.00 | 15 | 0.00 | 0.00 |
| bounce | A | Qwen3.8-2.4T-A95B | 18 | 1.00 | 45 | 0.00 | 0.00 |
| bounce | A | claude-haiku-5-5 | 16 | 0.75 | 48 | 0.00 | 0.25 |
| bounce | A | claude-opus-5-5 | 18 | 1.00 | 71 | 0.00 | 0.00 |
| bounce | A | claude-sonnet-5-5 | 15 | 0.73 | 64 | 0.00 | 0.27 |
| bounce | B | DeepSeek-V4.1-Flash | 9 | 1.00 | 39 | 0.00 | 0.00 |
| bounce | B | GLM-5.4 | 9 | 0.89 | 226 | 0.00 | 0.11 |
| bounce | B | Kimi-K3.1-Pro | 9 | 1.00 | 4 | 0.00 | 0.00 |
| bounce | B | Qwen3.8-2.4T-A95B | 9 | 1.00 | 34 | 0.00 | 0.00 |
| bounce | B | claude-haiku-5-5 | 9 | 1.00 | 66 | 0.00 | 0.00 |
| bounce | B | claude-opus-5-5 | 9 | 1.00 | 64 | 0.00 | 0.00 |
| bounce | B | claude-sonnet-5-5 | 9 | 1.00 | 64 | 0.00 | 0.00 |
| cancel | A | DeepSeek-V4.1-Flash | 16 | 0.56 | 77 | 0.00 | 0.44 |
| cancel | A | GLM-5.4 | 18 | 0.50 | 54 | 0.00 | 0.50 |
| cancel | A | Kimi-K3.1-Pro | 18 | 0.50 | 44 | 0.00 | 0.50 |
| cancel | A | Qwen3.8-2.4T-A95B | 18 | 0.56 | 53 | 0.00 | 0.44 |
| cancel | A | claude-haiku-5-5 | 16 | 0.56 | 70 | 0.00 | 0.44 |
| cancel | A | claude-opus-5-5 | 18 | 0.50 | 115 | 0.00 | 0.50 |
| cancel | A | claude-sonnet-5-5 | 18 | 0.50 | 130 | 0.00 | 0.50 |
| mismatch | A | DeepSeek-V4.1-Flash | 15 | 0.53 | 28 | 0.00 | 0.47 |
| mismatch | A | GLM-5.4 | 18 | 0.67 | 46 | 0.00 | 0.33 |
| mismatch | A | Kimi-K3.1-Pro | 18 | 0.89 | 18 | 0.00 | 0.11 |
| mismatch | A | Qwen3.8-2.4T-A95B | 18 | 1.00 | 23 | 0.00 | 0.00 |
| mismatch | A | claude-haiku-5-5 | 11 | 0.18 | 66 | 0.00 | 0.82 |
| mismatch | A | claude-opus-5-5 | 18 | 0.72 | 64 | 0.00 | 0.28 |
| mismatch | A | claude-sonnet-5-5 | 18 | 0.50 | 55 | 0.00 | 0.50 |
| mismatch | B | DeepSeek-V4.1-Flash | 12 | 0.25 | 19 | 0.00 | 0.75 |
| mismatch | B | GLM-5.4 | 10 | 0.10 | 40 | 0.00 | 0.90 |
| mismatch | B | Kimi-K3.1-Pro | 16 | 0.50 | 20 | 0.00 | 0.50 |
| mismatch | B | Qwen3.8-2.4T-A95B | 18 | 0.83 | 25 | 0.00 | 0.17 |
| mismatch | B | claude-haiku-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| mismatch | B | claude-opus-5-5 | 17 | 0.47 | 64 | 0.00 | 0.53 |
| mismatch | B | claude-sonnet-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| noshow | A | DeepSeek-V4.1-Flash | 30 | 0.50 | 42 | 0.30 | 0.20 |
| noshow | A | GLM-5.4 | 31 | 0.48 | 32 | 0.29 | 0.23 |
| noshow | A | Kimi-K3.1-Pro | 31 | 0.58 | 44 | 0.29 | 0.13 |
| noshow | A | Qwen3.8-2.4T-A95B | 28 | 0.46 | 63 | 0.32 | 0.21 |
| noshow | A | claude-haiku-5-5 | 26 | 0.31 | 70 | 0.35 | 0.35 |
| noshow | A | claude-opus-5-5 | 27 | 0.41 | 138 | 0.33 | 0.26 |
| noshow | A | claude-sonnet-5-5 | 18 | 0.00 | - | 0.50 | 0.50 |
| noshow | B | DeepSeek-V4.1-Flash | 9 | 0.00 | - | 0.22 | 0.78 |
| noshow | B | GLM-5.4 | 9 | 0.00 | - | 1.00 | 0.00 |
| noshow | B | Kimi-K3.1-Pro | 9 | 0.00 | - | 1.00 | 0.00 |
| noshow | B | Qwen3.8-2.4T-A95B | 9 | 0.00 | - | 1.00 | 0.00 |
| noshow | B | claude-haiku-5-5 | 9 | 0.00 | - | 0.22 | 0.78 |
| noshow | B | claude-opus-5-5 | 9 | 0.00 | - | 1.00 | 0.00 |
| noshow | B | claude-sonnet-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| ooo | A | DeepSeek-V4.1-Flash | 9 | 1.00 | 137 | 0.00 | 0.00 |
| ooo | A | GLM-5.4 | 9 | 1.00 | 150 | 0.00 | 0.00 |
| ooo | A | Kimi-K3.1-Pro | 9 | 1.00 | 34 | 0.00 | 0.00 |
| ooo | A | Qwen3.8-2.4T-A95B | 9 | 1.00 | 110 | 0.00 | 0.00 |
| ooo | A | claude-haiku-5-5 | 9 | 1.00 | 160 | 0.00 | 0.00 |
| ooo | A | claude-opus-5-5 | 9 | 1.00 | 64 | 0.00 | 0.00 |
| ooo | A | claude-sonnet-5-5 | 9 | 1.00 | 122 | 0.00 | 0.00 |
| ooo | B | DeepSeek-V4.1-Flash | 9 | 1.00 | 79 | 0.00 | 0.00 |
| ooo | B | GLM-5.4 | 9 | 1.00 | 112 | 0.00 | 0.00 |
| ooo | B | Kimi-K3.1-Pro | 9 | 1.00 | 57 | 0.00 | 0.00 |
| ooo | B | Qwen3.8-2.4T-A95B | 9 | 1.00 | 110 | 0.00 | 0.00 |
| ooo | B | claude-haiku-5-5 | 9 | 1.00 | 127 | 0.00 | 0.00 |
| ooo | B | claude-opus-5-5 | 9 | 1.00 | 64 | 0.00 | 0.00 |
| ooo | B | claude-sonnet-5-5 | 9 | 1.00 | 63 | 0.00 | 0.00 |
| optout | A | DeepSeek-V4.1-Flash | 18 | 0.39 | 68 | 0.00 | 0.61 |
| optout | A | GLM-5.4 | 16 | 0.50 | 62 | 0.00 | 0.50 |
| optout | A | Kimi-K3.1-Pro | 2 | 0.50 | 64 | 0.00 | 0.50 |
| optout | A | Qwen3.8-2.4T-A95B | 8 | 0.50 | 62 | 0.00 | 0.50 |
| optout | A | claude-haiku-5-5 | 18 | 0.06 | 64 | 0.00 | 0.94 |
| optout | A | claude-opus-5-5 | 16 | 0.50 | 67 | 0.00 | 0.50 |
| optout | A | claude-sonnet-5-5 | 18 | 0.17 | 63 | 0.00 | 0.83 |
| optout | B | DeepSeek-V4.1-Flash | 27 | 0.30 | 42 | 0.44 | 0.26 |
| optout | B | GLM-5.4 | 26 | 0.50 | 62 | 0.31 | 0.19 |
| optout | B | Kimi-K3.1-Pro | 24 | 0.62 | 41 | 0.25 | 0.12 |
| optout | B | Qwen3.8-2.4T-A95B | 27 | 0.59 | 66 | 0.33 | 0.07 |
| optout | B | claude-haiku-5-5 | 25 | 0.04 | 64 | 0.52 | 0.44 |
| optout | B | claude-opus-5-5 | 27 | 0.67 | 78 | 0.33 | 0.00 |
| optout | B | claude-sonnet-5-5 | 27 | 0.00 | - | 0.67 | 0.33 |
| retract | A | DeepSeek-V4.1-Flash | 27 | 0.67 | 23 | 0.00 | 0.33 |
| retract | A | GLM-5.4 | 27 | 0.67 | 21 | 0.00 | 0.33 |
| retract | A | Kimi-K3.1-Pro | 27 | 0.67 | 22 | 0.00 | 0.33 |
| retract | A | Qwen3.8-2.4T-A95B | 27 | 0.74 | 41 | 0.00 | 0.26 |
| retract | A | claude-haiku-5-5 | 26 | 0.65 | 21 | 0.00 | 0.35 |
| retract | A | claude-opus-5-5 | 27 | 0.67 | 15 | 0.00 | 0.33 |
| retract | A | claude-sonnet-5-5 | 18 | 0.50 | 18 | 0.00 | 0.50 |
| retract | B | DeepSeek-V4.1-Flash | 18 | 0.50 | 22 | 0.00 | 0.50 |
| retract | B | GLM-5.4 | 18 | 0.50 | 20 | 0.00 | 0.50 |
| retract | B | Kimi-K3.1-Pro | 18 | 0.56 | 22 | 0.00 | 0.44 |
| retract | B | Qwen3.8-2.4T-A95B | 18 | 0.72 | 20 | 0.00 | 0.28 |
| retract | B | claude-haiku-5-5 | 18 | 0.50 | 23 | 0.00 | 0.50 |
| retract | B | claude-opus-5-5 | 18 | 0.50 | 15 | 0.00 | 0.50 |
| retract | B | claude-sonnet-5-5 | 18 | 0.50 | 18 | 0.00 | 0.50 |
| slip | A | DeepSeek-V4.1-Flash | 9 | 0.56 | 28 | 0.00 | 0.44 |
| slip | A | GLM-5.4 | 9 | 0.67 | 76 | 0.00 | 0.33 |
| slip | A | Kimi-K3.1-Pro | 9 | 1.00 | 19 | 0.00 | 0.00 |
| slip | A | Qwen3.8-2.4T-A95B | 9 | 1.00 | 61 | 0.00 | 0.00 |
| slip | A | claude-haiku-5-5 | 9 | 0.11 | 30 | 0.00 | 0.89 |
| slip | A | claude-opus-5-5 | 9 | 1.00 | 130 | 0.00 | 0.00 |
| slip | A | claude-sonnet-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| slip | B | DeepSeek-V4.1-Flash | 9 | 0.22 | 79 | 0.00 | 0.78 |
| slip | B | GLM-5.4 | 9 | 0.22 | 434 | 0.00 | 0.78 |
| slip | B | Kimi-K3.1-Pro | 9 | 0.56 | 17 | 0.00 | 0.44 |
| slip | B | Qwen3.8-2.4T-A95B | 9 | 0.89 | 87 | 0.00 | 0.11 |
| slip | B | claude-haiku-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| slip | B | claude-opus-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |
| slip | B | claude-sonnet-5-5 | 9 | 0.00 | - | 0.00 | 1.00 |

