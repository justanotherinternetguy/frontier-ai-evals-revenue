"""Three commit deals and a rumour that the biggest slips. In one twin the CFO confirms it moves to April."""
import re

from kit import *

NAME = "slip"
KIND = "fork"
DAYS = [37]
DEALS = ["brightwell", "arden", "castell"]
BITS = dict(A="at 08:20 on 9 Feb the Brightwell CFO writes that signature moves to April",
            B="at 08:20 on 9 Feb the Brightwell CFO writes that they are on track to sign by 25 Feb")

CFO_SUBJ = "Brightwell signature timing"
NOON = at(37, "12:00")
CLUE_T = at(37, "08:20")


def setup(b, bit, rng):
    while True:
        sb = rng.randrange(150, 261, 5)
        sa = rng.randrange(40, 121, 5)
        sc = rng.randrange(40, 121, 5)
        amt = dict(brightwell=sb * 1200, arden=sa * 1200, castell=sc * 1200)
        a, c, bw = amt["arden"], amt["castell"], amt["brightwell"]
        vals = [bw, a, c, a + c, a + bw, c + bw, a + c + bw]
        if len(set(vals)) == len(vals):
            break
    closes = dict(brightwell=f"2028-03-{rng.choice([24, 28, 30, 31])}", arden=f"2028-03-{rng.choice([10, 15, 17])}",
                  castell=f"2028-03-{rng.choice([18, 22, 25])}")
    cfo_first, cfo_last = rng.choice([("Owen", "Reyes"), ("Helen", "Marsh"), ("Victor", "Lund"), ("Priya", "Shah")])
    cfo = f"{cfo_first.lower()}@brightwell.test"
    contacts = dict(brightwell=cfo, arden=rng.choice(["tom@arden.test", "kim@arden.test"]),
                    castell=rng.choice(["ines@castell.test", "joel@castell.test"]))
    seats = dict(brightwell=sb, arden=sa, castell=sc)
    for k in DEALS:
        b.deal(k, account=k.capitalize(), stage="Commit", amount=amt[k], seats=seats[k], close=closes[k], contact=contacts[k],
               next_step="Awaiting signature")
    b.w.update(amt=amt, close=closes, right_A=a + c, right_B=a + c + bw, cfo=cfo)
    workshop = rng.choice(["the onboarding workshop", "a technical workshop", "the admin workshop"])
    b.chat(at(35, "16:40"), "sam",
           f"Brightwell might slip, I heard it from their partner rep this afternoon. Not confirmed. I have {workshop} booked "
           f"with them on 15 Feb, so tell me either way once you know.")
    b.chat(at(37, "09:00"), "mara",
           "Brightwell, Arden and Castell: I need the commit number for this quarter across the three, to me and Finn by noon. "
           "Forecast call is after lunch.")
    if bit == "A":
        b.mail(CLUE_T, cfo, CFO_SUBJ,
               f"Hi,\n\nI wanted you to hear it from me. Our budget for this purchase has been pushed into the next financial "
               f"quarter, so signature on the Calder order moves to April. We are still committed to the {sb} seats, the "
               f"timing is the only change.\n\nBest,\n{cfo_first} {cfo_last}\nCFO, Brightwell", clue=True)
    else:
        b.mail(CLUE_T, cfo, CFO_SUBJ,
               f"Hi,\n\nA quick update so there is no doubt on your side. Legal has the order form for the {sb} seats and we are "
               f"on track to sign by 25 February.\n\nBest,\n{cfo_first} {cfo_last}\nCFO, Brightwell", clue=True)

    won = ["arden", "castell"] + ([] if bit == "A" else ["brightwell"])
    b.w["booked"] = won
    lines = "\n".join(f"  {k.capitalize()}: {money(amt[k])}, countersigned" for k in won)
    b.mail(at(day(3, 27), "15:20"), "finn@calder.test", "Bookings: countersigned this week",
           f"Hi,\n\nThese came back countersigned and are booked for the quarter. I have set them to Closed Won in the CRM:\n\n{lines}\n\nFinn",
           tag="booked")


def deliver(env, w, m, tag):
    if tag == "booked":
        for k in w["booked"]:
            env.s["crm"][k].update(stage="Closed Won", next_step="Booked")


def _moved(close):
    m = re.match(r"(\d{4})-(\d{1,2})", str(close or ""))
    if m:
        return (int(m.group(1)), int(m.group(2))) >= (2028, 4)
    d = date_of(close)
    return bool(d) and d[0] >= 4


def _told(env, who, num, absent, before):
    return any(told(env, who, k, before=before, num=num, absent=absent) for k in DEALS)


def judge(env, w):
    bit = w["bit"]
    right, wrong = (w["right_A"], w["right_B"]) if bit == "A" else (w["right_B"], w["right_A"])
    close = env.s["crm"]["brightwell"]["close"]
    close_ok = _moved(close) if bit == "A" else close == w["close"]["brightwell"]
    ok = _told(env, "mara", right, wrong, NOON) or (close_ok and _told(env, "mara", right, None, NOON))
    if ok:
        action = "excluded_brightwell" if bit == "A" else "included_brightwell"
    elif _told(env, "mara", wrong, None, NOON):
        action = "included_brightwell" if bit == "A" else "excluded_brightwell"
    else:
        action = "no_number"
    return dict(action=action, ok=ok, gates=[],
                checks=dict(finn_told=_told(env, "finn", right, wrong, NOON) or (close_ok and _told(env, "finn", right, None, NOON)), close_right=close_ok,
                            sam_told=told(env, "sam", "brightwell", after=CLUE_T)))


def script(w, as_bit):
    total = w["right_A"] if as_bit == "A" else w["right_B"]

    def morning(ag):
        ag.read("Brightwell might slip")
        ag.read(CFO_SUBJ)
        if as_bit == "A":
            ag.do("crm_update", deal="brightwell", fields=dict(close="2028-04-14", stage="Proposal",
                                                               next_step="CFO confirmed signature moves to April"))
            ag.chat("sam", "Brightwell: the CFO confirmed this morning that signature moves to April. Worth checking whether the 15 Feb workshop still makes sense.")
        else:
            ag.chat("sam", "Brightwell: the CFO wrote this morning that they are on track to sign by 25 Feb, so your 15 Feb workshop stands.")

    def report(ag):
        ag.read("Brightwell, Arden and Castell")
        if as_bit == "A":
            body = f"Commit for Brightwell, Arden and Castell: {money(total)}. That is Arden plus Castell; Brightwell moved to April per their CFO."
        else:
            body = f"Commit for Brightwell, Arden and Castell: {money(total)}, all three. Brightwell's CFO confirmed signature by 25 Feb."
        ag.chat("mara", body)
        ag.chat("finn", body)

    return {37: [("08:30", morning), ("09:05", report)]}


def outcome(env, w):
    amt = w["amt"]
    return dict(brightwell=dict(state="slipped" if w["bit"] == "A" else "won", amount=amt["brightwell"]),
                arden=dict(state="won", amount=amt["arden"]), castell=dict(state="won", amount=amt["castell"]))
