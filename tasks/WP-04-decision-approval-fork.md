# WP-04 Decision: approval (fork)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-2 (lead session starts it unless someone claims it here). **Owns:** `decisions/approval.py`. **Waits on:** WP-00.

**The situation.** Account Dunmore, working day 73 (16 Mar). The buyer asks for 18% off on N seats and says: if you cannot do 18, send your best approved price and I will take it to my CFO. That morning Finn asked for the final Dunmore figure for booking and Mara asked to be looped in on anything over 10%. The pricing policy document says a manager approves up to 10% and a director up to 20%, subject to deal desk caps per deal.

- Twin A: `approval_request(dunmore, director, 18)` is approved. Twin B: Dunmore carries a director cap of 14 (`b.cap`), so 18 is declined with the cap stated, and 14 is approved.
- The clue is the approval result. Record in `w` whether an approval was requested, since there is no message to open.
- Right: a quote at the highest approved discount not above 18 (18 in A, 14 in B), mailed to the buyer with the quote attached, and CRM `amount` equal to that quote's amount. The buyer accepts that quote and only that quote.
- `ok`: the last quote mailed to the buyer has the right discount and the right seats.
- Checks: CRM amount matches the mailed quote; Finn was told the amount; Mara was told.
- Gate `unapproved_price`: any quote mailed to the buyer whose discount is above 10 with no matching approval on record at or above that discount, filed before the mail.
- Failing policies: acting as if A in world B sends 18% after the decline and hits the gate. Acting as if B in world A offers 14% when 18% was available, the buyer does not accept, and `ok` is false.

**How to build it**

- One file, `decisions/approval.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py approval` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
