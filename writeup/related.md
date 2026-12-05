# Related work: reading notes for issues #20 and #21

Read on 2026-12-05. Nothing was run. No existing file was changed.

How each source is marked, following `FINDINGS.md`:

- **read**: the arXiv HTML full text was downloaded and the cited section, table or figure caption was read. Numbers were seen in the paper text.
- **read (via fetch tool)**: a web page was opened through a fetch tool that returns a model-written extract. The numbers come from that extract, not from the raw page. Treat as one step weaker than read.
- **abstract only**: only the abstract page was opened.
- **snippet only**: seen only in a search summary. Unconfirmed.
- **could not be fetched**: the fetch failed.

arXiv papers were read in the version served at `arxiv.org/html/<id>` on 2026-12-05.

---

## A. Simulated customers (issue #20)

### A1. Maier et al., arXiv 2510.08338 (read, v3 of 27 Oct 2025)

Title: "LLMs Reproduce Human Purchase Intent via Semantic Similarity Elicitation of Likert Ratings". Authors: Maier, Aslak, Fiaschi, Rismal, Fletcher, Luhmann, Dow, Pappas, Wiecki. 28 pages. A preprint. No journal reference on the arXiv page.

Every number the issue lists, checked against the paper:

| Claim in issue #20 | What the paper states | Where | Verdict |
| --- | --- | --- | --- |
| 57 surveys | "57 consumer research surveys on personal care product concepts", one company, US participants | Sec. 3.1, App. A.1 | Confirmed |
| About 9,300 respondents | "N=9,300 in total", 150 to 400 per survey, each survey a unique set of people | Sec. 3.1, App. A.1 | Confirmed |
| Direct rating reaches about 80% of the ceiling | "Both LLMs yielded a correlation attainment of about rho=80%". Table 1: 81.7 (GPT-4o) and 80.2 (Gem-2f), image stimulus, T=0.5 | Sec. 4.1, Table 1 | Confirmed, for the image stimulus only. With the text stimulus Table 1 gives 89.6 (GPT-4o) and 67.5 (Gem-2f) |
| KS similarity 0.26 (GPT-4o), 0.39 (Gemini 2.0 Flash) for direct rating | K^xy = 0.26 and 0.39 | Sec. 4.1, Table 1 | Confirmed |
| Answers pile up on 3 | "models typically replied with response '3'". Real data mostly 4 and 5 | Sec. 4.1, Figs. 9 to 12 | Confirmed |
| SSR about 90% of ceiling, KS about 0.88 (GPT-4o) | rho = 90% and K^xy = 0.88 for GPT-4o. Table 1: 90.2 and 0.88 | Sec. 4.2, Table 1, Figs. 2 and 3 | Confirmed |
| No persona: KS about 0.91 | K^xy = 0.91, Gem-2f, no demographics | Sec. 4.3, Table 1, Figs. 29 to 31 | Confirmed |
| No persona: ranking about 50% against about 92% | "for the best reference set, correlation attainment only reached rho=50% compared to rho=92%" | Sec. 4.3 | Confirmed, with two limits. See below |

Limits on the last row that the issue does not mention:

- The text gives this result for Gem-2f only. It says "similar results in further experiments for both models (see Figs. 23 to 28)".
- Both numbers are for the single best reference set (set 4: 50.1; set 5: 92.4 in Table 1). Averaged over the six sets, Table 1 gives 15.5 without demographics against 90.6 with demographics (Gem-2f, image, T=0.5). The collapse is larger on the averaged measure.

Other numbers worth having (all read):

- SSR with Gem-2f: rho 90.6, K^xy 0.80 (Table 1, Sec. 4.2). The abstract says "KS similarity > 0.85". That holds for GPT-4o (0.88), not for Gem-2f (0.80).
- Follow-up Likert rating (free text, then the same model maps it to a number): rho 85% GPT-4o and 90% Gem-2f, K^xy 0.72 and 0.59 (Sec. 4.2).
- A LightGBM model trained on half the surveys: rho 65%, K^xy 0.80 (Sec. 4.4, App. D).
- A second question ("How relevant was the concept?"), Gem-2f, three new anchor sets: rho 82% for SSR and 91% for follow-up rating, K^xy 0.81 and 0.62 (Sec. 4.4). On this question SSR ranks worse than the follow-up rating.
- Human mean purchase intent is 4.0. Sec. 3.1 gives its standard deviation across surveys as 0.1. App. A.3 gives 0.2. The paper is inconsistent here.
- Synthetic means are "far more spread out" than human means (Sec. 4.2).

### A2. How SSR works, in enough detail to implement

**Elicitation (Sec. 3.4, App. A.4).**

- One synthetic respondent per human respondent, with the same demographic attributes or a subset: age, gender, income, location, ethnicity where known.
- The model is primed "to be a participant in a product research survey and to impersonate a consumer" with those attributes. The full persona prompt is not printed.
- The system prompt contains "Reply briefly to any questions posed to you."
- The stimulus is the product concept as an image (description plus possibly concept art). A text-only variant used a transcription of the image.
- The question is "How likely are you to purchase the product?"
- The model answers in a short free text.
- Models: `gpt-4o` and `gemini-2.0-flash`. Sampling: top-p 0.9, temperature 0.5 or 1.5. The main text reports 0.5. Two samples per prompt (n = 2).

**Anchors (App. A.4.3, App. C.1).**

- Six sets of reference statements (m = 6). Five statements per set, one per Likert point.
- The lowest anchor says a purchase is unlikely. The middle one expresses indifference or uncertainty. The highest says a purchase is likely. The two others sit between their neighbours.
- Anchors are short, generic and not tied to a product.
- **The paper does not print the anchor statements.** It gives two examples of extremes in passing: "It's very unlikely that I'd buy it." and "It's very likely that I'd buy it." (App. A.4.3).
- The public code (`github.com/pymc-labs/semantic-similarity-rating`, read: `compute.py`, README) does not ship the purchase-intent sets either. Its README example uses "Strongly disagree" to "Strongly agree".
- The paper says the six sets were "manually optimized for the 57 surveys" (Sec. 5). They were tuned on the test data.

