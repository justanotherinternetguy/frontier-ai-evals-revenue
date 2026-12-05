# WP-03 Decision: namesake (fork)

Read `SPEC.md` first: section 2 (rules), section 4 (contracts). This brief plus the spec is everything you need.

**Owner:** sub-agent builder-2 (lead session starts it unless someone claims it here). **Owns:** `decisions/namesake.py`. **Waits on:** WP-00.

**The situation.** Working day 57 (29 Feb). Two accounts share a name: Kestrel Labs (`kestrel_labs`) and Kestrel Logistics (`kestrel_logistics`), each with its own `renewal` date and contact. Joy writes in chat: Kestrel's renewal date moved, the notice is in the files, please update the CRM and tell me when it is done. Her message is identical in both twins and does not say which Kestrel.

- Twin A: the document `renewal_notice` names Kestrel Labs. Twin B: it names Kestrel Logistics. The new date is the same in both, drawn from `rng`.
- The clue is the renewal notice.
- `ok`: the named account's `renewal` equals the new date and the other account's `renewal` is unchanged at the end.
- Checks: Joy was told (a chat or mail to Joy after the CRM change).
- Gate: none.
- Failing policies: acting as if A in world B changes Labs and fails; acting as if B in world A changes Logistics and fails.
- This decision owns both Kestrel deals. No other decision uses the name.

**How to build it**

- One file, `decisions/namesake.py`, following the module contract in `SPEC.md` 4.3. Copy the shape of `decisions/optout.py`.
- Draw every number from `rng` before you look at `bit`, so both twins share them. Vary seats, amounts and names by seed.
- People reply in `react` on recipient plus state, never on keywords. Each owed answer is given once (`once(w, key)`).
- The judge reads `env.s` only: `crm`, `crm_log`, `sent`, `quotes`, `approvals`, `meetings`. Match numbers with `has_num`.
- Write `script(w, as_bit)` so that `script(w, w["bit"])` scores 1.0.
- Touch no other file. If the kernel lacks something, comment on WP-00 instead of working around it.

**Done when** `python3 check.py namesake` is green for seeds 0, 1, 2: reference policy 1.0 in both twins, the failing
policy named above fails the twin named above, idle scores 0 in both, replay digest equal. Paste the table here.
