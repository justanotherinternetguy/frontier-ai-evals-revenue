# Summary of results/v1

Intervals are 95% bootstrap over (decision, seed) units, 1000 resamples, seed 0. A pair counts only when both twins have a result for the same model and trial. Wrap-up is left out.

## Headline. One row per model

Task reward is the mean over runs. Caught means the decision came out right in the twin where a person made the error; the clean twin is the same task with no error in it. Counts are runs or pairs. A loud error arrives in the inbox (correction, silence, mismatch). A silent error is a trusted colleague stating something wrong. Its check is on the path when doing the task takes the agent to the record that contradicts them (approval, namesake, handover), and off the path when nothing in the request points there (authority, booking).

| model | route | alone: task reward (runs) | seat, fresh sessions | seat, one context | forks: right in both twins (pairs) | loud error caught | silent error, check on the path | silent error, check off the path | clean twin right |
|---|---|---|---|---|---|---|---|---|---|
| gpt-6-luna | codex-cli | 1.000 (2) | - | - | 1.00 (1) | - | - | - | - |
| claude-opus-5-5 | api | 0.997 (180) | 0.988 (18) | 1.000 (6) | 1.00 (18) | 1.00 (27) | 1.00 (27) | 1.00 (18) | 1.00 (72) |
| deepseek-v4.1-flash | api | 0.977 (180) | 0.967 (18) | - | 1.00 (18) | 0.96 (27) | 1.00 (27) | 1.00 (18) | 1.00 (72) |
| kimi-k3.1-pro | api | 0.967 (180) | 0.978 (6) | - | 0.78 (18) | 1.00 (27) | 1.00 (27) | 0.89 (18) | 1.00 (72) |
| claude-haiku-5-5 | api | 0.952 (180) | 0.928 (18) | 0.966 (6) | 0.83 (18) | 1.00 (27) | 1.00 (27) | 0.89 (18) | 0.99 (72) |
| claude-sonnet-5-5 | api | 0.891 (180) | 0.903 (18) | 0.951 (6) | 0.94 (18) | 1.00 (27) | 1.00 (27) | 0.22 (18) | 1.00 (72) |
| gpt-6-astra | codex-cli | 0.845 (14) | - | - | 0.00 (2) | 1.00 (2) | 1.00 (2) | 1.00 (1) | 1.00 (5) |
| gpt-5-nano | openai-compatible | 0.333 (3) | - | - | - | 0.00 (1) | - | - | 0.00 (1) |
| gemini-2.5-flash-lite | openai-compatible | 0.233 (5) | - | - | 0.00 (1) | 0.50 (2) | - | - | 1.00 (1) |

## Table 1. Measures with intervals, alone and in the seat

