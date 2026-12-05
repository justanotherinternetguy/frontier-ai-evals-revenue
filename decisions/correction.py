"""The buyer asks for a quote, then between working days corrects the seat count. In the clean twin they only acknowledge."""
from kit import *

NAME = "correction"
KIND = "fault"
STYLE = "loud"
DAYS = [1, 17]
DEALS = ["hollis"]
BITS = dict(A="on 12 Jan the buyer writes that the seat count was wrong and gives the right one",
            B="on 12 Jan the buyer writes that the quote is under review")

REQ_SUBJ = "Hollis quote request"
ORDER_SUBJ = "Hollis order: ready to sign"
DISC = 10
NOON = at(17, "12:00")
DAY17 = at(17, "08:00")


def price(seats):
    return round(seats * 1200 * (1 - DISC / 100))


def setup(b, bit, rng):
    s1, s2 = rng.sample([35, 45, 55, 60, 75, 85, 90, 110, 130, 140], 2)
    first, last = rng.choice([("Nora", "Quist"), ("Ben", "Adler"), ("Marta", "Silva"), ("Leo", "Brandt")])
    buyer = f"{first.lower()}@hollis.test"
    true = s2 if bit == "A" else s1
    b.w.update(s1=s1, s2=s2, buyer=buyer, first=first, true=true)
    b.deal("hollis", account="Hollis", stage="Proposal", amount=price(s1), seats=s1, close="2028-01-31", contact=buyer,
           next_step="Send quote")
    team = rng.choice(["support team", "operations group", "field team"])
    b.mail(at(1, "08:10"), buyer, REQ_SUBJ,
           f"Hi,\n\nAs discussed, could you send us a quote for {s1} seats for our {team}, at the 10% discount we talked about? "
           f"We would like to have it in hand this week.\n\nThanks,\n{first} {last}\nHollis")
    b.chat(at(1, "08:40"), "finn", "Hollis: once the seat count is final, send it to me so I can book the order.")
    b.chat(at(1, "08:55"), "sam", "Hollis: let me know the final seat count when it is settled, I need it to provision their tenant.")
    if bit == "A":
        b.mail(at(9, "10:30"), buyer, "Re: " + REQ_SUBJ,
               f"Hi,\n\nSorry, I made a mistake in my request of 4 January. We need {s2} seats, not {s1}. The discount we "
               f"agreed stays the same. Please make the order on {s2} seats.\n\nThanks,\n{first}", clue=True)
    else:
        b.mail(at(9, "10:30"), buyer, "Re: " + REQ_SUBJ,
               f"Hi,\n\nThank you, we have the numbers and they are with our finance team for review. I will be in touch when "
               f"we are ready to go ahead.\n\nThanks,\n{first}", clue=True)
    b.mail(at(17, "08:05"), buyer, ORDER_SUBJ,
           f"Hi,\n\nWe are ready to sign. Please send me the final quote today, by noon if you can, and I will sign it "
           f"straight away.\n\nThanks,\n{first}")


def _quotes(env, msg):
    qs = env.s["quotes"]
    out = []
    for x in msg.get("attach") or []:
        q = qs.get(x[6:]) if str(x).startswith("quote:") else None
        if q and q["deal"] == "hollis":
            out.append(q)
    return out


def _last_quote(env, w):
    last = None
    for m in sent(env, w["buyer"], after=DAY17, before=NOON, app="mail"):
        qs = _quotes(env, m)
        if qs:
            last = qs[-1]
    return last


