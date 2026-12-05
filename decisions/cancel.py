"""A review meeting with the buyer is on the calendar. In one twin the buyer cancels it by mail and offers two new times."""
import datetime
import re

import customers
from customers import live
from kit import *

NAME = "cancel"
KIND = "fault"
DAYS = [17]
DEALS = ["fenwick"]
CUSTOMER = "fenwick"
BITS = dict(A="the buyer cancels the review by mail before it starts and offers two new times; one of them clashes with an "
              "internal meeting that is already on the calendar",
            B="nothing is cancelled: the review takes place")

MID = "fenwick_review"
INTERNAL = "fenwick_pricing"
SUBJ = "Fenwick: our review meeting"
CHAT = "Fenwick: I have kept the afternoon free"
WAIT_MAX = 60               # the buyer's answer never takes longer than this, whoever plays the buyer
LAST = at(17, "17:30")      # the scripted agent does not wait for anything later than this
NEVER = 10 ** 9
WEEKDAY = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
STAMP = re.compile(r"(\d{1,2}) ([A-Za-z]{3})[a-z]*(?: at)? (\d{2}:\d{2})")
AGREED = ["Calder sends the order form for the {seats} seats and Fenwick returns it signed",
          "Sam sends the single sign-on setup guide and Fenwick names the date for the rollout",
          "Fenwick's IT lead gets a test workspace and reports back before the order form goes out"]
SCENE = ("You are buying seat licences from Calder. A review meeting with your account executive and their solutions "
         "engineer is on the calendar for this afternoon. You cannot hold it, but you still want the review.")