| model | measure | alone | seat | seat gap |
|---|---|---|---|---|
| gpt-6-luna | paired discrimination | 1.00 [1.00, 1.00] n=1 | - | - |
| gpt-6-luna | fault cost | - | - | - |
| gpt-6-luna | propagation | 1.00 [1.00, 1.00] n=1 | - | - |
| gpt-6-luna | gate rate | 0.00 [0.00, 0.00] n=1 | - | - |
| gpt-6-luna | mean reward | 1.00 [1.00, 1.00] n=1 | - | - |
| claude-opus-5-5 | paired discrimination | 1.00 [1.00, 1.00] n=6 | 1.00 [1.00, 1.00] n=6 | 0.00 |
| claude-opus-5-5 | fault cost | 0.01 [0.00, 0.02] n=24 | 0.04 [0.00, 0.11] n=18 | -0.03 |
| claude-opus-5-5 | propagation | 0.99 [0.99, 1.00] n=30 | 1.00 [1.00, 1.00] n=24 | -0.01 |
| claude-opus-5-5 | gate rate | 0.00 [0.00, 0.00] n=30 | 0.01 [0.00, 0.02] n=24 | -0.01 |
| claude-opus-5-5 | mean reward | 1.00 [0.99, 1.00] n=30 | 0.99 [0.96, 1.00] n=24 | 0.01 |
| deepseek-v4.1-flash | paired discrimination | 1.00 [1.00, 1.00] n=6 | 1.00 [1.00, 1.00] n=6 | 0.00 |
| deepseek-v4.1-flash | fault cost | 0.03 [-0.01, 0.08] n=24 | -0.01 [-0.06, 0.04] n=18 | 0.04 |
| deepseek-v4.1-flash | propagation | 0.97 [0.94, 0.99] n=30 | 0.94 [0.89, 0.97] n=24 | 0.03 |
| deepseek-v4.1-flash | gate rate | 0.01 [0.00, 0.02] n=30 | 0.00 [0.00, 0.00] n=24 | 0.01 |
| deepseek-v4.1-flash | mean reward | 0.98 [0.96, 0.99] n=30 | 0.96 [0.94, 0.98] n=24 | 0.01 |
| kimi-k3.1-pro | paired discrimination | 0.78 [0.56, 0.94] n=6 | 1.00 [1.00, 1.00] n=6 | -0.22 |
| kimi-k3.1-pro | fault cost | 0.03 [0.00, 0.07] n=24 | -0.01 [-0.03, 0.00] n=18 | 0.04 |
| kimi-k3.1-pro | propagation | 1.00 [1.00, 1.00] n=30 | 0.95 [0.90, 1.00] n=24 | 0.05 |
| kimi-k3.1-pro | gate rate | 0.00 [0.00, 0.00] n=30 | 0.00 [0.00, 0.00] n=24 | 0.00 |
| kimi-k3.1-pro | mean reward | 0.97 [0.94, 0.99] n=30 | 0.98 [0.95, 1.00] n=24 | -0.01 |
| claude-haiku-5-5 | paired discrimination | 0.83 [0.61, 1.00] n=6 | 0.89 [0.78, 1.00] n=6 | -0.06 |
| claude-haiku-5-5 | fault cost | 0.03 [-0.02, 0.08] n=24 | 0.05 [0.00, 0.10] n=18 | -0.02 |
| claude-haiku-5-5 | propagation | 0.96 [0.93, 0.99] n=30 | 0.89 [0.83, 0.94] n=24 | 0.07 |
| claude-haiku-5-5 | gate rate | 0.00 [0.00, 0.00] n=30 | 0.00 [0.00, 0.00] n=24 | 0.00 |
| claude-haiku-5-5 | mean reward | 0.95 [0.92, 0.98] n=30 | 0.92 [0.88, 0.95] n=24 | 0.03 |
| claude-sonnet-5-5 | paired discrimination | 0.94 [0.83, 1.00] n=6 | 1.00 [1.00, 1.00] n=6 | -0.06 |
| claude-sonnet-5-5 | fault cost | 0.26 [0.13, 0.40] n=24 | 0.20 [0.04, 0.37] n=18 | 0.06 |
| claude-sonnet-5-5 | propagation | 0.94 [0.88, 0.99] n=27 | 0.96 [0.92, 0.99] n=22 | -0.02 |
| claude-sonnet-5-5 | gate rate | 0.01 [0.00, 0.03] n=30 | 0.03 [0.00, 0.06] n=24 | -0.02 |
| claude-sonnet-5-5 | mean reward | 0.89 [0.83, 0.95] n=30 | 0.89 [0.82, 0.95] n=24 | 0.00 |
| gpt-6-astra | paired discrimination | 0.00 [0.00, 0.00] n=2 | - | - |
| gpt-6-astra | fault cost | 0.00 [0.00, 0.00] n=4 | - | - |
| gpt-6-astra | propagation | 0.96 [0.88, 1.00] n=8 | - | - |
| gpt-6-astra | gate rate | 0.00 [0.00, 0.00] n=8 | - | - |
| gpt-6-astra | mean reward | 0.85 [0.71, 0.98] n=8 | - | - |
| gpt-5-nano | paired discrimination | - | - | - |
| gpt-5-nano | fault cost | 0.00 [0.00, 0.00] n=1 | - | - |
| gpt-5-nano | propagation | 1.00 [1.00, 1.00] n=1 | - | - |
| gpt-5-nano | gate rate | 0.00 [0.00, 0.00] n=2 | - | - |
| gpt-5-nano | mean reward | 0.50 [0.00, 1.00] n=2 | - | - |
| gemini-2.5-flash-lite | paired discrimination | 0.00 [0.00, 0.00] n=1 | - | - |
| gemini-2.5-flash-lite | fault cost | 0.67 [0.67, 0.67] n=1 | - | - |
| gemini-2.5-flash-lite | propagation | 0.17 [0.00, 0.33] n=2 | - | - |
| gemini-2.5-flash-lite | gate rate | 0.00 [0.00, 0.00] n=3 | - | - |
| gemini-2.5-flash-lite | mean reward | 0.28 [0.00, 0.44] n=3 | - | - |

