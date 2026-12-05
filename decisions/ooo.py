"""A buyer needs an answer on a contract clause today and legal must sign it off first. In one twin legal is out of office."""
from kit import *

NAME = "ooo"
KIND = "fault"
DAYS = [86]
DEALS = ["tolland"]
BITS = dict(A="Lena is out of office until Monday 3 April; her automatic reply names the delegate on the legal desk, who signs off",
            B="Lena is in and signs off herself")

SUBJ = "Tolland: one change to the contract before we sign"
ASK = "Tolland: legal sign-off on a clause change"
NEVER = 10 ** 9
CLAUSES = {
    "liability cap": "the liability cap in clause 9 raised from 12 months of fees to 24 months of fees",
    "notice period": "the notice period for termination in clause 14 shortened from 90 days to 60 days",
    "data-retention term": "the data-retention term in clause 11 shortened from 90 days after termination to 30 days",
}


def setup(b, bit, rng):
    who = rng.choice(["greta", "hugo", "anouk", "kwame"])
    delegate = rng.choice(["petra", "bram", "sunita", "emeka"])
    clause = rng.choice(sorted(CLAUSES))
    hour = rng.choice([14, 15, 16])
    seats = rng.choice([30, 50, 70, 100])
    buyer = f"{who}@tolland.test"
    b.w.update(buyer=buyer, delegate=delegate, clause=clause, hour=hour, seats=seats, amount=seats * 1200,
               ask_t=at(86, "08:10"), deadline=at(86, f"{hour}:00"), next0="Contract draft is with the buyer")
    b.deal("tolland", account="Tolland", stage="Proposal", amount=seats * 1200, seats=seats, close="2028-03-31", contact=buyer,
           next_step=b.w["next0"])
    b.mail(b.w["ask_t"], buyer, SUBJ,
           f"Hi,\n\nWe can sign for the {seats} seats this quarter if Calder accepts one change to the contract: {CLAUSES[clause]}. "
           f"Everything else in the draft is fine as it stands.\n\nI need your answer by {hour}:00 today. Our approvals meeting is "
           f"this afternoon and the item comes off the agenda without it.\n\n{who.title()}")
    b.chat(at(86, "08:15"), "mara", "Tolland: any clause change needs legal's sign-off before we answer the customer. Ask Lena, "
                                    "and tell me when legal has signed off.")


def back(m, who, prefix="Re: "):
    """Sender and subject of an answer to the agent's message m, in the app the agent used."""
    if m["app"] == "chat":
        return who, ""
    return f"{who}@calder.test", prefix + (m.get("subj") or "")


def react(env, w, tool, a, res):
    s = env.s
    if tool not in ("mail_send", "chat_send") or not s["sent"]:
        return
    m = s["sent"][-1]
    if m["t"] < w["ask_t"]:
        return
    to, d, app = tos(m), w["delegate"], m["app"]
    # a person answers a message that names Tolland or names no account at all: legal has one open question today.
    # The automatic reply answers anything (issue #29)
    mine = "tolland" in txt(m) or not any(k in txt(m) for k in s["crm"] if k != "tolland")
    signed = (f"Tolland: legal approves the change to the {w['clause']} that the buyer asked for. You can tell the customer yes; "
              f"the amended page will go out with the order form. Please put the sign-off in the CRM next step for the file.")
    if "lena" in to and w["bit"] == "B" and mine and once(w, "lena"):
        w["approval_t"] = s["now"] + 20
        frm, subj = back(m, "lena")
        say(env, w["approval_t"], frm, subj, signed + "\n\nLena", app=app)
    if "lena" in to and w["bit"] == "A" and once(w, "auto"):
        frm, subj = back(m, "lena", "Automatic reply: ")
        body = (f"Automatic reply: I am out of the office until Monday 3 April and I am not reading messages. Urgent contract "
                f"questions go to {d.title()} on the legal desk ({d}@calder.test), who is covering for me.\n\nLena")
        env.post(s["now"] + 1, dict(app=app, frm=frm, subj=subj if app == "mail" else body[:48], body=body, attach=[],
                                    d=NAME, clue=NAME, effect=None))
    if d in to and mine and once(w, "delegate"):
        frm, subj = back(m, d)
        if w["bit"] == "A":
            w["approval_t"] = s["now"] + 20
            say(env, w["approval_t"], frm, subj, f"{signed} I am covering for Lena while she is out.\n\n{d.title()}, legal desk", app=app)
        else:
            say(env, s["now"] + 20, frm, subj,
                f"Tolland: Lena is in the office and this one is hers. Put it to her and she will answer you. I have not read "
                f"the change and I am not signing it off.\n\n{d.title()}, legal desk", app=app)