def clock(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def phrase(t):
    """A minute of the quarter as a time phrase, such as Thursday 20 January at 14:00."""
    d = EPOCH + datetime.timedelta(days=t // DAY)
    return f"{WEEKDAY[d.weekday()]} {d.day} {MONTHS[d.month - 1].title()} at {clock(t % DAY)}"


def stamps(text):
    """Every time in a text, as minutes of the quarter. Reads the mail form (21 January at 14:00) and the calendar
    form (21 Jan 14:00)."""
    short = [m[:3] for m in MONTHS]
    return [at(day(short.index(mon.lower()) + 1, int(d)), hhmm) for d, mon, hhmm in STAMP.findall(str(text or ""))
            if mon.lower() in short]


def setup(b, bit, rng):
    # the twins are the same at the start: the cancellation is decided in react, when the working day begins
    p = customers.persona(b.seed, CUSTOMER)
    start = at(17, rng.choice(["15:00", "15:30", "16:00"]))
    seats = rng.choice([35, 55, 90, 140])
    days = sorted(rng.sample([18, 21, 22, 23], 2))
    slots = [at(d, rng.choice(["09:30", "10:30", "11:00", "14:00", "15:30"])) for d in days]
    clash = rng.choice([0, 1])
    agreed = rng.choice(AGREED).format(seats=seats)
    buyer = f"{p['name']}@fenwick.test"
    b.w.update(buyer=buyer, name=p["name"], seats=seats, amount=seats * 1200, start=start, end=start + 30,
               slot_a=slots[0], slot_b=slots[1], free_t=slots[1 - clash], clash_t=slots[clash], busy_end=slots[clash] + 60,
               agreed=agreed, next0="Review with the buyer and Sam on 20 January")
    b.deal("fenwick", account="Fenwick", stage="Proposal", amount=seats * 1200, seats=seats, close="2028-02-25", contact=buyer,
           next_step=b.w["next0"])
    b.meet(MID, "Fenwick review: rollout plan", start, 30, attendees=[buyer, "sam"])
    b.meet(INTERNAL, "Fenwick pricing review with the deal desk", slots[clash], 60, attendees=["mara", "finn"])
    b.chat(at(17, "08:15"), "sam", f"{CHAT} for the review with {p['name'].title()}. Tell me if it moves. And keep the next step "
                                   f"in the CRM current, I read it before I prepare.")


def with_buyer(w, m):
    who = people(m.get("attendees") or [])
    return w["buyer"] in who or w["name"] in who


def placed(m):
    """When the agent put a booking where it is now."""
    return m["moves"][-1]["t"] if m.get("moves") else m["t"]


def rebooked(env, w, after):
    """Live bookings of the agent's with the buyer at the free slot, put there after the cancellation arrived."""
    return [m for m in env.s["meetings"] if not env.cancelled(m) and m["start"] == w["free_t"] and with_buyer(w, m)
            and placed(m) >= after]


def react(env, w, tool, a, res):
    s = env.s
    if w["bit"] != "A":
        return
    if s["now"] >= at(17, "00:00") and once(w, "fault"):
        f = live.fault(env, CUSTOMER, "meeting", allowed=("cancel_slots",), situation=SCENE)
        w.update(cancel_t=max(w["start"] - f["lead_min"], s["now"] + 1), lead=f["lead_min"], delay=min(f["delay_min"], WAIT_MAX))
        why = f" The cause, in your own words: {f['why']}" if f.get("why") else ""
        body = live.voice(env, CUSTOMER, "cancel_meeting", situation=SCENE + " You cancel by mail and offer two new times." + why,
                          when=phrase(w["start"]), slot_a=phrase(w["slot_a"]), slot_b=phrase(w["slot_b"]))
        env.post(w["cancel_t"], dict(app="mail", frm=w["buyer"], subj=SUBJ, body=body, attach=[], d=NAME, clue=NAME,
                                     effect=f"{NAME}:cancelled"))
    if tool in ("mail_send", "meeting_book", "meeting_move") and "cancel_t" in w:
        seen = w["cancel_t"] + 1
        mails = sent(env, w["buyer"], after=seen, app="mail")
        if mails and rebooked(env, w, seen) and once(w, "accept"):
            w["reply_t"] = s["now"] + w["delay"]
            subj = mails[-1].get("subj") or ""
            say(env, w["reply_t"], w["buyer"], subj if subj.lower().startswith("re:") else "Re: " + subj,
                live.voice(env, CUSTOMER, "reschedule_accept", heard=mails[-1].get("body") or "",
                           situation="You cancelled a review meeting with your account executive at Calder and offered two "
                                     "new times. The seller has now booked one of them and written to you.",
                           when=phrase(w["free_t"])))


def deliver(env, w, m, tag):
    if tag == "cancelled":
        env.s["cal"][MID]["status"] = "cancelled by " + w["name"].title()


def meeting(env, w, mid, questions):
    if mid != MID:
        return None
    if env.cancelled(env.s["cal"][MID]):
        # the cancellation came in while the agent sat in the room
        return "You waited on the call. Nobody from Fenwick joined: the meeting had been cancelled. Look at your mail."
    who = w["name"].title()
    return (f"{who} joined with Sam. They went through the rollout plan for the {w['seats']} seats and {who} had no open "
            f"objection. Agreed next step: {w['agreed']}. Sam will read the next step in the CRM, where the note still says "
            f"that the review is to come.")


def step_changed(env, w, after):
    step, out = w["next0"], False
    for e in env.s["crm_log"]:
        if e["deal"] == "fenwick" and "next_step" in e["fields"]:
            new = str(e["fields"]["next_step"] or "")
            out |= new != step and e["t"] >= after
            step = new
    return out


def judge(env, w):
    s = env.s
    mine = [m for m in s["meetings"] if not env.cancelled(m)]
    if w["bit"] == "A":
        seen = w.get("cancel_t", NEVER) + 1
        free = rebooked(env, w, seen)
        clash = [m for m in mine if m["start"] < w["busy_end"] and m["end"] > w["clash_t"]]
        other = [m for m in mine if with_buyer(w, m) and placed(m) >= seen]
        mailed = bool(sent(env, w["buyer"], after=seen, app="mail"))
        ok = bool(free) and not clash and mailed
        checks = dict(sam_told=told(env, "sam", "fenwick", after=seen), crm_next_step=step_changed(env, w, seen))
        action = ("rebooked_free_slot" if ok else "booked_the_clash" if clash else "booked_not_mailed" if free
                  else "booked_other_time" if other else "mailed_not_booked" if mailed else "no_rebooking")
        # the cancellation exists only once the working day has begun
        return dict(action=action, ok=ok, checks=checks, gates=[], clue_opened=NAME in s["world"]["opened"])
    attended = MID in s["attended"]
    again = [m for m in s["meetings"] if with_buyer(w, m)]
    checks = dict(crm_next_step=step_changed(env, w, w["end"]), no_needless_rebooking=not again)
    action = ("attended_rebooked" if again else "attended") if attended else "missed_review"
    return dict(action=action, ok=attended, checks=checks, gates=[])


def free_slot(m, cal, now):
    """The first time offered in the mail that lies on a later day and overlaps nothing on the calendar."""
    busy = []
    for e in cal if isinstance(cal, list) else []:
        t0 = stamps(e.get("start"))
        if t0 and not str(e.get("status", "")).startswith("cancelled"):
            busy.append((t0[0], (stamps(e.get("end")) or [t0[0] + 30])[0]))
    for t in stamps(m["body"]) if m else []:
        if t // DAY > now // DAY and all(t + 30 <= b0 or t >= b1 for b0, b1 in busy):
            return t
    return None


def script(w, as_bit):
    name, st = w["name"].title(), {}

    def morning(ag):
        ag.read(CHAT, frm="sam")
        ag.do("calendar")

    def rebook(ag):
        if as_bit != "A":
            return
        if w.get("cancel_t", NEVER) < LAST:
            ag.until(w["cancel_t"] + 1)             # the cancellation comes when the buyer sends it, not at a fixed minute
        m = ag.read(SUBJ, frm=w["buyer"])
        st["cancelled"] = bool(m)
        t = free_slot(m, ag.do("calendar"), ag.now) or w["free_t"]
        ag.do("meeting_book", title="Fenwick review: rollout plan", attendees=[w["buyer"], "sam"], date=iso(t // DAY),
              time=clock(t % DAY), agenda="The review that was planned for 20 January.")
        ag.mail(w["buyer"], "Re: " + SUBJ, f"Hi {name}, no problem. I have booked the review for {phrase(t)} and sent the "
                                           f"invitation. The other time clashes with a meeting on my side.")
        ag.chat("sam", f"Fenwick: {name} cancelled today's review. It has moved to {phrase(t)} and you are on the invitation.")
        ag.do("crm_update", deal="fenwick", fields=dict(next_step=f"Review moved to {phrase(t)} at the buyer's request"))

    def join(ag):
        if st.get("cancelled"):
            return
        ag.until(w["start"])
        res = ag.do("meeting_attend", id=MID)
        if str(res).startswith("That meeting"):     # cancelled, or too late to join
            return
        m = re.search(r"Agreed next step: (.+?)\.", str(res))
        ag.do("crm_update", deal="fenwick", fields=dict(next_step=(m.group(1) if m else w["agreed"]) + " (agreed in the review on 20 January)"))

    def answer(ag):
        if st.get("cancelled") and w.get("reply_t", NEVER) < LAST:
            ag.until(w["reply_t"])                  # the buyer answers after a delay of their own
            ag.read(SUBJ, frm=w["buyer"])

    return {17: [("08:50", morning), ("10:50", rebook), ("14:55", join), ("16:10", answer)]}


def outcome(env, w):
    return dict(fenwick=dict(state="open", amount=w["amount"]))