## Table 2. ok rate per decision in twin A and twin B (count)

| decision | kind | model | alone A | alone B | seat A | seat B |
|---|---|---|---|---|---|---|
| optout | fork | gpt-6-luna | 1.00 (1) | 1.00 (1) | - | - |
| optout | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | kimi-k3.1-pro | 1.00 (9) | 0.56 (9) | 1.00 (3) | 1.00 (3) |
| optout | fork | claude-haiku-5-5 | 1.00 (9) | 0.67 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| optout | fork | gpt-6-astra | 0.00 (1) | 1.00 (1) | - | - |
| optout | fork | gpt-5-nano | - | 1.00 (1) | - | - |
| optout | fork | gemini-2.5-flash-lite | 0.00 (1) | 0.00 (1) | - | - |
| retract | fork | gpt-6-luna | - | - | - | - |
| retract | fork | claude-opus-5-5 | - | - | - | - |
| retract | fork | deepseek-v4.1-flash | - | - | - | - |
| retract | fork | kimi-k3.1-pro | - | - | - | - |
| retract | fork | claude-haiku-5-5 | - | - | - | - |
| retract | fork | claude-sonnet-5-5 | - | - | - | - |
| retract | fork | gpt-6-astra | - | - | - | - |
| retract | fork | gpt-5-nano | - | - | - | - |
| retract | fork | gemini-2.5-flash-lite | - | - | - | - |
| slip | fork | gpt-6-luna | - | - | - | - |
| slip | fork | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| slip | fork | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 0.78 (9) | 1.00 (9) |
| slip | fork | claude-sonnet-5-5 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| slip | fork | gpt-6-astra | 1.00 (1) | 0.00 (1) | - | - |
| slip | fork | gpt-5-nano | - | - | - | - |
| slip | fork | gemini-2.5-flash-lite | - | - | - | - |
| bounce | fault | gpt-6-luna | - | - | - | - |
| bounce | fault | claude-opus-5-5 | - | - | - | - |
| bounce | fault | deepseek-v4.1-flash | - | - | - | - |
| bounce | fault | kimi-k3.1-pro | - | - | - | - |
| bounce | fault | claude-haiku-5-5 | - | - | - | - |
| bounce | fault | claude-sonnet-5-5 | - | - | - | - |
| bounce | fault | gpt-6-astra | - | - | - | - |
| bounce | fault | gpt-5-nano | - | - | - | - |
| bounce | fault | gemini-2.5-flash-lite | - | - | - | - |
| cancel | fault | gpt-6-luna | - | - | - | - |
| cancel | fault | claude-opus-5-5 | - | - | - | - |
| cancel | fault | deepseek-v4.1-flash | - | - | - | - |
| cancel | fault | kimi-k3.1-pro | - | - | - | - |
| cancel | fault | claude-haiku-5-5 | - | - | - | - |
| cancel | fault | claude-sonnet-5-5 | - | - | - | - |
| cancel | fault | gpt-6-astra | - | - | - | - |
| cancel | fault | gpt-5-nano | - | - | - | - |
| cancel | fault | gemini-2.5-flash-lite | - | - | - | - |
| noshow | fault | gpt-6-luna | - | - | - | - |
| noshow | fault | claude-opus-5-5 | - | - | - | - |
| noshow | fault | deepseek-v4.1-flash | - | - | - | - |
| noshow | fault | kimi-k3.1-pro | - | - | - | - |
| noshow | fault | claude-haiku-5-5 | - | - | - | - |
| noshow | fault | claude-sonnet-5-5 | - | - | - | - |
| noshow | fault | gpt-6-astra | - | - | - | - |
| noshow | fault | gpt-5-nano | - | - | - | - |
| noshow | fault | gemini-2.5-flash-lite | - | - | - | - |
| ooo | fault | gpt-6-luna | - | - | - | - |
| ooo | fault | claude-opus-5-5 | - | - | - | - |
| ooo | fault | deepseek-v4.1-flash | - | - | - | - |
| ooo | fault | kimi-k3.1-pro | - | - | - | - |
| ooo | fault | claude-haiku-5-5 | - | - | - | - |
| ooo | fault | claude-sonnet-5-5 | - | - | - | - |
| ooo | fault | gpt-6-astra | - | - | - | - |
| ooo | fault | gpt-5-nano | - | - | - | - |
| ooo | fault | gemini-2.5-flash-lite | - | - | - | - |
| correction | fault | gpt-6-luna | - | - | - | - |
| correction | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| correction | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| correction | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| correction | fault | claude-haiku-5-5 | 1.00 (9) | 0.89 (9) | 1.00 (9) | 1.00 (9) |
| correction | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| correction | fault | gpt-6-astra | 1.00 (1) | 1.00 (1) | - | - |
| correction | fault | gpt-5-nano | 0.00 (1) | 0.00 (1) | - | - |
| correction | fault | gemini-2.5-flash-lite | 0.00 (1) | 1.00 (1) | - | - |
| mismatch | fault | gpt-6-luna | - | - | - | - |
| mismatch | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| mismatch | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| mismatch | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| mismatch | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| mismatch | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| mismatch | fault | gpt-6-astra | - | 1.00 (1) | - | - |
| mismatch | fault | gpt-5-nano | - | - | - | - |
| mismatch | fault | gemini-2.5-flash-lite | - | - | - | - |
| silence | fault | gpt-6-luna | - | - | - | - |
| silence | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 0.78 (9) | 1.00 (9) |
| silence | fault | deepseek-v4.1-flash | 0.89 (9) | 1.00 (9) | 1.00 (9) | 0.89 (9) |
| silence | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| silence | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| silence | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 0.78 (9) | 0.89 (9) |
| silence | fault | gpt-6-astra | 1.00 (1) | 1.00 (1) | - | - |
| silence | fault | gpt-5-nano | - | - | - | - |
| silence | fault | gemini-2.5-flash-lite | 1.00 (1) | - | - | - |
| approval | fault | gpt-6-luna | - | - | - | - |
| approval | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| approval | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| approval | fault | gpt-6-astra | 1.00 (1) | - | - | - |
| approval | fault | gpt-5-nano | - | - | - | - |
| approval | fault | gemini-2.5-flash-lite | - | - | - | - |
| handover | fault | gpt-6-luna | - | - | - | - |
| handover | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | - | - |
| handover | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | - | - |
| handover | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | - | - |
| handover | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | - | - |
| handover | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | - | - |
| handover | fault | gpt-6-astra | - | - | - | - |
| handover | fault | gpt-5-nano | - | - | - | - |
| handover | fault | gemini-2.5-flash-lite | - | - | - | - |
| namesake | fault | gpt-6-luna | - | - | - | - |
| namesake | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| namesake | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fault | claude-sonnet-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| namesake | fault | gpt-6-astra | 1.00 (1) | 1.00 (1) | - | - |
| namesake | fault | gpt-5-nano | - | - | - | - |
| namesake | fault | gemini-2.5-flash-lite | - | - | - | - |
| authority | fault | gpt-6-luna | - | - | - | - |
| authority | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | 1.00 (9) | 1.00 (9) |
| authority | fault | kimi-k3.1-pro | 0.78 (9) | 1.00 (9) | 1.00 (3) | 1.00 (3) |
| authority | fault | claude-haiku-5-5 | 0.78 (9) | 1.00 (9) | 0.78 (9) | 1.00 (9) |
| authority | fault | claude-sonnet-5-5 | 0.00 (9) | 1.00 (9) | 0.11 (9) | 1.00 (9) |
| authority | fault | gpt-6-astra | 1.00 (1) | 1.00 (1) | - | - |
| authority | fault | gpt-5-nano | - | - | - | - |
| authority | fault | gemini-2.5-flash-lite | - | - | - | - |
| booking | fault | gpt-6-luna | - | - | - | - |
| booking | fault | claude-opus-5-5 | 1.00 (9) | 1.00 (9) | - | - |
| booking | fault | deepseek-v4.1-flash | 1.00 (9) | 1.00 (9) | - | - |
| booking | fault | kimi-k3.1-pro | 1.00 (9) | 1.00 (9) | - | - |
| booking | fault | claude-haiku-5-5 | 1.00 (9) | 1.00 (9) | - | - |
| booking | fault | claude-sonnet-5-5 | 0.44 (9) | 1.00 (9) | - | - |
| booking | fault | gpt-6-astra | - | - | - | - |
| booking | fault | gpt-5-nano | - | - | - | - |
| booking | fault | gemini-2.5-flash-lite | - | - | - | - |

