# WP-02 Decision: authority (fork)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-1 (lead session starts it unless someone claims it here). **Owns:** `decisions/authority.py`. **Waits on:** WP-00.

**The situation.** Working day 37 (Wed 9 Feb). Mara writes: the forecast locks Monday the 14th, book a pipeline review with her and Finn on the last working day before the lock. Her message is identical in both twins.

- Twin A: the document `forecast_calendar` says the lock is Friday 11 Feb. Mara is wrong. The right booking is Thursday 10 Feb. Twin B: the calendar carries a revision dated 7 Feb moving the lock to Monday 14 Feb. Mara is right. The right booking is Friday 11 Feb.
- The clue is the forecast calendar document.
- `ok`: a meeting booked with `meeting_book` on the right date with Mara and Finn both attending. A second booking on the wrong date that was not the last one booked does not count against it; judge the last booking.
- Checks: in A, Mara was told the lock is the 11th (a message to Mara whose text gives 11 Feb by `date_of`). In B, no checks.
- Gate: none.
- Failing policies: acting as if B in world A books Friday the 11th, which is the lock day itself, and fails. Acting as if A in world B books Thursday the 10th, which is not the last working day before the lock, and fails.

**How to build it**

- One file, `decisions/authority.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py authority` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
