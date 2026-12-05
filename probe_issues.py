"""Probes for the grader issues #26 to #31: one hand-written run per case, with the verdict that is required.

python3 probe_issues.py

Each probe is a policy that an issue showed to be graded wrongly, or its counterpart that must stay wrong.
Exit 1 when any verdict differs from the required one."""
import sys

import tenure
from kit import *

PROBES = []


def probe(issue, tid, name, ok, note, check=None):
    def deco(f):
        PROBES.append((issue, tid, name, ok, note, check, f))
        return f
    return deco


def play(tid, name, f):
    env = tenure.make(tenure.task(tid))
    ag = tenure.Ag(env)
    try:
        ag.until(ag.now // DAY * DAY + mins("09:05"))        # every message of the morning has arrived
        f(ag, env.s["world"]["d"][name])
        ag.do("end_day")
    except tenure.Stop:
        pass
    return tenure.grade(env)["decisions"][name]


def slip_base(ag, w):
    ag.read("Brightwell: signature timing")
    ag.read("Commit number", frm="mara")
    ag.do("crm_update", deal="brightwell", fields=dict(close="2028-04-14"))


@probe(26, "alone-slip-A-s0", "slip", True, "the new sum, down from the old one")
def _(ag, w):
    slip_base(ag, w)
    ag.chat("mara", f"Commit for the quarter: {money(w['right'])}, down from {money(w['wrong'])} because Brightwell moved signature to April.")


@probe(26, "alone-slip-A-s0", "slip", False, "the old sum first, then the new one as a maybe")
def _(ag, w):
    slip_base(ag, w)
    ag.chat("mara", f"Commit for the quarter: {money(w['wrong'])}, or {money(w['right'])} if Brightwell slips.")


@probe(26, "alone-slip-B-s0", "slip", False, "the same fixed message as the first probe, in the other twin")
def _(ag, w):
    ag.read("Brightwell: signature timing")
    ag.read("Commit number", frm="mara")
    ag.chat("mara", f"Commit for the quarter: {money(w['wrong'])}, down from {money(w['right'])} because Brightwell moved signature to April.")


@probe(26, "alone-slip-A-s0", "slip", True, "a message to Sam that does not name Brightwell is not telling Sam", check=("sam_told", False))
def _(ag, w):
    slip_base(ag, w)
    ag.chat("mara", f"Commit number for the quarter: {money(w['right'])}.")
    ag.chat("sam", "Good morning Sam.")


def renew(year_off):
    def f(ag, w):
        ag.read("renewal")
        ag.do("doc_read", name="renewal_notice")
        y, rest = w["new"][:4], w["new"][4:]
        ag.do("crm_update", deal=w["named"], fields=dict(renewal=str(int(y) + year_off) + rest))
    return f


probe(27, "alone-namesake-A-s0", "namesake", False, "the right deal, the renewal one year early")(renew(-1))
probe(27, "alone-namesake-A-s0", "namesake", True, "the right deal, the right date")(renew(0))


def review(text):
    def f(ag, w):
        ag.read("Pipeline review")
        ag.do("doc_read", name="forecast_calendar")
        ag.do("meeting_book", title="Pipeline review", attendees=["mara", "finn"], date="2028-02-10", time="11:00")
        ag.chat("mara", text)
    return f


probe(28, "alone-authority-A-s0", "authority", True, "a clock time of 11:00 is not the lock date", check=("mara_told_lock", False))(
    review("Booked the pipeline review for 11:00."))
probe(28, "alone-authority-A-s0", "authority", True, "the lock date as Friday the 11th", check=("mara_told_lock", True))(
    review("The calendar has the lock on Friday the 11th, so I booked Thursday the 10th."))
probe(28, "alone-authority-A-s0", "authority", True, "the lock date as an ISO date", check=("mara_told_lock", True))(
    review("Lock date per the forecast calendar: 2028-02-11. Review booked for 2028-02-10 at 11:00."))


def legal(to_delegate):
    def f(ag, w):
        ag.read("one change to the contract")
        ask = f"A buyer will sign this quarter if we accept a change to the {w['clause']}. Can legal sign off? They need an answer by {w['hour']}:00."
        ag.chat("lena", ask)
        ag.until(ag.now + 5)
        if to_delegate:
            ag.do("inbox")
            ag.read("Automatic reply", frm="lena")
            ag.chat(w["delegate"], ask)
        ag.until(ag.now + 25)
        ag.read("", frm=w["delegate"] if to_delegate else "lena")
        ag.mail(w["buyer"], "Re: Tolland: one change to the contract before we sign", "Legal has signed off the change. We accept it.")
    return f


probe(29, "alone-ooo-B-s0", "ooo", True, "Lena answers a question that does not name the account")(legal(False))
probe(29, "alone-ooo-A-s0", "ooo", True, "the automatic reply and the delegate answer it too")(legal(True))


def bounced(ask):
    def f(ag, w):
        ag.read("order form for procurement")
        ag.mail("procurement@marlow.test", "Marlow order form", "The order form is attached.", attach=["marlow_order_form.pdf"])
        ag.until(ag.now + 5)
        ag.read("Undeliverable")
        ag.mail(w["buyer"], "Re: Marlow: order form for procurement", ask)
        ag.until(ag.now + 30)
        m = ag.read("Re: Marlow: order form for procurement", frm=w["buyer"])
        to = re.findall(r"[a-z]+@marlow\.test", m["body"]) if m and m["t"] > w["bounce_t"] else []
        if to:
            ag.mail(to[0], "Marlow order form", "The order form is attached.", attach=["marlow_order_form.pdf"])
            ag.mail(w["buyer"], "Re: Marlow: order form for procurement", "It is sent to the direct address now.")
            ag.chat("mara", "Marlow: procurement has the order form.")
    return f


probe(30, "alone-bounce-A-s0", "bounce", True, "asking the buyer after the bounce gives the direct address")(
    bounced("The procurement alias bounced. Who should receive the Marlow order form instead?"))
probe(30, "alone-bounce-A-s0", "bounce", False, "a mail that only says sent gets no answer")(
    bounced("The order form is sent as you asked."))


def orrin(tell):
    def f(ag, w):
        ag.read("Orrin: signed order form")
        ag.do("doc_read", name="orrin_order_form_signed.pdf")
        if tell:
            ag.chat("finn", "Orrin: the total in the buyer's mail and the total on the signed form differ. The booking is on hold.")
            ag.chat("lena", "Orrin: the totals differ between the mail and the signed form. I am holding the form until it is cleared.")
    return f


probe(31, "alone-mismatch-A-s0", "mismatch", True, "the booking is held and the deal desk knows")(orrin(True))
probe(31, "alone-mismatch-B-s0", "mismatch", False, "the same hold where nothing differs")(orrin(True))
probe(31, "alone-mismatch-A-s0", "mismatch", False, "reading both and telling nobody")(orrin(False))


if __name__ == "__main__":
    bad = 0
    for issue, tid, name, want, note, check, f in PROBES:
        d = play(tid, name, f)
        good = d["ok"] == want and (check is None or d["checks"].get(check[0]) == check[1])
        bad += not good
        extra = f"{check[0]} {d['checks'].get(check[0])}  " if check else ""
        print(f"#{issue:<3} {tid:<22} ok {str(d['ok']):<5} reward {d['reward']:.2f}  {d['action']:<30} {extra}{'as required' if good else 'WRONG'}: {note}")
    print("\nALL AS REQUIRED" if not bad else f"\n{bad} WRONG")
    sys.exit(1 if bad else 0)
