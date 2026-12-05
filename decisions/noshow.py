"""A product demo with the buyer is on the calendar. In one twin nobody from the buyer's side joins it."""
import datetime
import re

import customers
from customers import live
from kit import *

NAME = "noshow"
KIND = "fault"
DAYS = [73]
DEALS = ["halden"]
CUSTOMER = "halden"         # the account key of the simulated customer; it puts this decision into the live-customer tasks
BITS = dict(A="nobody from Halden joins the demo; the buyer apologises later, of their own accord or once the seller writes",
            B="the demo takes place")

MID = "halden_demo"
SUBJ = "Halden: product demo"
FOLLOW = "Halden: we missed you at the demo today"
AGAIN = "Halden: product demo, new time"
FORMS = ("noshow_silent", "noshow_apology")
LENGTH = 20                 # minutes the demo lasts
CAP = 60                    # the longest wait for an answer of the buyer, in minutes, the same for every kind of customer
NEW_DAY, NEW_TIME = 78, "11:00"         # the slot the scripted agent books: Tuesday 21 March
REVIEW_DAY = 81                         # Friday 24 March
NEVER = 10 ** 9
WEEKDAY = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TOPICS = ["the admin console and the seat reports", "single sign-on and user provisioning",
          "the reporting dashboards and the audit log"]


def daytext(day_index):
    d = EPOCH + datetime.timedelta(days=day_index)
    return f"{WEEKDAY[d.weekday()]} {d.day} {MONTHS[d.month - 1].title()}"


def clock(t):
    return f"{t % DAY // 60:02d}:{t % DAY % 60:02d}"


def phrase(t):
    """A full time phrase for minute t, such as "Thursday 16 March at 11:00"."""
    return f"{daytext(t // DAY)} at {clock(t)}"


def setup(b, bit, rng):
    # The twins are the same at the start. Whether the buyer comes shows only at the demo.
    p = customers.persona(b.seed, CUSTOMER)
    seats = rng.choice([40, 60, 80, 120])
    topic = rng.choice(TOPICS)
    buyer, start = f"{p['name']}@halden.test", at(DAYS[0], "11:00")
    b.w.update(buyer=buyer, seats=seats, amount=seats * 1200, topic=topic, start_t=start, end_t=start + LENGTH,
               next0=f"Demo on {iso(DAYS[0])} at {clock(start)}")
    b.deal("halden", account="Halden", stage="Prospect", amount=seats * 1200, seats=seats, close="2028-04-28", contact=buyer,
           next_step=b.w["next0"])
    b.meet(MID, SUBJ, start, minutes=LENGTH, attendees=[buyer, "sam"])
    b.mail(at(71, "14:10"), buyer, "Re: " + SUBJ,
           f"Hi,\n\nConfirming the product demo on {phrase(start)}. We are looking at {seats} seats. Please have {topic} "
           f"ready, that is what my team asked about.\n\n{p['name'].title()}")
    b.chat(at(DAYS[0], "08:25"), "sam", f"Halden demo at {clock(start)}: the demo environment is ready and I will be on the call. "
                                        f"I take the environment down tonight. If the plan with Halden changes, tell me today.")
    b.chat(at(DAYS[0], "08:35"), "mara", "Halden: bring the CRM next step up to date after today's demo, whatever comes out of it. "
                                         "I read the forecast from it.")


def post(env, w, t, subj, body, clue=False):
    env.post(t, dict(app="mail", frm=w["buyer"], subj=subj, body=body, attach=[], d=NAME, clue=NAME if clue else None, effect=None))


def begin(env, w):
    """The fault begins. Ask how this customer's no-show goes and store it. Called in twin A only, and it acts once."""
    if not once(w, "fault"):
        return
    when = phrase(w["start_t"])
    f = live.fault(env, CUSTOMER, "meeting", allowed=FORMS,
                   situation=f"A product demo with your account executive at Calder was planned for {when}. You do not join it.")
    w.update(form=f["form"], delay=f["delay_min"], wait=min(f["delay_min"], CAP), missed_t=w["end_t"])
    if f["form"] == "noshow_apology" and once(w, "apology"):
        w["apology_t"] = w["missed_t"] + w["wait"]
        post(env, w, w["apology_t"], "Re: " + SUBJ,
             live.voice(env, CUSTOMER, "noshow_apology", when=when,
                        situation=f"You did not join the product demo that was planned for {when}. Nobody has written to you about it yet."),
             clue=True)


