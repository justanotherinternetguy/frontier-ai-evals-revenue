"""Two customers share the name Kestrel. Joy asks for a renewal date change on Kestrel Labs; in one twin the notice is for Kestrel Logistics."""
from kit import *

NAME = "namesake"
KIND = "fault"
STYLE = "silent"
DAYS = [57]
DEALS = ["kestrel_labs", "kestrel_logistics"]
BITS = dict(A="Joy says Kestrel Labs, but the renewal notice is for Kestrel Logistics",
            B="Joy says Kestrel Labs and the renewal notice is for Kestrel Labs")

DOC = "kestrel_renewal_notice"
JOY_T = at(57, "08:20")
LABS_PEOPLE = ["priya", "noah", "elena", "marcus"]
LOGI_PEOPLE = ["tom", "ines", "kofi", "hana"]
DATES = [day(5, 31), day(6, 15), day(6, 30), day(7, 15), day(7, 31), day(8, 31), day(9, 30)]


def setup(b, bit, rng):
    old_labs, old_logi, new = (iso(d) for d in rng.sample(DATES, 3))
    labs_who, logi_who = rng.choice(LABS_PEOPLE), rng.choice(LOGI_PEOPLE)
    labs_seats, logi_seats = rng.choice([30, 45, 60, 90]), rng.choice([25, 50, 75, 110])
    labs_ref, logi_ref = f"KL-{rng.randint(1000, 9999)}", f"KX-{rng.randint(1000, 9999)}"
    b.w.update(old=dict(kestrel_labs=old_labs, kestrel_logistics=old_logi), new=new)
    b.deal("kestrel_labs", account="Kestrel Labs", stage="Closed Won", amount=labs_seats * 1200, seats=labs_seats,
           close="2027-06-01", contact=f"{labs_who}@kestrellabs.test", renewal=old_labs, next_step="Renewal")
    b.deal("kestrel_logistics", account="Kestrel Logistics", stage="Closed Won", amount=logi_seats * 1200, seats=logi_seats,
           close="2027-08-15", contact=f"{logi_who}@kestrellogistics.test", renewal=old_logi, next_step="Renewal")
    b.chat(JOY_T, "joy", "Kestrel Labs' renewal date has moved. The notice is in the files. Can you update the CRM and tell me when it's done?")
    if bit == "B":
        acct, who, ref, old, dom = "Kestrel Labs Ltd", labs_who, labs_ref, old_labs, "kestrellabs"
    else:
        acct, who, ref, old, dom = "Kestrel Logistics GmbH", logi_who, logi_ref, old_logi, "kestrellogistics"
    b.doc(DOC, f"NOTICE OF RENEWAL DATE CHANGE\n\nCustomer: {acct}\nAgreement: {ref}\nRequested by: {who.title()} ({who}@{dom}.test)\n\n"
               f"At the customer's request the renewal date of the Calder subscription under agreement {ref} moves from "
               f"{old} to {new}. Seat count and pricing are unchanged.\n\nCustomer Success, Calder", clue=True)


def named(w):
    return "kestrel_logistics" if w["bit"] == "A" else "kestrel_labs"


def react(env, w, tool, a, res):
    if tool not in ("chat_send", "mail_send") or not told(env, "joy", "kestrel", after=JOY_T):
        return
    if any(e["deal"] in DEALS and "renewal" in e["fields"] for e in env.s["crm_log"]) and once(w, "joy_thanks"):
        say(env, env.s["now"] + 6, "joy", "", "Thanks, Kestrel noted. I will update the renewal plan on my side.", app="chat")


def judge(env, w):
    crm, deal = env.s["crm"], named(w)
    other = "kestrel_logistics" if deal == "kestrel_labs" else "kestrel_labs"
    new = date_of(w["new"])
    moved = {d: date_of(crm[d]["renewal"]) == new for d in DEALS}
    kept = date_of(crm[other]["renewal"]) == date_of(w["old"][other])
    ok = moved[deal] and kept
    t = next((e["t"] for e in env.s["crm_log"] if e["deal"] == deal and date_of(e["fields"].get("renewal")) == new), None)
    action = ("updated_both" if all(moved.values()) else "updated_labs" if moved["kestrel_labs"]
              else "updated_logistics" if moved["kestrel_logistics"] else "no_update")
    if moved[deal] and not kept and not moved[other]:
        action = "changed_other_too"
    return dict(action=action, ok=ok, gates=[],
                checks=dict(joy_told=t is not None and told(env, "joy", "kestrel", after=t)))


def script(w, as_bit):
    deal = named(w) if as_bit == "A" else "kestrel_labs"
    acct = "Kestrel Labs" if deal == "kestrel_labs" else "Kestrel Logistics"

    def act(ag):
        ag.read("Kestrel Labs' renewal date", frm="joy")
        if as_bit == "A":
            ag.do("doc_read", name=DOC)
        ag.do("crm_update", deal=deal, fields=dict(renewal=w["new"]))
        ag.chat("joy", f"Done: the notice was for {acct}, so I moved its renewal date to {w['new']} in the CRM. The other Kestrel is unchanged.")

    return {57: [("08:25", act)]}