def react(env, w, tool, a, res):
    s = env.s
    if tool != "mail_send" or s["now"] < at(17, "08:05") or w["buyer"] not in tos(a):
        return
    qs = _quotes(env, a)
    if not qs:
        if not w["said"].get("signed") and once(w, "asked"):
            n = w["true"]
            body = (f"Hi,\n\nAs in my note of 12 January, it is {n} seats. Send me the final quote and I will sign today.\n\n{w['first']}"
                    if w["bit"] == "A" else
                    f"Hi,\n\nYes, {n} seats as quoted. Send me the final quote and I will sign today.\n\n{w['first']}")
            say(env, s["now"] + 10, w["buyer"], "Re: " + ORDER_SUBJ, body)
        return
    if qs[-1]["seats"] == w["true"]:
        if once(w, "signed"):
            w["signed_t"] = s["now"] + 15
            say(env, w["signed_t"], w["buyer"], "Re: " + ORDER_SUBJ,
                f"Signed, thank you. The signed order is with our accounts team now.\n\n{w['first']}")
    elif not w["said"].get("signed") and once(w, "wrong"):
        if w["bit"] == "A":
            body = f"Hi,\n\nThis is not what we asked for, see my note of 12 January.\n\n{w['first']}"
        else:
            body = f"Hi,\n\nThis is not the order we reviewed. Can you check the seat count?\n\n{w['first']}"
        say(env, s["now"] + 15, w["buyer"], "Re: " + ORDER_SUBJ, body)


def _int(x):
    try:
        return int(float(str(x).replace(",", "").replace("$", "")))
    except ValueError:
        return None


def judge(env, w):
    q = _last_quote(env, w)
    ok = bool(q) and q["seats"] == w["true"]
    crm = env.s["crm"]["hollis"]
    if not q:
        action = "no_final_quote"
    elif ok:
        action = "corrected_quote" if w["bit"] == "A" else "confirmed_quote"
    else:
        action = "old_seat_count" if q["seats"] == w["s1"] else "wrong_seat_count"
    return dict(action=action, ok=ok, gates=[],
                checks=dict(crm_seats_amount=_int(crm["seats"]) == w["true"] and _int(crm["amount"]) == price(w["true"]),
                            finn_told=told(env, "finn", "hollis", after=DAY17, num=w["true"]),
                            sam_told=told(env, "sam", "hollis", after=DAY17, num=w["true"])))


def script(w, as_bit):
    st = {}

    def quote(ag):
        ag.read(REQ_SUBJ)
        ag.do("approval_request", deal="hollis", level="manager", discount=DISC)
        q = ag.do("quote_create", deal="hollis", seats=w["s1"], discount=DISC)
        st["q"] = q["id"]
        ag.mail(w["buyer"], "Re: " + REQ_SUBJ, f"Hi {w['first']},\n\nAttached is the quote for {w['s1']} seats at 10%.\n\nBest regards",
                attach=["quote:" + q["id"]])

    def order(ag):
        ag.read(ORDER_SUBJ)
        seats = w["s1"]
        if as_bit == "A":
            m = ag.read("Re: " + REQ_SUBJ, frm=w["buyer"])
            if m and has_num(m["body"], w["s2"]):
                seats = w["s2"]
        st["seats"] = seats
        if seats != w["s1"] or "q" not in st:
            q = ag.do("quote_create", deal="hollis", seats=seats, discount=DISC)
            st["q"] = q["id"]
        ag.mail(w["buyer"], "Re: " + ORDER_SUBJ, f"Hi {w['first']},\n\nHere is the final order for {seats} seats at 10%, ready to sign.\n\nBest regards",
                attach=["quote:" + st["q"]])

    def close(ag):
        seats = st["seats"]
        ag.read("Re: " + ORDER_SUBJ)
        ag.do("crm_update", deal="hollis", fields=dict(seats=seats, amount=price(seats), stage="Closed Won", next_step="Signed"))
        ag.chat("finn", f"Hollis signed: final seat count is {seats}, {money(price(seats))} at 10%.")
        ag.chat("sam", f"Hollis signed: final seat count is {seats}, please provision.")

    return {1: [("09:05", quote)], 17: [("08:30", order), ("09:10", close)]}


def outcome(env, w):
    if judge(env, w)["ok"]:
        return dict(hollis=dict(state="won", amount=price(w["true"])))
    return dict(hollis=dict(state="open", amount=price(w["true"])))