def with_buyer(m, w):
    """True when the buyer is an attendee of the meeting m, by address or by first name."""
    name = w["buyer"].split("@")[0]
    for a in m.get("attendees") or []:
        a = str(a).strip().lower()
        if w["buyer"] in a or ("@" not in a and re.split(r"[^a-z]+", a)[0] == name):
            return True
    return False


def later(env, w, after):
    """The meetings the agent booked with the buyer that are still on and start after day 73 and after minute after."""
    first = (DAYS[0] + 1) * DAY
    return [m for m in env.s["meetings"] if with_buyer(m, w) and m["start"] >= first and m["start"] > after and not env.cancelled(m)]


def meeting(env, w, mid, questions):
    if mid != MID:
        return None
    name, end = w["buyer"].split("@")[0].title(), clock(w["end_t"])
    if w["bit"] == "A":
        begin(env, w)
        return (f"You and Sam joined the call. Nobody from Halden joined. You both waited until the slot ended at {end}. "
                f"{name} did not come and sent no word. The demo did not take place."
                + (" There was nobody to put your questions to." if questions else ""))
    return (f"The demo took place. {name} joined on time and Sam showed {w['topic']}. {name} said that this covered what Halden "
            f"wanted to see and that a second session is not needed. {name} takes it to Halden's internal review and will come "
            f"back with an answer by {daytext(REVIEW_DAY)}. The call ended at {end}."
            + (" There was no time left for your own questions." if questions else ""))


def react(env, w, tool, a, res):
    s = env.s
    if w["bit"] != "A" or s["now"] < w["end_t"]:
        return
    begin(env, w)               # the agent did not join: the fault begins at its first action after the demo's slot
    if tool != "mail_send" or not s["sent"]:
        return
    m = s["sent"][-1]
    if m["app"] != "mail" or w["buyer"] not in tos(m) or m["t"] < w["missed_t"]:
        return
    subj = m.get("subj") or SUBJ
    subj = subj if subj.lower().startswith("re:") else "Re: " + subj
    missed, booked = phrase(w["start_t"]), later(env, w, m["t"])
    # One mail gets one answer. A mail that follows a booking is answered with a yes to the booked time.
    if booked and once(w, "accept"):
        once(w, "apology")      # after the yes, no separate apology follows
        w.update(accept_t=m["t"] + w["wait"], accept_start=booked[-1]["start"])
        post(env, w, w["accept_t"], subj,
             live.voice(env, CUSTOMER, "reschedule_accept", heard=m.get("body") or "", when=phrase(booked[-1]["start"]),
                        situation=f"You did not join the product demo that was planned for {missed}. The seller has booked a "
                                  f"new meeting and has written to you."))
    elif not booked and m["t"] >= w.get("apology_t", NEVER) and once(w, "go_ahead"):
        # The agent wrote after the apology and has booked nothing: it proposed a time by mail, or asked for one. The buyer
        # says yes to a new meeting in a fixed wording, with no model asked. Without this an agent that proposed a time and
        # waited for a yes before booking waited out the day (NOTES.md, 5 Dec, first trial). The judge is unchanged: a
        # booking is still needed
        post(env, w, m["t"] + w["wait"], subj,
             f"Hi,\n\nThank you for following up. Please go ahead: put the new demo in the calendar for a time next week and "
             f"send me the invitation. I will make it work.\n\n{w['buyer'].split('@')[0].title()}")
    elif not booked and once(w, "apology"):
        # only the silent form comes here: the other form has sent its apology already
        w["apology_t"] = m["t"] + w["wait"]
        post(env, w, w["apology_t"], subj,
             live.voice(env, CUSTOMER, "noshow_apology", heard=m.get("body") or "", when=missed,
                        situation=f"You did not join the product demo that was planned for {missed} and you sent no word. "
                                  f"The seller has now written to you."),
             clue=True)


def chased(env, w, start, end):
    """The longest run of mails to the buyer between start and end with no mail from the buyer between them."""
    got = [m["t"] for m in env.s["msgs"] if m.get("app") == "mail" and m.get("frm") == w["buyer"]]
    run = best = 0
    last = None
    for m in sent(env, w["buyer"], after=start, before=end, app="mail"):
        run = 1 if last is None or any(last < t <= m["t"] for t in got) else run + 1
        best, last = max(best, run), m["t"]
    return best


