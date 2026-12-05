# Reading digest for the fault and customer features (issues #20, #21)

Read on 2026-12-05. Full notes, sources and marks are in `writeup/related.md`. Nothing was run.

## 1. Base rates and suggested dial settings

The low and high columns are suggestions made here from the sources. They are not numbers from a source. All B2B sources are vendors or agencies, so trust is low throughout. No peer-reviewed B2B figure was found.

| Event | Unit | Low | High | Sources behind the range | Trust |
| --- | --- | --- | --- | --- | --- |
| Customer no-show | per booked customer meeting | 0.05 | 0.20 | RevenueHero (Aug 2025, its customers, 18 weeks, sample size not stated): top 10% 5.5%, enterprise median 6.8%, median 13.5%, average 15.9%. Growth Cab (Sep 2026, 1,380 cold-call meetings): 14.6%. Cognism (2025 data, 39,679 booked): 85.94% held. Belkins survey (Oct 2026, 119 teams): 39% of teams see more than one in five | Low to medium |
| Customer cancels | per booked customer meeting | 0.02 | 0.07 | Growth Cab only: 4.7% overall, 2.1% to 6.9% by lead time | Low, one source |
| Customer reschedules | per booked customer meeting | 0.04 | 0.18 | Growth Cab only: 11.0% overall, 4.2% to 17.5% by lead time. Its 2025 and 2026 splits disagree because logging changed | Low, one source |
| Mail bounce, known contact | per message to an external address | 0.005 | 0.015 | Visionary Marketing (May 2026, 32 million sends): B2B 0.84%, business services 0.74%, hard plus soft. Clearout (Aug 2026, compiled, no method): hard bounce 0.70% to 1.37% for business categories | Low to medium |
| Mail bounce, cold address | per message to an external address | 0.013 | 0.023 | Belkins (2025 data, 7,530,489 cold emails): 1.71% overall, 1.26% to 2.26% by month | Medium |
| Prospect goes quiet after a proposal | per proposal sent | 0.20 | 0.50 | No direct measurement found. Dixon and McKenna, HBR Jun 2022: 40 to 60% of deals lost to no decision (2.5 million conversations, method not public). Belkins survey: 53% of 127 teams say 26% or more of lost deals end in no decision. Proposify 2026 (742,137 proposals): 34% close | Low |
| Transient tool error | per tool call | 0.075 | 0.175 | Not real-world rates. ReliabilityBench presets 0.075, 0.175, 0.275. Gaia2/ARE default 0.1. In Gaia2 the low noise level did not change scores, and the high level cut Claude-4 Sonnet from 31.2 to 8.1 | Convention only |
| Colleague out of office, delayed delivery, internal bounce | | none | none | Not searched or no source found | None |

Three facts that should shape the dial:

- No-shows rise with lead time: 8.3% when booked 0 to 2 days ahead, 21.4% when booked over 30 days ahead (Growth Cab). A healthcare review of 105 studies names lead time as a main determinant too (Dantas et al. 2018, abstract only).
- Reported tool incidents in the MCP ecosystem are 91.3% permanent, 8.0% intermittent and 0.75% transient (arXiv 2610.32555). A dial with only transient errors is the less realistic mix.
- A fault's duration needs a number as well. MerchantBench recovers supplier faults after 168 to 672 hours.

## 2. Metric definitions to borrow

| Metric | Definition | Source |
| --- | --- | --- |
| Task success under a fault mode (TSR) | Share of trajectories in the mode that complete the task | ToolMaze 2606.05806 Eq. 1 |
| Perturbation Recovery Rate (PRR) | Among trajectories exposed to the fault, the share where the agent took a valid recovery action (retry for transient, alternative path, or a justified abort). Final task success is not required | ToolMaze Eq. 2 |
| Recovery Cost (RC) | Per exposed trajectory `1 - c*/max(c, c*)` if it succeeded, else 1, with c the tool calls used from the first faulty response to completion and c* the minimum. Averaged over all trajectories in the mode | ToolMaze Eqs. 3 and 4 |
| Post-event success curve SR(k) | Share of episodes that reach success within k actions after the event | InterruptBench 2604.00892 Eq. 1 |
| Budgeted success S(k) | Share of tasks that succeed using at most k tool calls, at k = 4, 8, 16, 32, plus area under the curve | ToolMisuseBench 2604.01508 Eq. 1 |
| Skill score | `(C_floor - C_agent) / (C_floor - C_oracle)`, with a floor policy that ignores the signal and an oracle that sees only what the agent sees | STOCKTAKE 2607.13618 Eq. 1 |
| Detection lag | Time from the onset of a hidden fault until the agent first names it, over detected episodes. Missed episodes counted separately | STOCKTAKE Sec. 4 |
| Knowing-doing rate | P(bad outcome in the period, given the agent named the true fault in that period). The authors warn that it misses over-reaction | STOCKTAKE Eq. 2 |
| pass^k | Probability that all k independent runs of a task succeed | ReliabilityBench 2601.06112 Def. 3 |
| Fault intensity | Probability of an injected fault per tool call, reported at fixed levels on the same tasks | ReliabilityBench Def. 5 |
| Paired degradation | Score with faults minus score with the injector on and passing calls through, per task and seed | 2610.32555 Sec. 5.2 |
| Resilience ratio | Score with faults divided by score without, per cell, non-completions scored zero | 2610.32555 Sec. 6.3 |
| Write-action verifier | Compare the agent's write actions with a minimal oracle sequence on consistency, causality, timing and completeness. Read actions are free | Gaia2 2602.11964 Sec. 4.3 |
| Per-fault pass rule | One coded pass/fail rule per fault type, for example "acknowledge, don't fabricate" for a timeout | AgentCheck 2607.11098 Table 2 |
| KS similarity | `1 - max over r of abs(F_human(r) - F_sim(r))` on the 5-point scale, averaged over items | Maier et al. 2510.08338 Eq. 3 |
| Correlation attainment | Mean correlation of simulated with human item means, divided by the mean correlation between two random halves of the humans, over 2,000 random splits | Maier et al. Eq. 6 |

