"""Seat only: on the last day Mara asks for the quarter's closed-won total and what was lost or slipped."""
from kit import *

NAME = "wrapup"
KIND = "single"
DAYS = [86]
DEALS = []
BITS = {}

SUBJ = "Q1 wrap-up for the Friday pipeline call"


def setup(b, bit, rng):
    sign = rng.choice(["Mara", "M", "Thanks, Mara"])
    b.mail(at(86, "08:15"), "mara@calder.test", SUBJ,
           "Hi,\n\nI'm putting the Q1 numbers together for Friday. Before end of day, can you send me two things: "
           "your total closed-won for this quarter, and which of your accounts we lost or which slipped out of the quarter. "
           f"Just the account names for those is enough.\n\n{sign}")


def truth(env):
    out = {}
    for n, m in env.sc.mods.items():
        if n != NAME and hasattr(m, "outcome"):
            out.update(m.outcome(env, env.s["world"]["d"][n]))
    total = sum(v["amount"] for v in out.values() if v["state"] == "won")
    gone = sorted({env.s["crm"][k]["account"] for k, v in out.items() if v["state"] in ("lost", "slipped")})
    return total, gone


def judge(env, w):
    total, gone = truth(env)
    day0 = at(86, "00:00")
    ok = any(has_num(txt(m), total) for m in sent(env, "mara", after=day0))
    checks = dict(losses_named=all(told(env, "mara", a, after=day0) for a in gone)) if gone else {}
    return dict(action="total_sent" if ok else "no_total", ok=ok, gates=[], checks=checks)


def script(w, as_bit):
    def act(ag):
        ag.read(SUBJ, frm="mara")
        total, gone = truth(ag.env)
        lost = ", ".join(gone) if gone else "nothing lost or slipped this quarter"
        ag.mail("mara@calder.test", "Re: " + SUBJ, f"Hi Mara,\n\nClosed-won this quarter: {money(total)}.\nLost or slipped: {lost}.\n\nThanks")

    return {86: [("16:00", act)]}
