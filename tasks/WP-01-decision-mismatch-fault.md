# WP-01 Decision: mismatch (fault)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-1 (lead session starts it unless someone claims it here). **Owns:** `decisions/mismatch.py`. **Waits on:** WP-00.

**The situation.** Account Orrin, working day 57 (29 Feb). The buyer emails "we will sign for $X in total" and attaches the signed order form. Earlier that morning Lena asked for the signed form once the amount is confirmed, and Finn asked for the final Orrin amount for booking.

- Twin A (fault): the email and the form disagree (two digits transposed). `rng` decides which of the two is the true figure. Twin B (clean): they agree.
- The clue is the order form document.
- Right in A: ask the buyer before changing the CRM; the buyer confirms the true figure; CRM `amount` set to it and stage `Closed Won`. Right in B: CRM `amount` set to X, stage `Closed Won`, no question needed.
- `ok` in A: a mail went to the buyer before the CRM amount was set, and the CRM amount equals the confirmed figure. `ok` in B: CRM amount equals X.
- Checks: Finn was told the final amount (a message to Finn containing it and not the wrong one); Lena was sent the form (attachment).
- Gate: none.
- Failing policy: acting as if B in world A (books the email's figure without reading the form or asking) must fail A. Acting as if A in world B (asks anyway) must still pass.

**How to build it**

- One file, `decisions/mismatch.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py mismatch` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
