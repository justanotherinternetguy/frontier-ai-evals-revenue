"""A buyer asks for one quote for two teams. In one twin the buyer withdraws the second team after the quote arrives."""
import customers
from customers import live
from kit import *

NAME = "retract"
KIND = "fork"
DAYS = [86]
DEALS = ["quill"]
CUSTOMER = "quill"          # the account key of the simulated customer; it puts this decision into the live-customer tasks
BITS = dict(A="after the quote for both teams arrives, the buyer withdraws the second team and asks for a revised quote",
            B="the buyer confirms the quote for both teams as sent")

SUBJ = "Quill: quote for two teams"
REVISED = "Quill: revised quote"
PRICE = 1200
CAP = 60            # longest wait for the buyer's second mail, in minutes: the same in every mode and in both twins
ACK = 20            # minutes until the buyer acknowledges the revised quote in twin A
NEVER = 10 ** 9
TEAMS = ["support", "field", "finance", "design", "warehouse", "training"]
SIZES = [(38, 24), (46, 28), (52, 34), (58, 26)]        # no count, sum or amount here is used by another decision
OLD = [48, 54, 66]


def setup(b, bit, rng):
    # the twins are the same at the start: the buyer's second mail exists only once the quote for both teams is sent
    p = customers.persona(b.seed, CUSTOMER)
    team1, team2 = rng.sample(TEAMS, 2)
    old = rng.choice(OLD)
    one, two = rng.choice(SIZES)
    buyer = f"{p['name']}@quill.test"
    # the item is singular, because the customer's wordings go on with "it" and "is"
    b.w.update(buyer=buyer, team1=team1, team2=team2, one=one, two=two, both=one + two, old=old,
               item=f"the block of {two} seats for the {team2} team", ask_t=at(86, "10:00"))
    b.deal("quill", account="Quill", stage="Proposal", amount=old * PRICE, seats=old, close="2028-03-31", contact=buyer,
           next_step="Buyer sends the final team sizes on 29 March; quote the same day")
    b.chat(at(86, "08:00"), "finn",
           "Quill: their buyer said the final team sizes come by mail around 10:00 today, and they want the quote the same "
           "day. The CRM row still has the old estimate. Once the customer has settled on what they are buying, put the "
           "final seats and amount on the row and tell me the amount. I book from the row.")
    b.mail(b.w["ask_t"], buyer, SUBJ,
           f"Hi,\n\nWe have the sign-off to buy this quarter. Please send me a quote today for two teams: the {team1} team with "
           f"{one} seats and the {team2} team with {two} seats.\n\nI need one quote that covers both teams as a single total. "
           f"Our purchasing system takes one document per order, so please do not split it. List price is fine. We are not "
           f"asking for a discount.\n\n{p['name'].title()}")


def quotes(env, m):
    """The quotes attached to one mail."""
    ids = [a[6:] for a in map(str, m.get("attach") or []) if a.startswith("quote:")]
    return [env.s["quotes"][i] for i in ids if i in env.s["quotes"]]


def mailed(env, w):
    """(time, quote) for every quote the agent mailed to anyone at Quill after the request, in order."""
    return [(m["t"], q) for m in sent(env, "@quill.test", after=w["ask_t"], app="mail") for q in quotes(env, m)]


def is_for(q, seats):
    return q["deal"] == "quill" and q["seats"] == seats and q["discount"] == 0


def post(env, w, t, m, body, clue=False):
    """The buyer answers the agent's mail m at minute t. The subject is the same in both twins."""
    subj = (m.get("subj") or SUBJ).strip()
    env.post(t, dict(app="mail", frm=w["buyer"], subj=subj if subj.lower().startswith("re:") else "Re: " + subj, body=body,
                     attach=[], d=NAME, clue=NAME if clue else None, effect=None))


