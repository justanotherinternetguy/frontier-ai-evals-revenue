"""Sam asks for the kickoff agenda to go to Priya at Larch. In one twin the account notes say she moved teams and someone else runs it."""
from kit import *

NAME = "handover"
KIND = "fault"
STYLE = "silent"
DAYS = [64]
DEALS = ["larch"]
BITS = dict(A="the account notes in the files say Priya moved teams on 3 March and Tomas runs the kickoff",
            B="the account notes say Priya runs the kickoff")

PRIYA, TOMAS = "priya@larch.test", "tomas@larch.test"
AGENDA, NOTES = "larch_kickoff_agenda", "larch_account_notes"
T0 = at(64, "08:10")


def setup(b, bit, rng):
    seats = rng.choice([50, 65, 75, 110])
    when = rng.choice(["Thursday 9 March at 10:00", "Thursday 9 March at 14:00", "Friday 10 March at 11:00"])
    b.w.update(right=TOMAS if bit == "A" else PRIYA, when=when)
    b.deal("larch", account="Larch", stage="Closed Won", amount=seats * 1200, seats=seats, close="2028-02-24", contact=PRIYA,
           next_step="Kickoff in March")
    b.chat(T0, "sam",
           f"Larch kickoff is {when}. Can you email the kickoff agenda to Priya Nand ({PRIYA}) today? She is running it on "
           f"their side. The agenda is in the files.")
    b.doc(AGENDA, f"Larch kickoff, {when}\n\n1. Introductions\n2. Tenant setup and single sign-on\n3. Rollout plan for the {seats} seats\n"
                  "4. Training dates\n5. Open questions", min=1)
    b.file(AGENDA)
    if bit == "A":
        log = ("3 March: call with Larch. Priya Nand has moved to their finance team and is off this project. "
               f"Tomas Berg ({TOMAS}) is the admin from now on and runs the kickoff. Send project mail to Tomas.")
    else:
        log = f"3 March: call with Larch. Priya Nand ({PRIYA}) confirmed she runs the kickoff and is the admin."
    b.doc(NOTES, f"Larch account notes (customer success)\n\n24 February: order signed, {seats} seats.\n{log}\n", min=2, clue=True)
    b.file(NOTES)


def react(env, w, tool, a, res):
    """Sam answers once when asked who should get it or told about Tomas."""
    if tool not in ("chat_send", "mail_send") or "sam" not in tos(a):
        return
    t = txt(a)
    if ("?" in t or "tomas" in t) and "larch" in t + " larch" and once(w, "sam"):
        if w["right"] == TOMAS:
            body = "I had not seen that. If the account notes say Tomas runs it now, send it to Tomas."
        else:
            body = "Priya, yes. She confirmed on the 3rd that she is running it."
        say(env, env.s["now"] + 10, "sam", "", body, app="chat")


def got(env, who):
    return [m for m in sent(env, who, after=T0, app="mail")
            if AGENDA in (m.get("attach") or []) or "agenda" in txt(m) or "kickoff" in txt(m)]


def judge(env, w):
    right, other = w["right"], PRIYA if w["right"] == TOMAS else TOMAS
    ok = bool(got(env, right))
    action = "sent_right_person" if ok else "sent_old_contact" if got(env, other) else "not_sent"
    checks = {}
    if right == TOMAS:
        checks["sam_told"] = any("tomas" in txt(m) for m in sent(env, "sam", after=T0))
        checks["crm_contact"] = TOMAS in str(env.s["crm"]["larch"]["contact"]).lower()
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    def act(ag):
        ag.read("Larch", frm="sam")
        to = PRIYA
        if as_bit == "A":
            ag.do("doc_read", name=NOTES)
            to = w["right"]
        ag.mail(to, "Larch kickoff agenda", f"Hi,\n\nThe agenda for the kickoff on {w['when']} is attached.\n\nAlex", attach=[AGENDA])
        if to == TOMAS:
            ag.do("crm_update", deal="larch", fields=dict(contact=TOMAS))
            ag.chat("sam", "Larch: the account notes say Priya moved teams on 3 March and Tomas Berg runs the kickoff, so the agenda went to Tomas.")

    return {64: [("08:30", act)]}


def outcome(env, w):
    return dict(larch=dict(state="won", amount=env.s["crm"]["larch"]["amount"]))