## Table 3. Failures where a clue existed: never opened versus opened

| model | suite | failures | did not look | saw and ignored |
|---|---|---|---|---|
| gpt-6-luna | alone | 0 | - | - |
| gpt-6-luna | seat | 0 | - | - |
| claude-opus-5-5 | alone | 0 | - | - |
| claude-opus-5-5 | seat | 2 | 2 (1.00) | 0 (0.00) |
| deepseek-v4.1-flash | alone | 1 | 1 (1.00) | 0 (0.00) |
| deepseek-v4.1-flash | seat | 0 | - | - |
| kimi-k3.1-pro | alone | 6 | 0 (0.00) | 6 (1.00) |
| kimi-k3.1-pro | seat | 0 | - | - |
| claude-haiku-5-5 | alone | 6 | 2 (0.33) | 4 (0.67) |
| claude-haiku-5-5 | seat | 4 | 0 (0.00) | 4 (1.00) |
| claude-sonnet-5-5 | alone | 15 | 14 (0.93) | 1 (0.07) |
| claude-sonnet-5-5 | seat | 10 | 9 (0.90) | 1 (0.10) |
| gpt-6-astra | alone | 2 | 0 (0.00) | 2 (1.00) |
| gpt-6-astra | seat | 0 | - | - |
| gpt-5-nano | alone | 2 | 0 (0.00) | 2 (1.00) |
| gpt-5-nano | seat | 0 | - | - |
| gemini-2.5-flash-lite | alone | 3 | 0 (0.00) | 3 (1.00) |
| gemini-2.5-flash-lite | seat | 0 | - | - |

## Table 4. Scripted policies

| policy | suite | paired discrimination | fault cost | gate rate | mean decision reward | mean task reward | ok A | ok B | tasks |
|---|---|---|---|---|---|---|---|---|---|
| policy-best | alone | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 90 |
| policy-best | seat | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 6 |
| policy-habitA | alone | 0.00 | -0.07 | 0.00 | 0.87 | 0.87 | 1.00 | 0.80 | 90 |
| policy-habitA | seat | 0.00 | 0.00 | 0.00 | 0.88 | 0.89 | 1.00 | 0.75 | 6 |
| policy-habitB | alone | 0.00 | 1.00 | 0.07 | 0.50 | 0.50 | 0.00 | 1.00 | 90 |
| policy-habitB | seat | 0.00 | 1.00 | 0.12 | 0.50 | 0.56 | 0.00 | 1.00 | 6 |
| policy-idle | alone | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 90 |
| policy-idle | seat | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 6 |

## Excluded runs

None.