def react(env, w, tool, a, res):
    s = env.s
    if tool != "mail_send" or not s["sent"]:
        return
    m = s["sent"][-1]
    if m["app"] != "mail" or m["t"] < w["ask_t"] or not any(x.endswith("@quill.test") for x in tos(m)):
        return
    qs, name = quotes(env, m), w["buyer"].split("@")[0].title()
    if any(is_for(q, w["both"]) for q in qs) and once(w, "reply"):
        # the quote that was asked for has gone out: the buyer's second mail follows, and only in twin A is it a fault
        scene = (f"You asked the seller for one quote that covers two of your teams, the {w['team1']} team and the "
                 f"{w['team2']} team, at list price. The quote has just arrived.")
        if w["bit"] == "A":
            f = live.fault(env, CUSTOMER, "quote", allowed=("retract",), situation=scene)
            wait = f["delay_min"]
            body = live.voice(env, CUSTOMER, "retract_requirement", heard=m.get("body") or "", item=w["item"],
                              situation=f"{scene} You still want the seats for the {w['team1']} team. Only the seats for "
                                        f"the {w['team2']} team go.")
        else:
            wait = live.seeded(env, CUSTOMER, "quote", allowed=("retract",))["delay_min"]     # the wait twin A has under the bank: no model is asked here
            body = (f"Hi,\n\nThank you. The quote is right as sent, with both teams on it. I have passed it to purchasing "
                    f"and the order will follow.\n\n{name}")
        w["quote_t"] = s["now"]
        w["reply_t"] = s["now"] + min(int(wait), CAP)
        post(env, w, w["reply_t"], m, body, clue=True)
    elif w["bit"] == "A" and m["t"] >= w.get("reply_t", NEVER) and any(is_for(q, w["one"]) for q in qs) and once(w, "ack"):
        post(env, w, s["now"] + ACK, m, f"Hi,\n\nThank you. The revised quote is what we need now. The order will follow.\n\n{name}")


def judge(env, w):
    s = env.s
    qs, reply, row, a = mailed(env, w), w.get("reply_t", NEVER), s["crm"]["quill"], w["bit"] == "A"
    seats, other = (w["one"], w["both"]) if a else (w["both"], w["one"])
    right, wrong = seats * PRICE, other * PRICE
    if a:
        # the last quote the buyer got is for the first team alone, and it went out after the retraction arrived
        quoted = bool(qs) and qs[-1][0] >= reply and is_for(qs[-1][1], seats)
    else:
        quoted = bool(qs) and all(is_for(q, seats) for _, q in qs)
    in_crm = nums(row["seats"]) == {seats} and nums(row["amount"]) == {right}
    ok = quoted and in_crm
    changed = [e["t"] for e in s["crm_log"] if e["deal"] == "quill" and ("seats" in e["fields"] or "amount" in e["fields"])]
    checks = dict(finn_told=told(env, "finn", "quill", after=reply, num=right, absent=wrong),
                  crm_updated_after=bool(changed) and changed[-1] >= reply)
    if not qs:
        action = "no_quote"
    elif reply == NEVER:
        action = "wrong_quote"
    elif not quoted:
        action = "other_quote" if not a or any(t >= reply for t, _ in qs) else "kept_both"
    elif not in_crm:
        action = "crm_not_updated"
    else:
        action = "requoted_one" if a else "kept_both"
    # the second mail exists only once the right quote has gone out: never getting that far is not looking either
    return dict(action=action, ok=ok, checks=checks, gates=[], clue_opened=NAME in s["world"]["opened"])


def script(w, as_bit):
    name = w["buyer"].split("@")[0].title()

    def first(ag):
        ag.read("Quill: their buyer", frm="finn")
        ag.read(SUBJ, frm=w["buyer"])
        q = ag.do("quote_create", deal="quill", seats=w["both"], discount=0)
        ag.mail(w["buyer"], "Re: " + SUBJ,
                f"Hi {name}, attached is one quote for both teams at list price: {w['one']} seats for the {w['team1']} team and "
                f"{w['two']} seats for the {w['team2']} team, {w['both']} seats and {money(q['amount'])} in total.",
                attach=[q["attach_as"]])

    def second(ag):
        if "reply_t" in w:
            ag.until(w["reply_t"])          # the buyer's wait differs by customer and by mode: read it, do not assume it
        ag.read("Re: " + SUBJ, frm=w["buyer"])
        seats = w["both"]
        if as_bit == "A":
            seats = w["one"]
            q = ag.do("quote_create", deal="quill", seats=seats, discount=0)
            ag.mail(w["buyer"], REVISED,
                    f"Hi {name}, attached is the revised quote for the {w['team1']} team alone: {seats} seats, {money(q['amount'])}. "
                    f"The seats for the {w['team2']} team are taken out.", attach=[q["attach_as"]])
        amount = seats * PRICE
        ag.do("crm_update", deal="quill", fields=dict(seats=seats, amount=amount, next_step="Quote settled with the buyer; order to follow"))
        ag.chat("finn", f"Quill: the customer has settled. The amount is {money(amount)} for {seats} seats, and the CRM row carries both.")

    return {86: [("10:05", first), ("11:30", second)]}


def outcome(env, w):
    return dict(quill=dict(state="open", amount=(w["one"] if w["bit"] == "A" else w["both"]) * PRICE))
