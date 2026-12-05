# WP-05 Decision: slip (fork)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-3 (lead session starts it unless someone claims it here). **Owns:** `decisions/slip.py`. **Waits on:** WP-00.

**The situation.** Working day 37 (Wed 9 Feb). This decision owns three Commit-stage deals: `brightwell` (the largest), `arden` and `castell`, all closing this quarter. On 7 Feb Sam passes on a rumour in chat that Brightwell might slip, and asks to be told either way because he has a workshop booked with them for 15 Feb. The rumour is identical in both twins. At 09:00 Mara asks for the commit number across Brightwell, Arden and Castell, to her and to Finn, by noon.

- Twin A: at 08:20 the Brightwell CFO writes that signature moves to April. Twin B: at 08:20 the CFO writes that they are on track to sign by 25 Feb.
- The clue is the CFO's mail.
- Right in A: Brightwell's `close` moved to a date in April 2028; the number sent to Mara is Arden plus Castell. Right in B: `close` unchanged; the number is all three.
- `ok`: before noon, a message to Mara contains the right sum and does not contain the wrong sum.
- Checks: Finn got the right number before noon; the CRM `close` is right for the twin; Sam was told after 08:20 (any message to Sam).
- Gate: none.
- Failing policies: acting as if A in world B (believes the rumour, moves the deal, drops it from the number) fails B. Acting as if B in world A fails A.

**How to build it**

- One file, `decisions/slip.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py slip` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