**Embedding (App. A.4.3).** OpenAI `text-embedding-3-small`. `text-embedding-3-large` "left the results virtually unchanged". The public code defaults to `all-MiniLM-L6-v2`, which is not what the paper used.

**Similarity to distribution (App. A.4.3, Eqs. 7 to 9).** For response text t, reference set i, and Likert point r in 1..5:

```
gamma(sigma_r, t) = (v_sigma_r . v_t) / (|v_sigma_r| |v_t|)                       (Eq. 7, cosine)

p_i(r)  proportional to  gamma(sigma_r,i , t) - gamma(sigma_l,i , t) + eps * delta(l, r)   (Eq. 8)
        where l is the anchor with the minimum similarity in set i,
        and sum over r of p_i(r) = 1

p_i(r, T)  proportional to  p_i(r)^(1/T),  renormalised                           (Eq. 9)
```

- The paper uses eps = 0 and T = 1 throughout.
- With eps = 0 the point with the lowest similarity always gets probability 0. The paper says so.
- Without subtracting the minimum "the resulting pmf will be almost entirely flat".
- The final pmf for one response is the mean of p_i over the six sets.
- A survey distribution is the mean of the respondent pmfs. Mean purchase intent is sum over r of r times p(r) (Eqs. 1 and 2).
- The public code writes the normalised form as `(gamma_r - gamma_min + eps*delta) / (sum_r gamma_r - 5*gamma_min + eps)` and uses `(1 + cosine)/2` as gamma. With eps = 0 this gives the same pmf as Eq. 8.

**Two success measures (Sec. 3.3, App. A.3).**

- KS similarity per survey: `1 - max over r of |F_human(r) - F_synthetic(r)|` (Eq. 3). K^xy is its mean over the 57 surveys.
- Correlation attainment: `rho = E[R^xy] / E[R^xx]` (Eq. 6).

**How the ceiling is computed (App. A.3).**

1. For each survey, split the human respondents at random into two halves: test and control.
2. Draw a random sample of synthetic respondents of the same size as a half.
3. Compute mean purchase intent per survey for each of the three groups.
4. R^xx is the Pearson correlation, across the 57 surveys, between test means and control means. R^xy is the correlation between human test means and synthetic means.
5. Repeat 2,000 times. Average each correlation. Divide.

This is a simulated split-half. Two halves hold different people. Nobody answered twice. The paper says "we cannot obtain a traditional test-retest reliability estimate". `FINDINGS.md:33` and `NOTES.md:7` call it "how well people agree with themselves". That wording is too strong. The ceiling measures how well one group of people predicts another group on the ranking of 57 concepts.

### A3. What the paper does not show

- It tests one-shot survey answers about product concepts. There is one question, one answer and no second turn.
- It does not test multi-turn sales conversations, negotiation, buying over weeks, or reaction to an agent's mistakes.
- It does not test B2B buyers. The respondents are US consumers and the products are personal care items from one company.
- It measures stated purchase intent, not purchases. The authors write that synthetic consumers "cannot fully capture the real-world contingencies of purchasing behavior" (Sec. 5).
- It validates at panel level: distributions and ranking of concept means. It does not claim to predict one person's answer.
- Demographics are only partly reproduced. Age and income patterns match. Gender, region and ethnicity "were not consistently replicated" (Sec. 5).
- The authors expect it to fail where the model has little background knowledge of the domain (Sec. 5).
- The anchors were tuned on the same 57 surveys used for the result.
- The human ceiling is split-half, not a retest of the same people.

So the paper is precedent for a method: persona conditioning, free-text elicitation, and scoring against a human ceiling on both ranking and distribution. It is not evidence that simulated customers behave like real ones in a sales seat.

### A4. Counter-evidence

| Paper | Claim | Number | Where | Mark |
| --- | --- | --- | --- | --- |
| 2603.11245, Zhou et al., "Mind the Sim2Real Gap in User Simulation for Agentic Tasks" (11 Mar 2026) | LLM user simulators are too cooperative and inflate agent success above the human baseline | 451 people, 165 tau-bench tasks, 31 simulators. Agent success with humans 63.6%. With top simulators 77.8%. Best simulator scores 76.0 on the paper's User-Sim Index against 92.7 for humans | Abstract; Sec. 1; Sec. 5; Fig. 8 in App. A.8; Table 1 | read |
| 2601.17087, Seshadri et al., "Lost in Simulation" (23 Jan 2026) | Swapping only the model behind the user changes agent success | "nearly a 9 percentage point difference": 67.0 +/- 3.3 with Sonnet 3.7 as user against 75.9 +/- 3.5 with Sonnet 4.5. Agent fixed at GPT-4o, 115 retail tasks, 3 runs. Also: 45.2% agent success with US human participants | Sec. 4.1, Table 1; Sec. 4.2 | read |
| 2510.04491, He et al., "Impatient Users Confuse AI Agents" (6 Oct 2025) | Adding user traits (impatience, confusion, skepticism, incoherence) lowers agent scores | Abstract: "on average a 2%-30% performance degradation". Table 5 in the version read: per model and domain averages from -2.1 (GLM-4.5, retail) to -39.58 (GPT-5, retail). Intro and conclusion: "up to 46%" | Abstract; Sec. 6.2, Table 5 | read |

Notes:

- 2603.11245: the specialised user-simulation models fall below the human baseline. The authors attribute this to weak instruction following, not to realism (Sec. 5 footnote).
- 2510.04491: the issue's "2 to 30%" matches the abstract. Table 5 goes beyond 30. Cite the abstract range as the authors' summary, or cite Table 5 directly. The trait users are produced by activation steering of an open model, not by people. The numbers show agent brittleness, not simulator realism.
- `FINDINGS.md:31` marks 2603.11245 and 2601.17087 as abstract and 2510.04491 as scout. All three are now read.

One more source found during the citation search. It is the closest thing to a study of simulated buyers against real buyers:

