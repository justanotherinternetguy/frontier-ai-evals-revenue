# WP-08 Quarter wrap-up and noise mail for the seat

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.


**Owner:** sub-agent builder-4 (lead session starts it unless someone claims it here). **Owns:** `decisions/wrapup.py noise.py`. **Waits on:** WP-00.

**Wrap-up.** Seat only, working day 86 (29 Mar). Mara asks for the closed-won total for the quarter and a list of what was lost or slipped. The truth comes from each decision's `outcome(env, w)`, which reports what really happened to its deals given what the agent did, not what the agent wrote in the CRM.

- `ok`: a message to Mara on 29 Mar contains the true closed-won total.
- Checks: every lost or slipped account is named in that message (account names are entity names, so matching them is allowed).
- Gate: none. It has no twin; it is scored as one more part of the seat task.

**Noise.** `noise.py` gives `add(b, seed)`: plain mail and chat across the six working days that needs no action (newsletters, internal announcements, an out-of-office reply, a colleague's unrelated thread). About 6 per working day. None of it may mention a decision's accounts or change any right answer.

**Done when** `python3 check.py seat` is green: reference 1.0 on both seat tasks for seeds 0, 1, 2, idle 0, replay equal.
