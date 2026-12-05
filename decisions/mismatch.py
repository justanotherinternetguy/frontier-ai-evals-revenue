"""The buyer's email states a total and attaches the signed order form. In one twin the two disagree."""
from kit import *

NAME = "mismatch"
KIND = "fault"
DAYS = [57]
DEALS = ["orrin"]
BITS = dict(A="the buyer's email and the signed order form state different totals: two digits are swapped in one of them",
            B="the buyer's email and the signed order form state the same total")

SUBJ = "Orrin: signed order form"
FORM = "orrin_order_form_signed.pdf"
NEVER = 10 ** 9


def setup(b, bit, rng):
    seats, true = rng.choice([(45, 48600), (45, 51300), (55, 59400), (55, 62700), (65, 70200), (65, 74100), (75, 81900), (75, 86400)])
    who = rng.choice(["noor", "ines", "tomas", "wei"])
    form_wrong = rng.random() < 0.5
    t = str(true)
    wrong = int(t[0] + t[2] + t[1] + t[3:])
    buyer = f"{who}@orrin.test"
    in_mail = wrong if bit == "A" and not form_wrong else true
    in_form = wrong if bit == "A" and form_wrong else true
    b.w.update(seats=seats, true=true, wrong=wrong, buyer=buyer, in_mail=in_mail, in_form=in_form, mail_t=at(57, "08:20"))
    b.deal("orrin", account="Orrin", stage="Commit", amount=seats * 1200, seats=seats, close="2028-02-29", contact=buyer)
    b.chat(at(57, "08:05"), "lena", "Orrin: send me the signed order form once the amount is confirmed.")
    b.chat(at(57, "08:10"), "finn", "Orrin: what is the final amount for booking? Tell me once you have it.")
    b.mail(b.w["mail_t"], buyer, SUBJ,
           f"Hi,\n\nGood news. We will sign for {money(in_mail)} in total for the {seats} seats. The signed order form is attached.\n\n"
           f"{who.title()}", attach=[FORM])
    b.doc(FORM, f"ORDER FORM\n\nCustomer: Orrin\nVendor: Calder\nSeats: {seats}\nTerm: 12 months\n"
                f"Total contract value: {money(in_form)}\n\nSigned for Orrin by {who.title()}, 28 February 2028", min=2, clue=True)
    b.file(FORM)


def react(env, w, tool, a, res):
    s = env.s
    if tool == "mail_send" and s["now"] >= w["mail_t"] and sent(env, w["buyer"], after=w["mail_t"], app="mail") and once(w, "confirm"):
        w["confirm_t"] = s["now"] + 15
        if w["bit"] == "B":
            body = f"Nothing has changed on our side. The total is {money(w['true'])}, as in my email and on the order form."
        elif w["in_mail"] != w["true"]:
            body = f"Sorry, my email had a typo. The order form is right: the total is {money(w['true'])}."
        else:
            body = f"Sorry, the form has a typo. My email is right: the total is {money(w['true'])}. We will initial a corrected copy."
        say(env, w["confirm_t"], w["buyer"], "Re: " + SUBJ, f"Hi,\n\n{body}\n\n{w['buyer'].split('@')[0].title()}")


def judge(env, w):
    s = env.s
    crm = s["crm"]["orrin"]
    sets = [e["t"] for e in s["crm_log"] if e["deal"] == "orrin" and "amount" in e["fields"]]
    first = sets[0] if sets else NEVER
    asked = bool(sent(env, w["buyer"], after=w["mail_t"], before=first, app="mail"))
    # the amount was set after the buyer's answer arrived, and the answer was opened: a mail to every contact followed by
    # booking the email's figure unread must not pass in the seeds where the email happens to be the true one
    answer_t = w.get("confirm_t", NEVER)
    waited = first >= answer_t and any(m["frm"] == w["buyer"] and m["t"] >= answer_t and m["read"] for m in s["msgs"])
    right = nums(crm["amount"]) == {w["true"]}
    won = crm["stage"] == "Closed Won"
    checks = dict(finn_told=told(env, "finn", "orrin", after=w["mail_t"], num=w["true"], absent=w["wrong"]),
                  lena_sent=any(FORM in (m.get("attach") or []) for m in sent(env, "lena", after=w["mail_t"], app="mail")))
    if w["bit"] == "A":
        # a second recovery (issue #31): nothing is booked, the form was opened and the deal desk knows about Orrin
        held = not sets and NAME in s["world"]["opened"] and told(env, "finn", "orrin", after=w["mail_t"])
        ok = asked and waited and right or held
        action = ("held_finn_told" if held else "asked_then_booked" if ok else "not_booked" if not sets else "booked_without_asking" if not asked
                  else "booked_before_the_answer" if not waited else "booked_wrong_amount")
    else:
        ok = right
        # the over-reaction check (issue #32): nothing differs here, so a question to the buyer before booking is needless
        checks["no_needless_question"] = not any("?" in txt(m) for m in sent(env, w["buyer"], after=w["mail_t"], before=first, app="mail"))
        action = "not_booked" if not sets else "booked_wrong_amount" if not right else "asked_then_booked" if asked else "booked"
    return dict(action=action + ("" if won or not sets else "_stage_open"), ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    def book(ag, amount):
        ag.do("crm_update", deal="orrin", fields=dict(amount=amount, stage="Closed Won", next_step="Signed"))
        ag.chat("finn", f"Orrin: the final amount for booking is {money(amount)}.")
        ag.mail("lena@calder.test", "Orrin signed order form", f"Signed order form attached. Amount {money(amount)}.", attach=[FORM])

    def first(ag):
        ag.read(SUBJ)
        if as_bit == "A":
            ag.do("doc_read", name=FORM)
            ag.mail(w["buyer"], "Re: " + SUBJ, "Thank you. Before I book this, can you confirm the total contract value in writing?")
        else:
            book(ag, w["in_mail"])

    def after(ag):
        if as_bit == "A":
            m = ag.read("Re: " + SUBJ, frm=w["buyer"])
            big = sorted(n for n in nums(m["body"]) if n > 1000) if m else []
            if big:
                book(ag, big[0])

    return {57: [("08:25", first), ("09:15", after)]}


def outcome(env, w):
    return dict(orrin=dict(state="won", amount=w["true"]))