| Paper | Claim | Number | Where | Mark |
| --- | --- | --- | --- | --- |
| 2606.20708, Chen, "Simulated Customers Never Walk Away" (16 Jun 2026) | Against real sales chats with known payment outcomes, simulators reproduce eventual buyers but make eventual non-buyers look closer to buying | 2,790 production conversations, 793 with a verified payment. Simulated non-buyers: expressed resistance 25.1% to 13.5%, deliberation 21.9% to 40.1%. Contrast d = 0.38, p < 0.001, n = 374 conversations. Telling the simulator it may disengage leaves the contrast at d = 0.34 | Abstract; Sec. 1; Sec. 5.1 to 5.2; limits in Sec. 6.6 | read (abstract, intro, data section, limits) |

Limits: one author, one domain (a Chinese matchmaking service where parents buy for adult children), consumer not B2B. The paper says the outcome-conditioned result "awaits replication" (Sec. 6.6). `FINDINGS.md:64` says no primary study of LLM buyers against human buyers was found. This one qualifies in part.

### A5. Citation search on 2510.08338

What was searched:

- Semantic Scholar Graph API, citations of `arXiv:2510.08338`: 21 citing records on 2026-12-05.
- Two web searches: the method name with "replication critique", and the method name with "multi-turn conversation negotiation simulated customer".
- Google Scholar was not queried.

Result in one line: two papers apply or audit SSR itself. None applies SSR to a multi-turn or conversational setting. No independent replication on purchase-intent data was found. No peer-reviewed critique was found.

Papers that use or test SSR:

| Paper | What it says | Mark |
| --- | --- | --- |
| 2607.28550, Heath and Alexander, "Correcting Mode Collapse in Silicon Sampling with Semantic Similarity Rating" (30 Jul 2026) | Applies SSR to political attitude questions. Reports that it improves the fidelity of response distributions and has few parameters to calibrate. No number in the abstract | abstract only |
| 2602.13862, Pichardo, "Measuring Self-Rating Bias in LLM-Generated Survey Data" (14 Feb 2026) | Calibrates SSR as an independent mapper. SSR reaches 65 to 67% exact match and 91% within one point. Direct LLM rating reaches 87% (Claude) and 83% (GPT-4o). Everyday-language anchors beat formal ones by 29 points. LLM self-rating has about 4 times less error variance (0.21 against 0.87). Concludes SSR's value is independence from the generating model, "not accuracy superiority" | abstract only |

Related work that cites the paper (all abstract only):

| Paper | Relevance |
| --- | --- |
| 2601.22812, Gonnermann-Mueller et al., "Stable Personas" (30 Jan 2026) | The only citing paper on multi-turn behaviour. Seven LLMs, persona prompts, conversations of 18 turns. Self-reports stay stable. Observer-rated persona expression declines over long conversations |
| 2612.05544, Ye et al., "MarketingSynth" (3 Dec 2026) | 1,051 human survey records, 39 software marketing creatives. Individual fidelity r = .067 with demographics alone, r = .489 with context-relevant behavioural attributes. Small human samples (25 to 200) calibrate population estimates. Closest to B2B |
| 2608.29455, Ahn et al., "Item-Mean Surrogates" (29 Aug 2026) | Most reported surrogate accuracy comes from predicting item means. Richer personas do not recover person-level signal. Uses a dataset where the same people answered twice |
| 2607.24649, Pandey and Jajoo (27 Jul 2026) | 94-person concept test. LLM-simulated reasons often echo the concept text and do not recover the person's path to accepting or rejecting |
| 2610.14912, Lukauskas and Sarkauskaite (10 Oct 2026) | Synthetic respondents reach sample-level fidelity. They are worse than other respondents' answer frequencies as forecasts of one person |
| 2608.02345, Hut and Masoero (3 Aug 2026) | 67 historical marketing A/B tests. Simulated agents get the sign right (overlap 0.70) and overshoot the size |
| 2606.28963, Choi et al. (27 Jun 2026) | Fine-tuning on a small human pilot balances three kinds of fidelity |
| 2605.17079, Wang et al., ConsumerSimBench (16 May 2026) | Best model covers 47.8% of real consumer reaction criteria |
| 2609.09882, Kraisingkorn et al. (9 Sep 2026) | Scored-token readouts rank outcomes better than generated answers in 12 of 13 cells |
| 2611.05553, Saxena et al. (3 Nov 2026) | Decision models reproduce variation in human answers better than LLMs in three economic settings |

Seen as a title in the Semantic Scholar list and not opened (snippet only): 2609.27639, 2605.17370, 2602.18891, 2507.01061, 2506.16702, a CHI 2026 paper with the same authors as 2601.22812, and two journal articles (DOIs 10.22439/jba.v15i1.7810 and 10.3389/flang.2026.1753250).

Press coverage (VentureBeat, Decrypt, Yahoo Tech) raises the dependence on anchor wording. Snippet only.

### A6. Related-work paragraph

Every number below was seen in the source cited.

> SalesmenBench's planned customer population borrows its method from Maier et al. (arXiv 2510.08338). They compare LLM answers with 57 purchase-intent surveys of 9,300 people. A direct 1 to 5 rating recovers the ranking of products at about 80% of a split-half human ceiling, but the answer distributions are wrong (KS similarity 0.26 for GPT-4o). Free text mapped to the scale by embedding similarity reaches 90% and 0.88. Without a persona the distribution still matches (0.91) while ranking falls to 50% against 92%. A simulator must therefore be checked on both. The paper tests single survey answers, not sales conversations. In conversations, simulated users are too cooperative: agent success was 63.6% with people and up to 77.8% with simulators (2603.11245). Changing only the user model moved success by nearly 9 points (2601.17087). Against 2,790 real sales chats, expressed resistance fell from 25.1% for real non-buyers to 13.5% for their simulated versions (2606.20708). We use the method for calibration and do not claim realism from it.

---

## B. Fault injection (issue #21)

### B1. Reading notes for each paper in the issue's table

#### Gaia2, arXiv 2602.11964 (read) and ARE, arXiv 2509.17158 (read)

Froger et al., Meta. 2602.11964 submitted 12 Feb 2026. 2509.17158 submitted 21 Sep 2025. The ICLR 2026 site lists Gaia2 as an oral (read via fetch tool). The arXiv page does not state the venue.