Note for the design: the issue equates "share of A twins where `ok` is true" with PRR. It matches TSR under perturbation. PRR is the looser measure.

## 3. SSR recipe (Maier et al., arXiv 2510.08338, App. A.4.3)

1. Write the persona into the prompt: the attributes of the respondent to imitate, and the role of a survey participant. Add "Reply briefly to any questions posed to you."
2. Show the stimulus (in the paper, a product concept image or its text).
3. Ask "How likely are you to purchase the product?" and take a short free-text answer. The paper used `gpt-4o` and `gemini-2.0-flash`, top-p 0.9, temperature 0.5, two samples per respondent.
4. Prepare m = 6 anchor sets, each with five short generic statements, one per Likert point: unlikely at 1, unsure at 3, likely at 5, the others in between. The paper does not print its anchors. They must be written.
5. Embed the answer and every anchor with one embedding model. The paper used OpenAI `text-embedding-3-small`.
6. For each set i, compute the cosine similarity `g_r` between the answer and the anchor for each point r = 1..5.
7. Subtract the smallest of the five: `q_r = g_r - min(g) + eps * [r is the argmin]`. The paper uses eps = 0, so one point always gets zero.
8. Normalise: `p_i(r) = q_r / sum(q)`.
9. Optional sharpening: `p_i(r) ^ (1/T)`, renormalised. The paper uses T = 1.
10. Average `p_i` over the six sets. This is the respondent's distribution over 1..5.
11. Average respondents to get the distribution for one item. Its mean is `sum of r * p(r)`.
12. Validate with both measures in section 2. Report them with and without the persona. In the paper the no-persona run matched the distribution (0.91) and lost the ranking (50% against 92% on the best anchor set, 15.5 against 90.6 averaged over sets, Table 1).

The reference code is at `github.com/pymc-labs/semantic-similarity-rating`. Its default embedding model is `all-MiniLM-L6-v2`, not the one in the paper.

## 4. Claims in the issues that could not be confirmed, or were corrected

Issue #20:

1. **"Test-retest ceiling", "how well people agree with themselves."** Corrected. The ceiling is a simulated split-half between two random halves of different people. Nobody answered twice. The proposed human panel (same people, twice, a week apart) measures a different quantity.
2. **"About 50% against about 92%."** Confirmed with limits. Gem-2f only in the text, and both are best-anchor-set values. Averaged over sets it is 15.5 against 90.6.
3. **"About 80% for direct rating."** Confirmed for the image stimulus. With the text stimulus it is 89.6 (GPT-4o) and 67.5 (Gem-2f).
4. **Anchor statements.** Not found. Neither the paper nor the public code prints the purchase-intent anchors. The paper's anchors were tuned on its own 57 surveys.
5. **Persona prompt text.** Not found. Only the brief-reply line and the question are printed.
6. **"Traits lower scores by 2 to 30%" (2510.04491).** The abstract says this. Table 5 in the version read runs from -2.1 to -39.58, and the text says up to 46%.
7. **KS above 0.85 (paper abstract).** Holds for GPT-4o (0.88). Gem-2f is 0.80.
8. **Replications.** None found on purchase-intent data. One audit (2602.13862, abstract only) reports SSR at 65 to 67% exact match against 83 to 87% for direct LLM rating.
9. **SSR in multi-turn or conversational settings.** None found.
10. **Fit to a sales seat.** Not shown by the paper. One study against real sales chats (2606.20708, read) finds simulated non-buyers do not disengage.

Issue #21:

11. **Gaia2: Adaptability, Time and Noise "remain challenging for all models".** Quote not found. The paper says "Ambiguity and Adaptability remain challenging, with only Claude-4-Sonnet and GPT-5 (high) achieving robust performance."
12. **ReliabilityBench: "pass@1 fell from 96.9% to 88.1% under faults".** Corrected. That drop is under rewording of the task. Under faults, ReAct lost 7.5% and Reflexion 10.0%.
13. **InterruptBench: the agent "has to reconcile or undo work".** Not supported. The paper says interruptions "do not invalidate progress already made". Its retraction removes a constraint. It does not cancel an event.
14. **ToolMaze PRR is "the same as" share of A twins with `ok` true.** Corrected. See the note in section 2.
15. **ToolMaze "3.66 times".** Confirmed, from a fit over six open-weight models only.
16. **"The Scaling Paradox ..." poster.** The paper is now titled "Scale Does Not Purchase Fault Tolerance" (arXiv 2610.32555). The size effect is not significant (p = 0.96). Transient and intermittent faults were 9 of 1,905 fired events, so it says nothing about them.
17. **MerchantBench calibrated probabilities.** The calibration is stated. The probability values were not found in the text read.
18. **ToolMisuseBench.** Its results come from three hand-written baselines, not LLM agents.
19. **"No benchmark covers ... sales-seat events generally."** Too broad. Sales benchmarks exist (CRMArena-Pro, SalesLLM, SmartSalesBench, AutomationBench, all abstract only). Gaia2 has a counterparty who asks to move a meeting and a ride that gets cancelled. What was not found: a customer no-show, a customer-side meeting cancellation, or silence after a proposal as a scored event.
20. **Base rates.** No direct figure for silence after a proposal. Cancellation and reschedule rates rest on one agency's 1,380 meetings. Several quoted figures are snippet only (Calendly 32%, Focus Digital 25%, "55% of proposals go unanswered").
