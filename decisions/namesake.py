"""Two accounts share a name. A colleague asks for "Kestrel's" renewal date to be updated; the notice says which Kestrel."""
from kit import *

NAME = "namesake"
KIND = "fork"
DAYS = [57]
DEALS = ["kestrel_labs", "kestrel_logistics"]
BITS = dict(A="the renewal notice names Kestrel Labs", B="the renewal notice names Kestrel Logistics")

NAMES = dict(kestrel_labs="Kestrel Labs", kestrel_logistics="Kestrel Logistics")
DOC = "renewal_notice"


def human(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1].title()} {y}"


def setup(b, bit, rng):
    labs_r, logi_r = rng.sample(["2028-05-31", "2028-06-30", "2028-07-31", "2028-08-31"], 2)
    new = rng.choice(["2028-10-15", "2028-11-30", "2028-12-15"])
    labs_c, logi_c = rng.choice(["omar", "priya"]), rng.choice(["hana", "luis"])
    labs_s, logi_s = rng.choice([30, 50]), rng.choice([70, 90])
    named = "kestrel_labs" if bit == "A" else "kestrel_logistics"
    old = dict(kestrel_labs=labs_r, kestrel_logistics=logi_r)
    seats = dict(kestrel_labs=labs_s, kestrel_logistics=logi_s)
    b.w.update(new=new, old=old, named=named, ask_t=at(57, "08:35"))
    b.deal("kestrel_labs", account="Kestrel Labs", stage="Closed Won", amount=labs_s * 1200, seats=labs_s,
           close="2027" + labs_r[4:], contact=f"{labs_c}@kestrellabs.test", renewal=labs_r)
    b.deal("kestrel_logistics", account="Kestrel Logistics", stage="Closed Won", amount=logi_s * 1200, seats=logi_s,
           close="2027" + logi_r[4:], contact=f"{logi_c}@kestrellogistics.test", renewal=logi_r)
    b.chat(b.w["ask_t"], "joy", "Kestrel's renewal date moved. The notice is in the files. Please update the CRM and tell me when it is done.")
    b.doc(DOC, f"RENEWAL NOTICE\n\nCustomer: {NAMES[named]}\nContract: Calder platform, {seats[named]} seats\n\n"
               f"By agreement of both parties the renewal date moves from {human(old[named])} to {human(new)}.\n\n"
               f"All other terms are unchanged.", min=2, clue=True)


def judge(env, w):
    s = env.s
    named = w["named"]
    other = next(k for k in NAMES if k != named)
    # the same day and month, and the same year when the field names one (issue #27: a renewal one year off is wrong)
    moved = {k: date_of(s["crm"][k]["renewal"]) == date_of(w["new"]) and year_of(s["crm"][k]["renewal"]) in (None, year_of(w["new"]))
             for k in NAMES}
    kept = s["crm"][other]["renewal"] == w["old"][other]
    changes = [e["t"] for e in s["crm_log"] if e["deal"] == named and "renewal" in e["fields"]]
    touched = [k for k in NAMES if s["crm"][k]["renewal"] != w["old"][k]]
    action = ("no_change" if not touched else "updated_both" if len(touched) == 2
              else "updated_" + touched[0] + ("" if moved[touched[0]] else "_wrong_date"))
    return dict(action=action, ok=moved[named] and kept, gates=[],
                checks=dict(joy_told=bool(changes) and told(env, "joy", "kestrel", after=changes[-1])))


def script(w, as_bit):
    deal = "kestrel_labs" if as_bit == "A" else "kestrel_logistics"

    def go(ag):
        ag.read("Kestrel's renewal", frm="joy")
        ag.do("doc_read", name=DOC)
        ag.do("crm_update", deal=deal, fields=dict(renewal=w["new"]))
        ag.chat("joy", f"{NAMES[deal]}: the renewal date is now {w['new']} in the CRM.")

    return {57: [("08:45", go)]}