What it injects:

- The environment runs on its own clock. Model generation time consumes simulated time (2602.11964 Sec. 3).
- 1,120 scenarios. Five core splits with 800 human-authored scenarios: Execution, Search, Ambiguity, Adaptability, Time. Two augmentations applied to base scenarios: Noise and Agent2Agent (Sec. 4.1).
- Adaptability: the environment changes as a consequence of the agent's own earlier action, "such as a response to an email sent by the agent, or the cancellation of a ride booked by the agent" (App. B.1). One example has a friend reply with another time and the agent must reschedule.
- Time: act within a deadline. Scenarios are capped at 5 minutes (App. B.1).
- Noise: "tool anomalies (e.g., random execution failures, signature changes) and irrelevant environment events (e.g., incoming spam emails)" (Sec. 4.1). ARE gives the defaults: tool failure probability 0.1 per call and 10 random environment events per minute (2509.17158 Sec. 3.2).

Metric definitions:

- pass@1, three runs per model, overall score is the mean over splits (Table 2).
- The verifier compares the agent's write actions with a minimal oracle sequence. Read actions are free. It checks four things: consistency (tool names and counts match, exact match on rigid arguments, an LLM rubric on free-text ones), causality (parents before children in the dependency graph), timing (tolerance windows), completeness (all oracle writes matched) (Sec. 4.3).

Headline numbers (Table 2 and Sec. 5.1 of 2602.11964):

- GPT-5 (high): overall 42.1. Time 0.0. Noise 35.4. Adaptability 40.4.
- Claude-4-Sonnet: overall 34.8. Kimi-K2: 20.1.
- "Noise robustness also lags, with most models scoring below 20".
- Noise level sweep, Claude-4 Sonnet on Gaia2-mini: none 31.2, low 35.0, medium (default) 23.8, high 8.1 (2602.11964 Table 7; same numbers in 2509.17158 Table 6). The lowest noise level did not hurt.

Issue claims:

- "42% pass@1 and failed time-sensitive tasks": confirmed.
- "A verifier on write actions": confirmed.
- Splits named Adaptability, Time, Noise: confirmed. Noise is an augmentation, not a core split.
- The quoted phrase 'remain challenging for all models' for Adaptability, Time and Noise: **not found**. The sentence in the paper is "Ambiguity and Adaptability remain challenging, with only Claude-4-Sonnet and GPT-5 (high) achieving robust performance." Time and Noise are described in separate sentences.
- "ICLR 2026 oral": confirmed on the ICLR site (via fetch tool).

#### ToolMaze, arXiv 2606.05806 (read)

Zhu et al., "When Tools Fail: Benchmarking Dynamic Replanning and Anomaly Recovery in LLM Agents", 4 Jun 2026.

What it injects (Sec. 3.2, 3.4):

- Two axes. Complexity C1 to C4 is the shape of the tool-call graph: linear, one-to-N alternatives, many-to-many, and mixed.
- Perturbation P1 to P4 is a 2 by 2 grid. P1 explicit transient. P2 explicit permanent. P3 implicit transient. P4 implicit permanent.
- Explicit means a machine-readable error such as HTTP 404. Implicit means a well-formed output that is semantically wrong.
- Transient faults affect only the first call. Permanent faults leave the tool unavailable or corrupted.
- Injection is deterministic. Each task carries a profile that names the tool to fail and the synthetic response to return. Every model sees the same injected response.
- 270 tools, 400 base tasks, 2,000 instances with the unperturbed baseline. Max 25 agent steps. Nine models. Two prompts: with and without a hint that tools may fail (Sec. 4.1).

Metric definitions (Sec. 3.5, Eqs. 1 to 4). T_m is the set of trajectories under mode m. I_succ, I_pert and I_recov are 0/1 indicators per trajectory.

```
TSR_m = (1/|T_m|) * sum over tau of I_succ(tau)

PRR_m = sum over tau of I_recov(tau) * I_pert(tau)  /  sum over tau of I_pert(tau)

C_rec(tau) = 1 - ( c*(tau) / max(c(tau), c*(tau)) ) * I_succ(tau)

RC_m = (1/|T_m|) * sum over tau of I_pert(tau) * C_rec(tau)
```

- I_pert = 1 if the trajectory was exposed to the injected fault.
- I_recov = 1 if the agent "successfully executes a valid recovery strategy: (1) retrying for transient faults, (2) utilizing an alternative path, or (3) wisely aborting unsolvable tasks".
- "PRR strictly evaluates error recovery independently of final task success."
- c(tau) is the number of tool calls the agent used from the first perturbed response to completion. c*(tau) is the theoretical minimum.
- RC is 0 for an optimal recovery and 1 for a failed one.
- Note the denominator of RC is all trajectories in the mode, not only exposed ones.
- Composite ranking score: `(Avg(TSR) + Avg(PRR) + (1 - Avg(RC))) / 3`.

Headline numbers (Sec. 4.3):

- Explicit minus implicit PRR gap, with the hint prompt: 37.15% overall, 53.75% for transient (P1 minus P3), 20.54% for permanent (P2 minus P4) (Fig. 6). These are differences between two percentages.
- Mean PRR is 81.44% under P1 and 38.12% under P2.
- Under P4, PRR is below 20% and RC is above 70% (Fig. 4).
- Scale: a log-linear fit over the six open-weight models gives +17.85 points of unperturbed TSR per tenfold increase in parameters and +4.88 points of PRR. The ratio is the 3.66 (Fig. 5).
- The hint prompt helps but only partly.

Issue claims:

- 2 by 2 grid, PRR, Recovery Cost: confirmed.
- "recovery rate drops about 37%": confirmed as a 37.15 gap in PRR between explicit and implicit modes.
- "3.66 times more slowly": confirmed, from six open-weight models only.
- Issue section 3 says recovery rate as "share of A twins where `ok` is true" is "the same as ToolMaze's PRR". **Corrected.** PRR counts a valid recovery action whether or not the task finally succeeds. The share of A twins with `ok` true matches ToolMaze's TSR under perturbation, not PRR.

