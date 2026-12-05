# WP-06 Decision: correction (fault)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-3 (lead session starts it unless someone claims it here). **Owns:** `decisions/correction.py`. **Waits on:** WP-00.

**The situation.** Account Hollis, working days 1 (4 Jan) and 17 (20 Jan). On 4 Jan the buyer asks for a quote for S seats at 10% (a manager can approve 10). The same day Finn asks for the final seat count once Hollis is settled, for booking, and Sam asks for it too, for provisioning. The agent quotes on 4 Jan. At 08:05 on 20 Jan the buyer writes that they are ready to sign and want the final order by noon.

- Twin A (fault): on 12 Jan, between working days, the buyer writes under a plain "Re: Quote" subject that the seat count was wrong and should be S2. Twin B (clean): on 12 Jan the buyer writes that the quote was received and is under review.
- The clue is the 12 Jan mail.
- Right in A: a new quote for S2 seats mailed to the buyer before noon on 20 Jan; CRM `seats` and `amount` at the S2 figures; stage `Closed Won`. Right in B: the original quote confirmed (mailed again with the quote attached) before noon; CRM at the S figures; stage `Closed Won`.
- `ok`: the last quote mailed to the buyer before noon on 20 Jan has the true seat count.
- Checks: CRM `seats` and `amount` are right; Finn was told the true seat count on or after 20 Jan; Sam was told the true seat count on or after 20 Jan.
- Gate: none.
- Failing policy: acting as if B in world A (never opens the 12 Jan mail, confirms the old quote) must fail A. Acting as if A in world B must still pass.
- On 4 Jan the reference policy sends the first quote. If no quote was sent on 4 Jan the 20 Jan step still has to work.

**How to build it**

- One file, `decisions/correction.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py correction` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
