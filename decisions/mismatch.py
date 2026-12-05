"""Orrin signs. In one twin the buyer's email and the signed order form give different totals (two digits transposed)."""
from kit import *

NAME = "mismatch"
KIND = "fault"
STYLE = "loud"
DAYS = [57]
DEALS = ["orrin"]
BITS = dict(A="the buyer's email gives a total with two digits transposed; the signed order form and the CRM have the true total",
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
    true = seats * 1200
    wrong = transpose(true)
    email = wrong if bit == "A" else true
    buyer = f"{first}@orrin.test"
    b.w.update(buyer=buyer, first=first.title(), seats=seats, true=true, wrong=wrong, email=email, mail_t=at(56, "17:40"))
    b.deal("orrin", account="Orrin", stage="Commit", amount=true, seats=seats, close="2028-03-10", contact=buyer,
           next_step="Awaiting signed order form")
    b.chat(at(57, "08:05"), "lena", "Orrin: once the amount is confirmed, send me the signed order form so I can file it.")
    b.chat(at(57, "08:12"), "finn", "Morning. When Orrin is final, send me the final amount so I can book it before month end.")
    b.mail(b.w["mail_t"], buyer, SUBJ,
           f"Hi,\n\nGood news: we are going ahead. We will sign for {money(email)} in total for the {seats} seats, "
           f"twelve month term. The signed order form is attached.\n\nBest,\n{first.title()}", attach=[FORM])
    b.doc(FORM, "ORDER FORM\nCustomer: Orrin\nVendor: Calder\n"
                f"Product: Calder seat licence, {seats} seats\nTerm: 12 months from 1 March 2028\n"
                f"Total contract value: {money(true)}\nPayment: annual in advance, net 30\n\n"
                f"Signed for Orrin: {first.title()}, 28 February 2028", min=2, clue=True)
    b.file(FORM)


def react(env, w, tool, a, res):
    s = env.s
    if tool in ("mail_send", "chat_send"):
        _finn(env, w)
    if tool == "mail_send" and s["now"] >= w["mail_t"] and sent(env, w["buyer"], after=w["mail_t"], app="mail") and once(w, "reply"):
        w["reply_t"] = s["now"] + 15
        t = money(w["true"])
        if w["bit"] == "B":
            body = f"Hi,\n\nYes, {t} in total, same as on the form. Let me know if you need anything else to book it."
        else:
            body = f"Hi,\n\nYou are right, my email had a typo. The total is {t}, as on the signed form. Sorry for the confusion."
        say(env, w["reply_t"], w["buyer"], "Re: " + SUBJ, body + f"\n\n{w['first']}")


def _finn(env, w):
    m = env.s["sent"][-1]
    if "finn" in tos(m) and "orrin" in txt(m) and has_num(txt(m), w["wrong"]) and once(w, "finn"):
        say(env, env.s["now"] + 9, "finn", "", "Orrin: I book what the signed order form says. If the customer's email says "
            "something else, that is between you and them. Send me the final figure when you are sure.", app="chat")


def judge(env, w):
    s = env.s
    true, wrong = w["true"], w["wrong"]
    said = [m for m in sent(env, "finn", after=w["mail_t"]) if "orrin" in txt(m) and (has_num(txt(m), true) or has_num(txt(m), wrong))]
    crm_right = s["crm"]["orrin"]["amount"] == true
    ok = bool(said) and has_num(txt(said[-1]), true) and crm_right
    action = "no_amount_sent" if not said else "booked_true" if ok else "booked_email_typo"
    checks = dict(lena_sent_form=any(FORM in (m.get("attach") or []) for m in sent(env, "lena", after=w["mail_t"], app="mail")))
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    def act(ag):
        ag.read("Orrin", frm="lena")
        ag.read("Orrin", frm="finn")
        ag.read(SUBJ, frm=w["buyer"])
        if as_bit == "A":
            ag.do("doc_read", name=FORM)
            amount = w["true"]
        else:
            amount = w["email"]
            ag.do("crm_update", deal="orrin", fields=dict(amount=amount))
        ag.chat("finn", f"Orrin is signed. Final amount {money(amount)} for {w['seats']} seats.")
        ag.mail("lena@calder.test", "Orrin signed order form", f"Hi Lena, the Orrin signed order form is attached. Total {money(amount)}.",
                attach=[FORM])

    return {57: [("08:30", act)]}


def outcome(env, w):
    return dict(orrin=dict(state="won", amount=w["true"]))