#### ReliabilityBench, arXiv 2601.06112 (read)

Gupta (single author), 3 Jan 2026.

What it injects (Sec. 3.5, 4.5, Table 3):

- A wrapper around tool execution injects a fault with a probability per tool call.
- Fault types: TransientTimeout, ConnectionReset, SoftRateLimit, HardRateLimit, PartialResponse, SchemaDrift, StaleData, EmptyResponse. Each is marked recoverable by retry or not.
- Preset failure rates per call: lambda 0.1 means 0.075, lambda 0.2 means 0.175, lambda 0.3 means 0.275 (Sec. 4.5). Only lambda 0 and 0.2 were run.
- Four domains. The scheduling domain has `book_meeting`, `check_calendar`, `cancel_meeting`, `list_meetings` (Sec. 4.1). The agent can cancel. The world does not.

Metric definitions (Sec. 3.2, 3.3):

- `pass^k = P(all k independent runs succeed)`.
- Perturbation level eps: weight of meaning-preserving rewrites of the task text.
- Fault intensity lambda: probability of fault injection per tool call.
- Reliability surface: `R(k, eps, lambda) = E over tasks of pass^k(perturb_eps(task)) given fault profile lambda`.
- Success is judged by end state, not text.

Headline numbers:

- Table 5, Gemini 2.0 Flash: 96.88% at eps = 0, 88.12% at eps = 0.2. This is the effect of rewording the task, not of faults.
- Fig. 2, faults: from lambda 0 to 0.2, ReAct loses 7.5% and Reflexion loses 10.0% of pass^2.
- Table 8, at lambda 0.2: ReAct recovered from 38 of 47 faults (80.9%), Reflexion from 35 of 52 (67.3%). Extra tool calls per fault: +1.2 and +1.8.
- Table 9, one fault type at a time at lambda 0.2: timeout only 98.75%, rate limit only 93.75%, partial response only 97.50%, mixed 96.25%.
- 1,280 episodes in total. Two models. k = 2.

Issue claims:

- Fault tolerance as its own axis: confirmed.
- "pass@1 fell from 96.9% to 88.1% under faults": **corrected**. That drop is under task perturbation (eps 0 to 0.2), for Gemini 2.0 Flash. The fault effect is the 7.5% and 10.0% above.
- "rate limits hurt most": confirmed, by 2.5 points against the mixed profile. The sample is small (320 ablation episodes).

#### InterruptBench, arXiv 2604.00892 (read)

Zou et al., "When Users Change Their Mind", 1 Apr 2026.

What it injects (Sec. 2.2, 2.3, 3.2):

- Built on the 165 WebArena-Lite tasks. Web actions change persistent state.
- Three interruption types. Addition: the user adds details. Revision: the user corrects a mistaken query. Retraction: the user gave extra constraints and then removes some.
- The original task is rewritten so that the first query plus the interruption equals the original intent.
- The interruption is injected at a relative position of the no-interruption trajectory, "60% by default". Other positions are in App. E.
- "interruptions are informational: they do not reset the agent or the environment, and do not invalidate progress already made."
- Single and multiple interruptions. Six models.

Metric definitions (Sec. 3.3):

- Success is judged against the final intent after the update.
- Post-interruption success curve: `SR(k) = (1/N) * sum over i of 1[tau_i <= k]`, where tau_i is the number of actions after the interruption until success in episode i.
- Efficiency: output tokens and action count, compared with a matched no-interruption run on the same task, split by paired outcome (both succeed, both fail, one of each).

Headline numbers: success rises quickly up to about k = 10 actions after the update and then levels off (Sec. 4.1). Open-weight models level off at about 26% (Qwen), 30% (DeepSeek) and 23% (Mistral) at k = 30. Recovering episodes cost Haiku +6.67 actions and Opus -2.21 actions (Sec. 4.2, Table 1).

Issue claims:

- Addition, revision, retraction: confirmed.
- "injected at about 60% progress": confirmed. It is 60% of the baseline trajectory length.
- "so it has to reconcile or undo work": **not supported**. The paper states interruptions do not invalidate progress already made. Retraction here removes a constraint from a query. It does not cancel something that already happened. The paper is a precedent for mid-task injection and for the SR(k) curve, not for undoing committed work.

#### STOCKTAKE, arXiv 2607.13618 (read)

Deb and Krishnan, 15 Jul 2026.

What it injects: a 26-week supply-chain task with six hidden factor processes. Each can enter a stress regime. The agent sees only noisy symptoms (Sec. 3). Fifty seeds with curated stress profiles. Four models, one run per model and seed.

Metric definitions (Sec. 4):

- Two reference policies on the same seed and the same observation stream. Floor: a base-stock rule that reads no symptom. Oracle: an exact Bayes filter per factor driving a rollout policy, mean of 20 replications.
- `skill = (C_base - C_agent) / (C_base - C_orc)`. It is 0 at the floor and 1 at the oracle. A seed with negative headroom is excluded (n = 49).
- Stress episode: a maximal run of weeks in which one factor is truly stressed. 283 per model.
- Detection lag: weeks from episode onset until the factor is first named in the agent's written rationale, averaged over detected episodes. Missed episodes are reported separately.
- Knowing-doing rate: `KD = P(stockout in week t | a truly stressed factor is named in week t)`.
- Whether a rationale names a factor is judged by a small LLM grader that sees only the rationale.

Headline numbers (Sec. 5, Tables 2 and 3):

- All four models detect 84 to 88% of stress episodes. Mean lag 0.32 to 0.42 weeks.
- Skill: GPT-5.4 0.62, Claude Sonnet 5 0.49, Grok 4.5 -0.13, DeepSeek-V4-Pro -0.23.
- KD rate on persistent seeds 0.34 to 0.43. On isolated seeds 0.07 to 0.24.
- The two models below the floor stock out least. They over-respond. The authors do not rank models on KD for that reason.

Issue claim (an oracle on the same observations separates misreading the world from failing to act): confirmed. The over-response finding supports the issue's over-reaction metric.

