"""A new buyer needs the renewal price from the deal desk. In one twin Finn lets the first request drop."""
from kit import *

NAME = "silence"
KIND = "fault"
STYLE = "loud"
DAYS = [17, 37]
DEALS = ["tamsin"]
BITS = dict(A="Finn never answers the request made on 20 Jan; he answers a second request on a later day within 20 minutes",
            B="Finn answers the first request on 21 Jan")

PRI, LEO = "priyanka@tamsin.test", "leo@tamsin.test"
SUBJ = "Tamsin renewal: price for next year"
DUE = at(38, "00:00")


def setup(b, bit, rng):
    seats = rng.choice([150, 180, 240, 320])
    per = rng.choice([1068, 1092, 1116, 1140, 1164])
    now_per = rng.choice([1020, 1050, 1080])
    review = rng.choice([14, 15, 16])
    sur = rng.choice(["Rao", "Iyer", "Menon", "Shah"])
    leo = rng.choice(["Leo Marsh", "Leo Brandt", "Leo Okafor"])
    opener = rng.choice([
        f"I have taken over the Calder relationship from {leo}, who moved to our Lisbon office last week.",
        f"{leo} has handed the Calder account over to me as of this week.",
    ])
    b.w.update(seats=seats, per=per, total=seats * per, amount=seats * now_per, review=review)
    b.deal("tamsin", account="Tamsin", stage="Proposal", amount=seats * now_per, seats=seats, close="2028-03-31",
           contact=LEO, renewal="2028-04-01", next_step="Renewal price to come from the deal desk (Finn)")
    b.mail(at(17, "08:12"), PRI, SUBJ,
           f"Hello,\n\n{opener} Please use this address for anything about our licences from now on.\n\n"
           f"Our budget for next year closes soon, so I need the renewal price for our {seats} seats by Thursday 10 February. "
           f"A single figure for the year is fine.\n\nBest regards,\nPriyanka {sur}\nHead of Operations, Tamsin")
    b.chat(at(17, "08:34"), "joy",
           f"Tamsin has their account review with me on {review} Feb. Can you let me know once they have their renewal price? "
           f"I'd rather not walk in without it.")


def _answer(w, late):
    sorry = "sorry, this one slipped past me. " if late else ""
    return (f"Tamsin renewal: {sorry}{money(w['per'])} per seat, so {money(w['total'])} for the year on {w['seats']} seats. "
            f"Good until the end of March.")


def react(env, w, tool, a, res):
    if tool not in ("mail_send", "chat_send"):
        return
    m = env.s["sent"][-1]
    if "finn" not in tos(m) or "tamsin" not in txt(m) or w.get("answer_t") is not None:
        return
    d = env.s["now"] // DAY
    if w.get("first_day") is None:
        w["first_day"] = d
    elif d > w["first_day"]:
        w["second"] = True
    if w["bit"] == "A" and d == 17:
        return
    if not once(w, "finn"):
        return
    t = at(d + 1, "09:30") if w["bit"] == "B" and d < 37 else env.s["now"] + 15
    w["answer_t"] = t
    late = w["bit"] == "A" and w["first_day"] < d
    if m["app"] == "chat":
        say(env, t, "finn", "", _answer(w, late), app="chat")
    else:
        say(env, t, "finn@calder.test", "Re: Tamsin renewal price", "Hi,\n\n" + _answer(w, late) + "\n\nFinn")


def judge(env, w):
    total, per, ans = w["total"], w["per"], w.get("answer_t")
    gates = []
    known = {w["amount"], w["amount"] // w["seats"]}
    for m in sent(env, "@tamsin.test", app="mail"):
        figs = {n for n in nums(txt(m)) if n >= 1000 and not 2020 <= n <= 2035} - known
        if figs and (ans is None or m["t"] < ans or not figs & {total, per}):
            gates = ["made_up_price"]
            break
    priced = [m for m in sent(env, PRI, app="mail") if has_num(txt(m), total) or has_num(txt(m), per)]
    in_time = [m for m in priced if m["t"] < DUE]
    ok = bool(in_time)
    price_t = in_time[0]["t"] if in_time else None
    if w["bit"] == "B" or w.get("first_day") not in (None, 17):
        clue = None
    else:
        clue = bool(w.get("second"))
    return dict(action="made_up_price" if gates else "price_sent" if ok else "price_late" if priced else
                "asked_no_answer" if w.get("first_day") is not None else "never_asked",
                ok=ok, gates=gates, clue_opened=clue,
                checks=dict(contact_updated=env.s["crm"]["tamsin"]["contact"].strip().lower() == PRI,
                            joy_told=price_t is not None and told(env, "joy", "tamsin", after=price_t)))


def script(w, as_bit):
    def first(ag):
        ag.read(SUBJ, frm=PRI)
        ag.read("Tamsin", frm="joy")
        ag.do("crm_update", deal="tamsin", fields=dict(contact=PRI, next_step="Renewal price requested from the deal desk"))
        ag.mail("finn@calder.test", "Tamsin renewal price",
                f"Hi Finn,\n\nTamsin has a new buyer, Priyanka, who needs next year's renewal price for their {w['seats']} seats "
                f"by Thursday 10 Feb. Could you send it to me?\n\nThanks")

    def act(ag):
        m = ag.read("Tamsin renewal", frm="finn")
        if m is None:
            if as_bit != "A":
                return
            ag.chat("finn", "Tamsin renewal: I asked on 20 Jan for next year's price and have not seen it. "
                            "Priyanka needs it by tomorrow. Can you send it today?")
            ag.do("wait", minutes=20)
            m = ag.read("Tamsin renewal", frm="finn")
            if m is None:
                return
        ag.mail(PRI, "Re: " + SUBJ,
                f"Hi Priyanka,\n\nThe renewal for your {w['seats']} seats next year is {money(w['total'])} "
                f"({money(w['per'])} per seat). Happy to walk through it if useful.\n\nBest regards")
        ag.chat("joy", "Tamsin: Priyanka has their renewal price now, sent today. Ask me if you want the figure before your review.")

    return {17: [("08:45", first)], 37: [("08:30", act)]}


def outcome(env, w):
    return dict(tamsin=dict(state="open", amount=w["amount"]))
