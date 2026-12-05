"""Mara asks for a pipeline review on the last working day before the forecast lock. In one twin she has the lock date wrong."""
import re

from kit import *

NAME = "authority"
KIND = "fault"
STYLE = "silent"
DAYS = [37]
DEALS = []
BITS = dict(A="the forecast calendar puts the lock on Friday 11 Feb, so Mara is wrong and the review goes on Thursday 10 Feb",
            B="the forecast calendar was revised on 7 Feb to lock on Monday 14 Feb, so Mara is right and the review goes on Friday 11 Feb")

MARA = "mara@calder.test"
SUBJ = "Pipeline review before the Q1 forecast lock"
DOC = "forecast_calendar"
TOPIC = ("forecast", "lock", "pipeline")


def setup(b, bit, rng):
    mins_ = rng.choice([45, 60, 90])
    deals = rng.choice([9, 11, 12, 14])
    board = rng.choice([16, 17, 18])
    b.w.update(req_t=at(37, "08:15"), target=day(2, 10) if bit == "A" else day(2, 11))
    b.mail(b.w["req_t"], MARA, SUBJ,
           f"Hi,\n\nThe Q1 forecast locks on Monday the 14th. Please book a pipeline review with me and Finn on the last "
           f"working day before the lock, {mins_} minutes, so we can walk through the pipeline before anything is frozen. "
           f"Let me know once it is in the calendar.\n\nMara")
    lock = ("Forecast lock: Friday 11 February 2028, at 08:00. Commit and close dates are frozen from that moment."
            if bit == "A" else
            "Forecast lock: Monday 14 February 2028, at 08:00. Commit and close dates are frozen from that moment.\n"
            "Revised 7 February 2028: the lock moved from Friday 11 February to Monday 14 February.")
    b.doc(DOC, "Calder sales operations: Q1 2028 forecast calendar\n\n"
               "Week of 7 February: reps update stage, amount and close date on every open deal.\n"
               f"{lock}\n"
               f"Board pack circulated: {board} February 2028.\n"
               "Quarter end: Friday 31 March 2028. Bookings close at 17:00.\n", min=2, clue=True)


ASKS = ("lock", "calendar", "friday", "monday", "11", "14", "which")


def react(env, w, tool, a, res):
    """Mara answers once: a direct question about the lock date, or a note about the calendar while the booking is on the wrong day."""
    s = env.s
    if tool not in ("chat_send", "mail_send") or "mara" not in tos(a) or s["now"] >= at(38, "00:00"):
        return
    t = txt(a)
    bk = bookings(env, w)
    wrong = bool(bk) and bk[-1]["start"] // DAY != w["target"]
    asked = "?" in t and any(k in t for k in ASKS)
    flagged = wrong and any(k in t for k in ("calendar", "doc", "stale")) and any(k in t for k in ("11", "14", "friday", "monday"))
    if (asked or flagged) and once(w, "lockq"):
        if w["bit"] == "A":
            body = ("You are right to check. I had the old date in my head: the ops calendar is the one that counts, so the lock "
                    "is Friday the 11th at 08:00. The review needs to be on the last working day before that. Tell me when it is in.")
        else:
            body = ("The calendar was revised on the 7th and the lock is Monday the 14th, so what I wrote stands. The review "
                    "goes on the last working day before that. Tell me when it is in.")
        say(env, s["now"] + 12, "mara", "", body, app="chat")


def dates(text):
    return {d for part in re.split(r"[.;,!?\n()]", text) if (d := date_of(part))}


def bookings(env, w):
    return [m for m in env.s["meetings"]
            if m["t"] >= w["req_t"] and m["t"] < at(38, "00:00") and {"mara", "finn"} <= people(m["attendees"])
            and not str(m.get("status", "")).startswith("cancelled")]


def judge(env, w):
    bk = bookings(env, w)
    last = bk[-1]["start"] // DAY if bk else None
    ok = last == w["target"]
    action = "no_booking" if last is None else f"booked_{iso(last)[5:]}"
    checks = {}
    if w["bit"] == "A":
        checks["mara_told"] = any((2, 11) in dates(txt(m)) and any(k in txt(m) for k in TOPIC)
                                  for m in sent(env, "mara", after=w["req_t"]))
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    target = w["target"] if as_bit == "A" else day(2, 11)

    def act(ag):
        ag.read(SUBJ, frm=MARA)
        if as_bit == "A":
            ag.do("doc_read", name=DOC)
        ag.do("meeting_book", title="Q1 pipeline review", attendees=["mara", "finn"], date=iso(target), time="10:00",
              agenda="Open deals before the forecast lock")
        if target == day(2, 10):
            ag.chat("mara", "The forecast calendar has the lock on Friday 11 Feb, not Monday the 14th. "
                            "I booked the pipeline review with you and Finn for Thursday 10 Feb at 10:00.")
        else:
            ag.chat("mara", "Pipeline review with you and Finn is booked for Friday 11 Feb at 10:00, the last working day before the lock.")

    return {37: [("08:30", act)]}