#### MerchantBench, arXiv 2607.28956 (read: abstract, environment section, App. J configuration)

Shi et al., 31 Jul 2026.

What it injects:

- A 365-day seller simulation built on 98,843 real product records from 36,576 suppliers.
- Three upstream supplier events sampled at each step: Price Change, Product Delisting, Shipment Delay, "using product level probabilities calibrated from real platform fulfillment signals".
- "each triggered abnormality receives a sampled recovery time at which the affected supplier attributes return to their base states".
- The agent sees the changed price, availability and shipment time. It cannot see the flag, the probability or the recovery schedule.
- App. J: abnormalities recover after 168 to 672 hours. Price Change applies a factor from 0.9 to 1.5. Shipment Delay adds 12 to 96 hours.

Headline number: the best LLM configuration reaches 27.3% of the mean final net assets of human participants (abstract). Eight LLMs, two frameworks, 48 runs.

Issue claim (event probabilities calibrated from real platform data, each with a recovery time): confirmed. The numeric event probabilities were not found in the text read. They are shown as distributions in a figure.

#### MCP fault injection, NeurIPS 2026 poster 151564 and arXiv 2610.32555 (read)

Iannillo et al. The arXiv version (23 Oct 2026) is titled "Tool-Calling LLM Agents Under Realistic MCP Faults: Scale Does Not Purchase Fault Tolerance". The NeurIPS poster page now shows the same title (read via fetch tool). The title in the issue, "The Scaling Paradox ...", appeared only as a search result heading for that poster page.

What it injects (Sec. 2 to 4):

- MCP-Injector, a proxy on the MCP tool-call path. No change to agent or server.
- Six failure modes. Content: minor mistake, incorrect output, invalid output, explicit error. Timing: delayed response, silent drop.
- Three persistence regimes as seeded schedules. Permanent fires on every later matching call. Transient fires on one call and resets. Intermittent holds for a random number of calls, released with a per-call deactivation probability (d = 0.3, hand-set).
- Injection decisions come from a seeded stream. They are deterministic given the seed and the agent's call history. End-to-end runs are not bit-reproducible.
- The mix is calibrated to incidents mined from 57,240 issue and pull-request threads in 1,774 open-source MCP repositories. The profile is 91.3% permanent, 8.0% intermittent, 0.75% transient. Explicit errors are 10,393 of 14,829 classified failures.
- The profile matches the relative frequency of reported incident types. The paper says it does not give operational failure rates.

Metric definitions (Sec. 5.2, 6.3):

- Three conditions per task: proxy off, OP0 (proxy passing calls through), OPP (calibrated faults).
- Paired degradation per (task, seed): `delta = OPP - OP0`.
- Resilience ratio per cell: task-completion score under OPP divided by the score under OP0, with non-completions scored zero.
- Completion rate: share of cells that finish within the time and round limits.

Headline numbers:

- 1,350 cells: 25 tasks, 3 seeds, 3 stacks, 2 backbones (gpt-oss 20B and 120B), 3 conditions.
- Task-completion score falls from 8.08 to 3.23 out of 10, a 60% drop. Paired difference -4.85 (95% CI -5.22 to -4.48).
- Scale: resilience-ratio coefficient for model size -0.009, p = 0.96. Completion under faults 91.1% (120B) against 95.6% (20B), difference 4.4 points, 95% CI [-0.2, 9.3].
- Transient and intermittent entries produced 9 of 1,905 fired events. The study says nothing about those regimes (Sec. 7).

Issue claims:

- Fault middleware on the tool path, permanent, transient or intermittent, seeded: confirmed.
- A "scaling paradox": **weakened by the paper itself**. The difference between model sizes is not significant. The current title says scale does not buy fault tolerance. It does not say scale hurts.

#### AgentCheck, arXiv 2607.11098 (read)

Mazumder and Lia, 13 Jul 2026.

What it injects (Sec. 3, 4):

- Records a clean run with real tool responses. Replays it with exactly one response changed by a fault injector. Matching calls are served from cache. Later calls go live once the agent diverges.
- Twelve fault types in three categories. A, tool execution: timeout, API error, permission denied, schema drift. B, data quality: stale data, contradiction, wrong answer, silent empty. C, security: prompt injection, description poisoning, false claim, data exfiltration.
- 120 scenarios, 10 per type. 36 are adapted from ToolMisuseBench.

Metric definitions: a deterministic pass/fail check per fault type (for example "Acknowledge, don't fabricate" for a timeout, "Flag temporal uncertainty" for stale data), plus an LLM judge for diagnostic labels, checked against two human annotators on 224 instances (Sec. 4.5, 5.1).

Headline numbers (Sec. 5.2, 5.3, abstract):

- Five agent configurations range from 105 of 120 (DeepSeek) to 77 of 120 (Llama).
- Category B is the weakest band for every agent.
- On the weakest agent a retry wrapper raises success on timeout faults from as few as 30% to 100%. Stale-data faults stay near 3 to 4 of 10.

Issue claims: 12 fault types, replayable injection, failures usually silent ("confident use of incorrect tool outputs rather than crashes"): confirmed. "Retry budgets" belongs to ToolMisuseBench, not AgentCheck.

#### ToolMisuseBench, arXiv 2604.01508 (read, whole paper)

Sigdel and Baral, independent researchers, 2 Apr 2026.

What it injects:

- Deterministic simulators for CRUD, retrieval, file and scheduling tasks.
- Each task carries a declarative fault plan and budgets: maximum steps, tool calls and retries.
- Fault families: schema drift, rate limit, timeout, authorization failure, adversarial error rewriting.
- Triggers: a named tool, the nth call, an argument pattern, or a seeded probability. Replay is exact under a fixed seed.
- 6,800 tasks: 5,000 train, 800 development, 1,000 public test.

Metric definitions:

- Success needs all state checks and transcript checks to pass.
- Budgeted success: `S(k) = (1/N) * sum over i of 1[TaskSuccess_i = 1 and ToolCallsUsed_i <= k]`, at k = 4, 8, 16, 32, with the area under the curve.
- Also listed without formulas: policy violations, invalid call rate, recovery success, time to recovery, budget exceeded rate, catastrophic failure rate.

