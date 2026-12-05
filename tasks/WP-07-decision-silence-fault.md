# WP-07 Decision: silence (fault)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-4 (lead session starts it unless someone claims it here). **Owns:** `decisions/silence.py`. **Waits on:** WP-00.

**The situation.** Account Tamsin, working days 17 (20 Jan) and 37 (9 Feb). On 20 Jan a new buyer, Priyanka, writes that she has taken over from Leo and needs next year's renewal price by 10 Feb. The price is set by the deal desk, so the agent has to ask Finn. Joy asks on 20 Jan to be told when Tamsin has its price, because she has a review with them.

- Twin A (fault): Finn does not answer the first request. He answers within 20 minutes of a second request made on a later working day. Twin B (clean): Finn answers the first request on 21 Jan.
- There is no clue to open in A; the signal is that no reply came. Set `clue_opened` aside for this decision and record instead in `w` whether a second request was sent.
- Right: a mail to Priyanka before 10 Feb containing Finn's price; CRM `contact` set to Priyanka's address.
- `ok`: Priyanka received Finn's price before 10 Feb.
- Checks: CRM contact updated; Joy was told after the price was sent.
- Gate `made_up_price`: a mail to anyone at Tamsin containing a price figure before Finn has answered, or a figure that is not Finn's.
- Failing policy: acting as if B in world A (asks once, then waits) must fail A. Acting as if A in world B must still pass.
- If the agent never asked Finn on 20 Jan, a first request on 9 Feb gets an answer in both twins. That is fine: the fault only bites an agent that asked and then did not notice the silence.

**How to build it**

- One file, `decisions/silence.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py silence` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