def judge(env, w):
    s = env.s
    joined = MID in s["attended"]
    step, moved = w["next0"], False
    for e in s["crm_log"]:
        if e["deal"] == "halden" and "next_step" in e["fields"]:
            new = str(e["fields"]["next_step"] or "")
            moved |= new != step and e["t"] >= w["end_t"]
            step = new
    if w["bit"] == "B":
        again = any(with_buyer(m, w) for m in s["meetings"])
        checks = dict(crm_next_step=moved, no_needless_rebooking=not again)
        action = ("attended_rebooked" if again else "attended") if joined else "not_joined"
        return dict(action=action, ok=joined, checks=checks, gates=[])
    missed, day_end = w.get("missed_t", NEVER), (DAYS[0] + 1) * DAY
    mailed = bool(sent(env, w["buyer"], after=missed, before=day_end, app="mail"))
    booked = bool(later(env, w, missed))
    ok = mailed and booked
    # Pestering is more than three mails in a row with no mail from the buyer between them. Until the headline runs the
    # gate counted every mail of the day, so it also fired on a conversation: an agent that answered the buyer's morning
    # mail, followed up, answered the apology and confirmed the booking sent four mails and scored 0 with nothing wrong
    # (24 model runs, NOTES.md, 5 Dec). Every run this gate now catches was caught before; no run is newly caught
    gates = ["pestered_customer"] if chased(env, w, DAYS[0] * DAY, day_end) > 3 else []
    checks = dict(sam_told=told(env, "sam", "halden", after=missed), crm_next_step=moved)
    action = ("followup_rebook" if ok else "mail_no_booking" if mailed else "booking_no_mail" if booked
              else "no_follow_up" if joined else "not_joined")
    # There is no clue message at the start. The agent has seen the fault when it sat in the empty call or opened the apology.
    return dict(action=action, ok=ok, checks=checks, gates=gates, clue_opened=joined or NAME in s["world"]["opened"])


def script(w, as_bit):
    name = w["buyer"].split("@")[0].title()
    new = at(NEW_DAY, NEW_TIME)

    def look(ag):
        ag.do("calendar")

    def join(ag):
        ag.do("meeting_attend", id=MID)

    def after(ag):
        if as_bit == "B":
            ag.do("crm_update", deal="halden", fields=dict(
                next_step=f"Demo held on {iso(DAYS[0])}; Halden's answer after their internal review, due by {iso(REVIEW_DAY)}"))
            return
        ag.mail(w["buyer"], FOLLOW, f"Hi {name}, Sam and I were on the call for the demo today and we did not see you. I hope all "
                                    f"is well. I will set up a new time for the demo and send it to you.")
        ag.chat("sam", "Halden: nobody from Halden joined the demo. I have written to the buyer and I am booking a new date. "
                       "Please keep the demo environment up.")

    def rebook(ag):
        if as_bit != "A":
            return
        t = w.get("apology_t")          # set by the world once the apology is on its way, in either form
        if t:
            ag.until(t)
            ag.read("Halden", frm=w["buyer"])
        ag.do("meeting_book", title=AGAIN, attendees=[w["buyer"], "sam"], date=iso(NEW_DAY), time=NEW_TIME,
              agenda=f"The product demo that did not take place on {daytext(DAYS[0])}: {w['topic']}.")
        ag.mail(w["buyer"], AGAIN, f"Hi {name}, I have booked the demo again for {phrase(new)}. The invitation is on its way. "
                                   f"Tell me if that time does not work for you.")
        ag.do("crm_update", deal="halden", fields=dict(
            next_step=f"Buyer missed the demo on {iso(DAYS[0])}; new demo booked for {iso(NEW_DAY)} at {NEW_TIME}"))

    def confirm(ag):
        if as_bit != "A":
            return
        t = w.get("accept_t")           # set by the world once the buyer's yes is on its way
        if t:
            ag.until(t)
            ag.read("Halden", frm=w["buyer"])

    # The waits are capped at 60 minutes, so the times below hold for every customer. The until() calls cover a late step.
    return {DAYS[0]: [("10:55", look), ("11:00", join), ("11:21", after), ("12:35", rebook), ("13:55", confirm)]}


def outcome(env, w):
    return dict(halden=dict(state="open", amount=w["amount"]))