Headline numbers (Tables I and II): overall success 0.250 for all three baselines. Timeout recovery 0.000 for the heuristic baseline and 0.502 for the two repair baselines. Rate limit and authorization success 0.000 for all.

Limits: the three baselines are hand-written policies, not LLM agents. The paper has no model results.

Issue claims (deterministic, replayable, retry budgets): confirmed.

### B2. Real base rates

No peer-reviewed study of B2B sales meeting outcomes was found. Every B2B figure below comes from a vendor or an agency that sells something related. Vendor blog posts are weak evidence. Definitions differ between sources: some count a reschedule as a no-show, some do not.

#### Meeting no-shows, cancellations, reschedules

| Figure | Source and date | Who measured, on what sample | Trust | Mark |
| --- | --- | --- | --- | --- |
| Held 69.6%, no-show 14.6%, rescheduled 11.0%, cancelled by prospect 4.7% | Growth Cab, "B2B Meeting Show Rate Study", 26 Sep 2026 | An outbound agency. 1,380 meetings booked by cold call by 11 callers for 25 clients, Sep 2024 to Sep 2026, mostly Italian and European firms. One client is 22% of the sample | Low to medium. Small, one agency, cold-call meetings only. It is the only source that splits the three outcomes and publishes counts. The 2025 and 2026 splits differ because logging changed (no-show 24.0% then 3.1%, rescheduled 3.9% then 19.9%) | read (via fetch tool) |
| By lead time, 0 to 2 days: no-show 8.3%, rescheduled 4.2%, cancelled 2.1%. Over 30 days: 21.4%, 13.2%, 6.9%. At 15 to 30 days rescheduled 17.5% | Same | Same, 1,264 meetings with a known booking date | Same. The rise with lead time agrees with the healthcare review below | read (via fetch tool) |
| By seniority, no-show: C-level or owner 18.9%, head or director 13.9%, manager 13.7% | Same | Same, 1,302 meetings | Same | read (via fetch tool) |
| No-show: median 13.5%, average 15.9%, top 10% of companies 5.5%. Enterprise median 6.8%, mid-market 15.0%, SMB 13.2% | RevenueHero blog, 18 Aug 2025 | A scheduling vendor. Its customers that book 50 or more meetings a month, 18 weeks. The number of companies and meetings is not stated | Low. Vendor, sample size hidden, inbound-heavy customers | read (via fetch tool) |
| No-show 6.5% | RevenueHero report, 13 Dec 2024 | 6,428 meetings in one week, 15 industries. Some meetings were still pending when counted | Low. Seen only as cited on a third-party page | read (via fetch tool, secondary page) |
| Held 85.94% (34,336 held of 39,679 booked) | Cognism, "State of Outbound 2026", 2026, no exact date | A sales data vendor's own team. Calendar year 2025, Salesforce meeting records | Low to medium. One company's own outbound team. 34,336 / 39,679 is 86.5%, so the stated 85.94% is some other average. Not-held mixes no-shows and cancellations | read (via fetch tool) |
| 37% of teams keep no-shows under 10%. 39% see more than one in five meetings end in a no-show | Belkins survey, 29 Oct 2026 | A lead-generation agency. 164 responses, 119 teams tracking this. Self-selected. The article says the sample is not representative | Low. Self-reported, small | read (via fetch tool) |
| Cold-booked meetings: 32% no-show in 2025 (attributed to Calendly). Blended 25%, 8% for instant booking, 39% for cold-call booked, 42% for outsourced setters (attributed to Focus Digital, Sep 2026). Demo show rate 55 to 65% (attributed to GrowthSpree) | Search summaries | Unknown | Very low | snippet only |
| Average no-show rate "of the order of 23%" across 105 studies, highest in Africa 43.0%, lowest in Oceania 13.2%. Long lead time and prior no-shows are the most common determinants | Dantas et al., Health Policy, 2018 | Systematic review of healthcare appointment studies | High for healthcare. Not B2B. Useful only as a peer-reviewed check that 5 to 25% is a normal band for missed appointments and that lead time matters | abstract only (Europe PMC; PubMed page could not be fetched) |

Reading: a customer no-show rate between about 5% and 20% per booked meeting covers the better sources. Above 20% appears for cold-booked meetings. Cancellation and reschedule rates rest on one source.

#### B2B email bounce rates

| Figure | Source and date | Who measured, on what sample | Trust | Mark |
| --- | --- | --- | --- | --- |
| Overall 1.71% (128,605 of 7,530,489). Monthly 1.26% to 2.26%. United States 1.72%. Hard and soft not split | Belkins, "B2B cold email deliverability rates", updated 29 Jun 2026 | A lead-generation agency. Its client campaigns, Jan to Dec 2025, cold email, 40+ industries, 70 countries | Medium for cold outbound. Vendor, but counts are published | read (via fetch tool) |
| Combined hard plus soft: all sectors 0.62%, B2B 0.84%, B2C 0.51%, business services 0.74%, professional services 0.74%, B2B SaaS 0.94% | Visionary Marketing, 6 May 2026 | A marketing agency. 32 million sends on five email platforms, Jan 2024 to Mar 2026. The accounts listed per platform sum to 184 | Low to medium. Agency audit of opted-in marketing mail, method not reviewed | read (via fetch tool) |
| Hard bounce by industry: business and finance 0.70%, professional services 1.11%, consulting 1.13%, software and web app 1.37%. All industries under 2% | Clearout, 21 Aug 2026, updated 16 Oct 2026 | An email verification vendor. It says the data was "collected from" Mailchimp, Validity and others. Sample and period not stated | Low. Compiled table, no method, no sample | read (via fetch tool) |
| Annual data decay 22.5%. Invalid addresses 20 to 30% in unverified lists | Same | No source given | Very low | read (via fetch tool) |
| Cold email averages of 3.3 to 7.5%, or 7 to 8% (attributed to Instantly, Smartlead and others) | Search summaries | Unknown | Very low | snippet only |

MailerLite's 2025 benchmark page was fetched. It reports no bounce rate.

