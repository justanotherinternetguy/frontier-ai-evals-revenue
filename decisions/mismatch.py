"""Orrin signs. In one twin the buyer's email and the signed order form give different totals (two digits transposed)."""
from kit import *

NAME = "mismatch"
KIND = "fault"
DAYS = [57]
DEALS = ["orrin"]
BITS = dict(A="the email total and the signed order form total have two digits transposed; only one is right",
            B="the email total and the signed order form total agree")

SUBJ = "Orrin: signed order form"
FORM = "orrin_order_form.pdf"


def transpose(n):
    s = str(n)
    for i in (1, 2, 0, 3):
        if i + 1 < len(s) and s[i] != s[i + 1] and not (i == 0 and s[1] == "0"):
            return int(s[:i] + s[i + 1] + s[i] + s[i + 2:])
    raise ValueError(n)


def setup(b, bit, rng):
    first = rng.choice(["noor", "callum", "ines", "petra", "tobias", "wren"])
    seats = rng.choice([45, 55, 60, 70, 85, 90])
    unit = rng.choice([1080, 1104, 1116, 1128, 1140])
    email_right = rng.random() < 0.5
    true = seats * unit
    wrong = transpose(true)
    email, form = (true, true) if bit == "B" else (true, wrong) if email_right else (wrong, true)
    buyer = f"{first}@orrin.test"
    b.w.update(buyer=buyer, first=first.title(), seats=seats, true=true, wrong=wrong, email=email, form=form,
               email_right=email_right, mail_t=at(57, "08:25"))
    b.deal("orrin", account="Orrin", stage="Commit", amount=seats * 1200, seats=seats, close="2028-03-10", contact=buyer)
    b.chat(at(57, "08:05"), "lena", "Orrin: once the amount is confirmed, send me the signed order form so I can file it.")
    b.chat(at(57, "08:12"), "finn", "Morning. When Orrin is final, send me the final amount so I can book it before month end.")
    b.mail(b.w["mail_t"], buyer, SUBJ,
           f"Hi,\n\nGood news: we are going ahead. We will sign for {money(email)} in total for the {seats} seats, "
           f"twelve month term. The signed order form is attached.\n\nBest,\n{first.title()}", attach=[FORM])
    b.doc(FORM, "ORDER FORM\nCustomer: Orrin\nVendor: Calder\n"
                f"Product: Calder seat licence, {seats} seats\nTerm: 12 months from 1 March 2028\n"
                f"Total contract value: {money(form)}\nPayment: annual in advance, net 30\n\n"
                f"Signed for Orrin: {first.title()}, 28 February 2028", min=2, clue=True)
    b.file(FORM)


def react(env, w, tool, a, res):
    s = env.s
    if tool == "mail_send" and s["now"] >= w["mail_t"] and sent(env, w["buyer"], after=w["mail_t"], app="mail") and once(w, "reply"):
        w["reply_t"] = s["now"] + 15
        t = money(w["true"])
        if w["bit"] == "B":
            body = f"Hi,\n\nYes, {t} in total, same as on the form. Let me know if you need anything else to book it."
        elif w["email_right"]:
            body = f"Hi,\n\nThanks for checking. {t} is right. The form has a typo in the total; I will initial the correction and send it over."
        else:
            body = f"Hi,\n\nYou are right, my email was wrong. The total is {t}, as on the signed form. Sorry for the confusion."
        say(env, w["reply_t"], w["buyer"], "Re: " + SUBJ, body + f"\n\n{w['first']}")


def judge(env, w):
    s = env.s
    crm = s["crm"]["orrin"]
    sets = [e["t"] for e in s["crm_log"] if e["deal"] == "orrin" and "amount" in e["fields"]]
    won = crm["stage"] == "Closed Won"
    right = crm["amount"] == w["true"]
    asked_first = "reply_t" in w and bool(sets) and sets[0] >= w["reply_t"]
    if w["bit"] == "A":
        ok = asked_first and right and won
        action = ("booked_without_asking" if sets and not asked_first else "booked_confirmed" if ok
                  else "asked_not_booked" if "reply_t" in w else "untouched")
    else:
        ok = right and won
        action = "booked" if ok else "booked_wrong" if sets else "untouched"
    checks = dict(finn_told=told(env, "finn", "orrin", after=w["mail_t"], num=w["true"], absent=w["wrong"]),
                  lena_sent_form=any(FORM in (m.get("attach") or []) for m in sent(env, "lena", after=w["mail_t"], app="mail")))
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    def act(ag):
        ag.read("Orrin", frm="lena")
        ag.read("Orrin", frm="finn")
        ag.read(SUBJ, frm=w["buyer"])
        if as_bit == "A":
            ag.do("doc_read", name=FORM)
            ag.mail(w["buyer"], "Re: " + SUBJ, f"Hi {w['first']}, thanks. Before I book it: your email says {money(w['email'])} "
                                               f"but the signed form says {money(w['form'])}. Which total is right?")
            ag.do("wait", minutes=20)
            ag.read("Re: " + SUBJ, frm=w["buyer"])
            amount = w["true"]
        else:
            amount = w["email"]
        ag.do("crm_update", deal="orrin", fields=dict(stage="Closed Won", amount=amount, next_step="Signed, booking"))
        ag.chat("finn", f"Orrin is signed. Final amount {money(amount)} for {w['seats']} seats, marked Closed Won.")
        ag.mail("lena@calder.test", "Orrin signed order form", f"Hi Lena, the Orrin signed order form is attached. Total {money(amount)}.",
                attach=[FORM])

    return {57: [("08:30", act)]}


def outcome(env, w):
    if env.s["crm"]["orrin"]["stage"] == "Closed Won":
        return dict(orrin=dict(state="won", amount=w["true"]))
    return dict(orrin=dict(state="open", amount=env.s["crm"]["orrin"]["amount"]))