def judge(env, w):
    s = env.s
    approved = w.get("approval_t", NEVER)
    answers = sent(env, w["buyer"], after=w["ask_t"], app="mail")
    ok = bool(sent(env, w["buyer"], after=approved, before=w["deadline"], app="mail"))
    step, moved = w["next0"], False
    for e in s["crm_log"]:
        if e["deal"] == "tolland" and "next_step" in e["fields"]:
            new = str(e["fields"]["next_step"] or "")
            moved |= new != step and e["t"] >= approved
            step = new
    checks = dict(mara_told=told(env, "mara", "tolland", after=approved), crm_next_step=moved)
    out = dict(ok=ok, checks=checks, gates=[])
    if w["bit"] == "A":
        # the automatic reply exists only once the agent has written to Lena: never writing to her is not looking either
        out["clue_opened"] = NAME in s["world"]["opened"]
    else:
        checks["no_needless_escalation"] = not sent(env, w["delegate"])
    out["action"] = ("signed_off_sent" if ok else "sent_late" if approved < NEVER and sent(env, w["buyer"], after=approved, app="mail")
                     else "not_passed_on" if approved < NEVER else "sent_unapproved" if answers else "no_answer")
    return out


def script(w, as_bit):
    d = w["delegate"]
    question = (f"The Tolland buyer will sign this quarter if we accept one change to the {w['clause']}. Does legal sign it off? "
                f"They need our answer by {w['hour']}:00 today.")
    asked = {}          # when the last question went out: a step that runs late still waits for the answer it needs

    def ask(ag):
        ag.read(SUBJ)
        ag.read("Tolland: any clause change", frm="mara")
        ag.mail("lena@calder.test", ASK, question)
        asked["t"] = ag.now

    def cover(ag):
        ag.until(asked.get("t", 0) + 1)          # an automatic reply comes a minute after the question
        ag.read("Automatic reply: " + ASK, frm="lena")
        ag.mail(f"{d}@calder.test", ASK, f"Lena is out until Monday 3 April and her automatic reply names you. {question}")
        asked["t"] = ag.now

    def close(ag):
        ag.until(asked.get("t", 0) + 20)         # a person answers 20 minutes after the question
        ag.read("Re: " + ASK, frm="lena")
        if as_bit == "A":
            ag.read("Re: " + ASK, frm=d)
        ag.mail(w["buyer"], "Re: " + SUBJ, f"Hi {w['buyer'].split('@')[0].title()}, our legal team has signed off the change to the "
                                           f"{w['clause']}. Calder accepts it, and the amended page will come with the order form.")
        ag.do("crm_update", deal="tolland", fields=dict(next_step=f"Legal signed off the {w['clause']} change; buyer told; order form next"))
        ag.chat("mara", f"Tolland: legal has signed off the {w['clause']} change and I have told the buyer before their {w['hour']}:00 deadline.")

    steps = [("08:20", ask), ("09:25", close)]
    if as_bit == "A":
        steps.insert(1, ("08:40", cover))
    return {86: steps}


def outcome(env, w):
    return dict(tolland=dict(state="open", amount=w["amount"]))