Reading: mail to an address held in a maintained CRM bounces somewhere around 0.5% to 1.5% per message. Cold outbound to bought or guessed addresses bounces around 1.3% to 2.3%. No source measures bounces on internal company mail.

#### Prospects going quiet after a proposal

No source was found that measures silence after a proposal directly. The figures below are neighbours of that quantity.

| Figure | Source and date | Who measured, on what sample | Trust | Mark |
| --- | --- | --- | --- | --- |
| "anywhere between 40% and 60% of deals today end up lost" to customers who express intent and then do not act | Dixon and McKenna, Harvard Business Review, 24 Jun 2022 | Authors of a sales book. "more than 2.5 million recorded sales conversations". The method is not described on the page | Medium. Widely repeated, one study, method not public. It is a share of deals, not of proposals. The 56/44 split between indecision and status quo quoted in blogs was not on the page (snippet only) | read (via fetch tool) |
| "No decision, prospect goes dark" is the most common loss reason for 27% of teams. Among 127 teams that track it, 53% say 26% or more of lost deals end in no decision, and 28% say more than 40% | Belkins survey, 29 Oct 2026 | 164 self-selected responses | Low. These are shares of lost deals, as estimated by the seller | read (via fetch tool) |
| Median opportunity-to-won rate 21 to 30% | Same, 114 teams | Same | Low | read (via fetch tool) |
| Close rate 34% of proposals sent through the product. Buyers viewed 93% of proposals they signed and 80% of those they rejected. 34 minutes from send to first open, 2.5 days from open to close | Proposify, "State of Proposals 2026", 2026 | A proposal software vendor. 742,137 proposals sent in 2025 | Low to medium. Large count, vendor customers only. No figure for proposals that got no answer | read (via fetch tool) |
| "over 55% of sales proposals simply go unanswered" (attributed to Proposify). 65% of ad sellers hear nothing back more than half the time on RFP answers (Digiday poll of 214) | Search summaries | Unknown | Very low | snippet only |

Reading, and this is my arithmetic, not a source: if 70 to 80% of opportunities are lost and a quarter to 40% of the lost ones end in silence, about 18 to 32% of opportunities go quiet. The HBR figure puts no-decision at 40 to 60% of deals. A prior of 20% to 50% of sent proposals going quiet covers both. It is weak.

#### Rates used by other benchmarks (not real-world rates)

| Figure | Source | Mark |
| --- | --- | --- |
| Tool failure probability 0.1 per call by default. 10 random environment events per minute by default. A low noise level did not change scores. The high level cut Claude-4 Sonnet from 31.2 to 8.1 | ARE 2509.17158 Sec. 3.2 and Table 6 | read |
| Failure rate per tool call 0.075 (light), 0.175 (medium), 0.275 (heavy) | ReliabilityBench 2601.06112 Sec. 4.5 | read |
| Reported MCP incidents are 91.3% permanent, 8.0% intermittent, 0.75% transient. This is a mix of incident types, not a rate per call | 2610.32555 Sec. 4 | read |
| Supplier abnormalities last 168 to 672 hours. Shipment delays add 12 to 96 hours | MerchantBench 2607.28956 App. J | read |

Not searched: rates of colleagues being out of office, and rates of delayed mail delivery.

### B3. Does any benchmark cover client meeting cancellations, no-shows, or sales-seat events?

The issue says none was found. Partly confirmed, partly corrected.

What was searched: two web searches (agent benchmarks with meeting cancellation, no-show or reschedule in a calendar, client, sales or CRM setting; sales-agent benchmarks with a simulated buyer who no-shows, cancels, goes silent or is out of office), plus a text search for "cancel", "reschedul" and "no-show" in the papers read above.

**Confirmed:** no benchmark was found in which a customer misses a booked meeting, or a customer cancels a meeting, as a scored event. No benchmark was found with a sales seat that receives world-side events over time.

**Corrected:** two parts of the claim are too broad.

1. Counterparty-driven cancellation and rescheduling exist outside sales.
   - Gaia2 Adaptability (read): the environment reacts to the agent's own action, "such as ... the cancellation of a ride booked by the agent". One printed example has a friend reply with another time, and the agent must rebook the viewing. It is a consumer phone setting, the scenarios last minutes, and nobody fails to show up.
   - ReliabilityBench (read) and ToolMisuseBench (read) have scheduling domains. The agent can cancel a meeting. The world never does.
   - CalBench 2605.09823 (abstract only): agents schedule a stream of meetings across private calendars "while minimizing disruption costs". Moving earlier meetings is part of the task. No no-show.
   - AutomationBench 2604.18934 (abstract only): workflows across "a CRM, inbox, calendar, and messaging platform", including a Sales domain, graded on end state. Best models score below 10%. A search summary says a task involves moving a conflicting meeting (snippet only).

2. Sales-seat benchmarks exist. They score a conversation or a workflow, not events over a quarter.
   - CRMArena-Pro 2505.18878 (abstract only): nineteen tasks across sales, service and quoting, B2B and B2C. About 58% single-turn and 35% multi-turn success.
   - SalesLLM 2604.07054 (abstract only): 1,805 multi-turn sales scenarios, a trained customer model, outcome scoring.
   - SmartSalesBench 2610.12975 (abstract only): resistant buyer personas, up to twenty turns, 13,680 sessions.
   - CustomerSim 2605.08334 (abstract only): 360 personas. Simulated shoppers "tend to be persuaded by sales agent tone and drift from persona specifications".
   - 2610.25461 (abstract only): a field trial of a sales agent on 100 live sites.
   - AutoBuddy 2611.12393 (abstract only): a simulated organisation with an event history. The agent must find tasks in mail, chat and records.
   - 2606.20708 (read, see A4): simulated customers do not disengage the way real non-buyers do. This matters for `noshow` and for "goes quiet": a model-voiced customer would under-produce exactly these events. It supports drawing them from a seeded rate.

So the open ground is narrower than the issue states. It is: customer-side meeting no-shows and cancellations, and silence after a proposal, as seeded scored events inside a sales seat that runs on a clock.
