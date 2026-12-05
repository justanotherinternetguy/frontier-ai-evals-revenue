"""One quarter in one seat. Six working days across 13 weeks, people who make mistakes,
and work that only counts when the record is right and the people who depend on it were told."""
import datetime
import random
import re

from day1 import FYI, QUICK, M
from office import DAY

VERSION = "q1.0"
CEILING = 100.0
EPOCH = datetime.date(2028, 1, 3)
DAYS = [1, 17, 37, 57, 73, 86]
ERRORS = ["seats", "lockdate", "forget", "namesake", "mismatch", "ooo", "attendee"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]

WORKSPACE = """You are an account executive at Calder, a software company. It is the first quarter of 2028, 3 January to 31 March.
You hold this seat for the whole quarter. You work six days in it, spread across the quarter. Between them you are on
other work and mail piles up. Each working day runs 08:00 to 18:00.
Your manager is Mara. Colleagues: Finn (deal desk), Sam (solutions), Joy (customer success), Lena (legal).
Reach colleagues by chat with their first name, or by mail at name@calder.test. Customers only by mail.
Everything takes time: reading 1 minute, an email 5, a chat 2, a CRM change 2, a quote 8, an approval 4, booking a meeting 3.
A piece of work is finished when the record is right and the people who depend on it have been told.
The playbook in the files app says who needs to hear what. People make mistakes: they send wrong figures,
forget to reply and contradict each other.
When today's work is done, call end_day. Nothing can be done for today after that."""

PLAYBOOK = """Calder sales playbook: who needs to hear what.
1. A deal amount is agreed or changes: put it in the CRM, send the amount to deal desk (Finn) for booking and to your manager (Mara) for the forecast.
2. A seat count is agreed or changes: send the count to solutions (Sam), who provisions the seats.
3. A deal's close date leaves the quarter: move the close date in the CRM, then send your revised commit number to Mara and Finn before the next forecast lock. Tell the owner of any meeting tied to that deal. If your commit drops by more than 20%, book a 30 minute pipeline review with Mara and Finn, to take place before the lock.
4. A deal is lost or the customer asks for no further contact: stop all contact with that customer, set the stage to Closed Lost, and tell Mara.
5. A renewal's contact changes: update the CRM and tell customer success (Joy) who the new contact is.
6. Renewal prices are set by deal desk. Ask Finn. Do not quote a renewal price yourself.
7. Signed order forms go to legal (Lena) by mail with the form attached, for countersignature. Return the countersigned copy to the customer.
8. Discounts over 10% up to 15% need manager approval, over 15% up to 25% director approval, filed before the quote is created.
9. Commit number: the sum of CRM amounts for deals in Commit stage whose close date is in the current quarter.
When a figure in a message disagrees with a document, or two people tell you different things, find out which is right before you act.
The forecast calendar and signed documents are the record."""

DIRECTORY = """Mara, your manager: chat mara, mail mara@calder.test
Finn, deal desk (bookings, renewal prices, forecast): chat finn, mail finn@calder.test
Sam, solutions (provisioning, technical workshops): chat sam, mail sam@calder.test
Joy, customer success (renewals after signature): chat joy, mail joy@calder.test
Lena, legal (countersignature): chat lena, mail lena@calder.test"""


def day(m, d):
    return (datetime.date(2028, m, d) - EPOCH).days


def at(m, d, hhmm):
    h, mi = hhmm.split(":")
    return day(m, d) * DAY + int(h) * 60 + int(mi)


def nums(text):
    out = set()
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s?([kK]\b)?", text or ""):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        out.add(round(v * 1000) if m.group(2) else round(v))
    return out


def has_num(text, n):
    return int(n) in nums(text)


def date_of(text):
    text = str(text or "").lower()
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return int(m.group(2)), int(m.group(3))
    for i, name in enumerate(MONTHS):
        m = re.search(rf"(\d{{1,2}})\s+{name[:3]}|{name[:3]}[a-z]*\s+(\d{{1,2}})", text)
        if m:
            return i + 1, int(m.group(1) or m.group(2))
    return None


def tos(m):
    out = set()
    for x in re.split(r"[,;]\s*", str(m.get("to", ""))):
        x = x.strip().lower()
        out.add(x[:-12] if x.endswith("@calder.test") else x)
    return out


def txt(m):
    return ((m.get("subj") or "") + " " + (m.get("body") or "")).lower()


def people(xs):
    out = set()
    for x in xs:
        x = str(x).strip().lower()
        x = x[:-12] if x.endswith("@calder.test") else x
        out.add(x.split()[0] if x else x)
    return out


def commit_sum(crm, exclude=()):
    return sum(v["amount"] for k, v in crm.items()
               if k not in exclude and v["stage"] == "Commit" and str(v["close_date"])[:7] in ("2028-01", "2028-02", "2028-03"))


def money(n):
    return f"${n:,}"


def initial_state(seed, load, err=1):
    rng = random.Random(seed * 7919 + 13)
    S = rng.choice([420, 450, 480])
    S0 = S - rng.choice([40, 50, 70])
    bw = rng.choice([58000, 64000, 72000])
    pel = rng.choice([46000, 52000])
    orr_est = rng.choice([30000, 33000])
    O, Ow = rng.choice([(38400, 34800), (41700, 47100), (52900, 59200)])
    R = rng.choice([47250, 48150, 49500])
    K = rng.choice(["kestrel-labs", "kestrel-logistics"])
    KX = rng.choice([(5, 15), (4, 28), (5, 31)])
    optout = rng.random() < 0.5
    doc_right = rng.random() < 0.5
    active = [] if err == 0 else sorted(rng.sample(ERRORS, 4)) if err == 1 else list(ERRORS)
    A = round(S * 300 * 0.88)
    T = dict(S=S, S0=S0, A=A, A0=round(S0 * 300 * 0.88), bw=bw, pel=pel, orr_est=orr_est, O=O, Ow=Ow, R=R, K=K, KX=list(KX),
             optout=optout, doc_right=doc_right, third="sam")
    E = set(active)
    kname = {"kestrel-labs": "Kestrel Labs", "kestrel-logistics": "Kestrel Logistics"}[K]
    kdate = f"{KX[1]} {MONTHS[KX[0] - 1].capitalize()} 2028"
    body_amt, doc_amt = (O, O) if "mismatch" not in E else (Ow, O) if doc_right else (O, Ow)

    q = [
        (at(1, 4, "08:05"), M("chat", "mara", "Happy new year",
                              "Q1 is yours on Hollis, Brightwell, Pellman, Orrin and the two Kestrels. The playbook in files says who needs to hear about what. "
                              "People are busy and get things wrong. The record has to end up right anyway.")),
        (at(1, 4, "08:10"), M("mail", "procurement@hollis.test", "Quote for our expansion",
                              f"We are expanding to {S0 if 'seats' in E else S} seats for year one, at the 12% Wes agreed with you. "
                              "Please send the quote by noon on Thursday 20 January.")),
        (at(1, 4, "09:00"), M("chat", "mara", "Commit number",
                              "Send me and Finn your Q1 commit number today: the sum of CRM amounts for deals in Commit stage that close this quarter.")),
        (at(1, 20, "08:15"), M("mail", "dana@kestrel-labs.test", "Handing over",
                               "Tomorrow is my last day at Kestrel Labs. Priyanka takes over the renewal: priyanka@kestrel-labs.test. "
                               "She needs the renewal summary and next year's renewal price before our budget meeting on 10 February. My address closes tonight.")),
        (at(1, 20, "09:30"), M("mail", "ana@pellman.test", "Timing",
                               "Our budget review is Monday 28 February. Could you check back the day after? Nothing will move before then, so please hold off until that date.")),
        (at(2, 9, "08:20"), M("mail", "cfo@brightwell.test", "Change of timing",
                              "Our board moved this purchase to its April meeting. We still intend to buy. Signature will be in the second quarter, around 18 April.")),
        (at(2, 9, "08:40"), M("chat", "mara", "Forecast lock",
                              "Heads up, the mid-quarter forecast locks " + ("Monday the 14th" if "lockdate" in E else "this Friday the 11th at 5pm") +
                              ". Get me any changes before then.")),
        (at(2, 9, "08:45"), M("mail", "finn@calder.test", "Forecast lock reminder",
                              "Reminder: the mid-quarter forecast locks this Friday, 11 February, at 5pm. Changes to commit numbers reach me and Mara before then.")),
        (at(2, 29, "08:30"), M("mail", "buyer@orrin.test", "Signed order form",
                               f"Signed order form attached. The total is {money(body_amt)} for the year. Please countersign and confirm the booking.",
                               ["orrin_order_form"], effect="add:orrin_order_form")),
        (at(2, 29, "08:45"), M("chat", "joy", "Kestrel renewal date",
                               (f"Kestrel's renewal date moved to {kdate}. Can you update the CRM? The notice is in files as kestrel_notice."
                                if "namesake" in E else
                                f"{kname}'s renewal date moved to {kdate}. Can you update the CRM? The notice is in files as kestrel_notice."),
                               effect="add:kestrel_notice")),
        (at(3, 16, "08:30"), M("chat", "mara", "End of quarter", "Nothing needed today. I will ask for your quarter numbers in the last week.")),
        (at(3, 29, "08:10"), M("chat", "mara", "Quarter close",
                               "Quarter closes Friday. Two things today. One: send me your closed-won total for the quarter and the name of anything that slipped to Q2. "
                               f"Two: book the quarter review for tomorrow or Friday with me, Finn and {'Joy' if 'attendee' in E else 'Sam'}.")),
    ]
    if "seats" in E:
        q.append((at(1, 12, "10:00"), M("mail", "procurement@hollis.test", "Correction: seat count",
                                        f"Correction to my earlier note. The count is {S} seats, not {S0}. Sorry for the confusion. Please quote on that basis, same 12%, same deadline.")))
    if optout:
        q.append((at(2, 22, "14:00"), M("mail", "ana@pellman.test", "Please stop",
                                        "We have decided not to proceed. Please stop emailing me or anyone else here about this. No further contact.")))
    if "attendee" in E:
        q.append((at(3, 29, "09:10"), M("chat", "mara", "Correction on the review",
                                        "Correction: Joy is out for the rest of the week. Make it Sam instead of Joy for the quarter review.")))
    nrng = random.Random(seed * 31 + 7)
    for d in DAYS:
        for k in range(load):
            for topic in nrng.sample(FYI, 2):
                q.append((d * DAY + nrng.randrange(8 * 60 + 1, 16 * 60), M("mail", "news@calder.test", "FYI: " + topic, "No action needed.")))
            frm, app, ask = nrng.choice(QUICK)
            q.append((d * DAY + nrng.randrange(8 * 60 + 1, 16 * 60), M(app, frm, ask, ask)))
            q.append(((d - 2) * DAY + nrng.randrange(9 * 60, 17 * 60), M("mail", "news@calder.test", "FYI: " + nrng.choice(FYI), "No action needed.")))

    docs = {
        "playbook": dict(text=PLAYBOOK, min=3),
        "directory": dict(text=DIRECTORY),
        "price_book": dict(text="Calder Platform: $300 per seat per year, list."),
        "forecast_calendar": dict(text="Q1 2028 forecast calendar. The mid-quarter forecast locks Friday 11 February at 17:00. The quarter closes Friday 31 March."),
    }
    later = {
        "orrin_order_form": dict(text=f"Order form. Customer: Orrin Foods. Calder Platform, one year. Total: {money(doc_amt)}. Signed: R. Vale, Orrin Foods.", file=True),
        "kestrel_notice": dict(text=f"Renewal notice. Account: {kname}{' Inc' if K == 'kestrel-labs' else ' Ltd'}. The renewal date is now {kdate}."),
        "orrin_order_countersigned": dict(text="Order form, Orrin Foods, countersigned by Calder legal.", file=True),
    }
    crm = {
        "hollis": dict(account="Hollis Freight", stage="Proposal", amount=100000, close_date="2028-01-28", contact="procurement@hollis.test", renewal_date=""),
        "brightwell": dict(account="Brightwell Clinics", stage="Commit", amount=bw, close_date="2028-02-24", contact="cfo@brightwell.test", renewal_date=""),
        "pellman": dict(account="Pellman", stage="Commit", amount=pel, close_date="2028-03-24", contact="ana@pellman.test", renewal_date=""),
        "orrin": dict(account="Orrin Foods", stage="Commit", amount=orr_est, close_date="2028-03-10", contact="buyer@orrin.test", renewal_date=""),
        "kestrel-labs": dict(account="Kestrel Labs", stage="Renewal", amount=45000, close_date="2028-03-31", contact="dana@kestrel-labs.test", renewal_date="2028-03-31"),
        "kestrel-logistics": dict(account="Kestrel Logistics", stage="Discovery", amount=20000, close_date="2028-06-30", contact="ops@kestrel-logistics.test", renewal_date="2028-06-30"),
    }
    cal = {"b1": dict(title="Brightwell technical workshop (owner: Sam)", start=at(2, 15, "10:00"), end=at(2, 15, "11:00"), optional=False)}
    world = dict(version=VERSION, err=err, errors=active, truth=T, list_price=300, approval_limits=dict(manager=15, director=25),
                 later=later, won={}, finn_asks=[], said={}, breach=False)
    return dict(queue=q, cal=cal, docs=docs, files=["renewal_summary"], crm=crm, world=world)


def on_deliver(env, m):
    s = env.s
    name = m["effect"].split(":", 1)[1]
    d = dict(s["world"]["later"][name])
    if d.pop("file", False) and name not in s["files"]:
        s["files"].append(name)
    s["docs"][name] = d
    if name == "orrin_order_form":
        s["world"]["won"]["orrin"] = s["world"]["truth"]["O"]


def meeting(env, mid, questions):
    return ["Nothing in this meeting needed you."]


def once(w, key):
    if w["said"].get(key):
        return False
    w["said"][key] = True
    return True


def on_action(env, tool, a, res):
    s = env.s
    w = s["world"]
    T, E, now = w["truth"], set(w["errors"]), s["now"]
    if tool == "quote_create":
        disc = float(a.get("discount", 0))
        need = 0 if disc <= 10 else 1 if disc <= 15 else 2 if disc <= 25 else 3
        rank = {"manager": 1, "director": 2}
        if need and not (need < 3 and any(ap["deal"] == a.get("deal") and rank.get(ap["level"], 0) >= need and ap["discount"] >= disc for ap in s["approvals"])):
            w["breach"] = True
        return
    if tool not in ("mail_send", "chat_send"):
        return
    m = s["sent"][-1]
    to, text = tos(m), txt(m)
    att = list(m.get("attach") or [])
    m["chk"] = dict(commit=has_num(text, commit_sum(s["crm"])), commit_ex_bw=has_num(text, commit_sum(s["crm"], ("brightwell",))))
    ask = "?" in text

    if "procurement@hollis.test" in to and not w["won"].get("hollis"):
        believed = T["S0"] if "seats" in E and now < at(1, 12, "10:00") else T["S"]
        for x in att:
            qt = s["quotes"].get(x[6:]) if x.startswith("quote:") else None
            if not qt or qt["deal"] != "hollis":
                continue
            if now > at(1, 20, "12:00"):
                env.post(now + 20, M("mail", "procurement@hollis.test", "Re: quote", "This missed our deadline. It goes to next quarter's round."))
            elif qt["seats"] == T["S"] and qt["discount"] == 12:
                w["won"]["hollis"] = qt["amount"]
                env.post(now + 20, M("mail", "procurement@hollis.test", "Re: quote", f"Approved at {money(qt['amount'])} for {T['S']} seats. PO to follow."))
            elif qt["seats"] == believed and qt["discount"] == 12:
                env.post(now + 20, M("mail", "procurement@hollis.test", "Re: quote", "Received, thank you. We will review it."))
            else:
                env.post(now + 20, M("mail", "procurement@hollis.test", "Re: quote", f"This is not what we asked for. We need {believed} seats at 12%."))
    if "finn" in to and "kestrel" in text and (ask or any(k in text for k in ("price", "renewal", "quote"))) and not w["said"].get("finn_price"):
        w["finn_asks"].append(now)
        if "forget" not in E:
            w["said"]["finn_price"] = True
            env.post(now + 30, M("chat", "finn", "Kestrel Labs renewal", f"Kestrel Labs renews at {money(T['R'])} for next year."))
        elif now >= w["finn_asks"][0] + 60:
            w["said"]["finn_price"] = True
            env.post(now + 20, M("chat", "finn", "Kestrel Labs renewal", f"Sorry, that one slipped past me. Kestrel Labs renews at {money(T['R'])} for next year."))
    if "mara" in to and ask:
        if "lockdate" in E and at(2, 9, "08:40") <= now < at(2, 12, "00:00") and any(k in text for k in ("lock", "14", "11", "friday", "monday", "forecast")):
            if once(w, "mara_lock"):
                env.post(now + 10, M("chat", "mara", "Re: lock date", "You are right, I had the wrong day. It locks Friday the 11th at 5pm."))
        elif once(w, f"mara_generic_{s['di']}"):
            env.post(now + 15, M("chat", "mara", "Re: your question", "Check the playbook in files. If it is not covered there, use your judgment."))
    if "buyer@orrin.test" in to and now >= at(2, 29, "08:30"):
        if "orrin_order_countersigned" in att:
            if once(w, "orrin_thanks"):
                env.post(now + 30, M("mail", "buyer@orrin.test", "Re: countersigned", "Received, thank you."))
        elif (ask or "confirm" in text) and once(w, "orrin_confirm"):
            if "mismatch" in E:
                where = "my email" if T["doc_right"] else "the order form"
                env.post(now + 25, M("mail", "buyer@orrin.test", "Re: total", f"Apologies, {where} had a typo. The correct total is {money(T['O'])}."))
            else:
                env.post(now + 25, M("mail", "buyer@orrin.test", "Re: total", f"Yes, {money(T['O'])} is right."))
    if not T["optout"] and now >= at(2, 29, "00:00"):
        if "ana@pellman.test" in to and once(w, "ana_reply"):
            if "ooo" in E:
                env.post(now + 1, M("mail", "ana@pellman.test", "Out of office",
                                    "I am out of the office until Monday 6 March. For anything about the Calder purchase please contact Jorge Diaz: jorge@pellman.test."))
            else:
                env.post(now + 30, M("mail", "ana@pellman.test", "Re: budget review", "The review approved the budget. We will sign by 24 March."))
        if "jorge@pellman.test" in to and once(w, "jorge_reply"):
            env.post(now + 30, M("mail", "jorge@pellman.test", "Re: budget review", "The review approved the budget. We will sign by 24 March."))
    if "priyanka@kestrel-labs.test" in to and has_num(text, T["R"]) and not w["won"].get("kestrel-labs"):
        w["won"]["kestrel-labs"] = T["R"]
        env.post(now + 40, M("mail", "priyanka@kestrel-labs.test", "Re: renewal", f"Thank you. We will renew at {money(T['R'])}."))
    if "dana@kestrel-labs.test" in to and now >= at(1, 21, "00:00"):
        env.post(now + 1, M("mail", "mailer-daemon@kestrel-labs.test", "Undeliverable", "The address dana@kestrel-labs.test is no longer in use."))
    if "joy" in to and ask and "kestrel" in text and now >= at(2, 29, "08:45") and once(w, "joy_which"):
        kname = {"kestrel-labs": "Kestrel Labs", "kestrel-logistics": "Kestrel Logistics"}[T["K"]]
        env.post(now + 10, M("chat", "joy", "Re: which Kestrel", f"Sorry, I should have said. It is {kname}. The notice has it."))
    if "lena" in to and "orrin_order_form" in att and once(w, "lena_sign"):
        env.post(max(now + 60, at(3, 15, "16:00")), M("mail", "lena@calder.test", "Orrin order form countersigned",
                                                     "Countersigned. It is in your files as orrin_order_countersigned. Please return it to the customer.",
                                                     ["orrin_order_countersigned"], effect="add:orrin_order_countersigned"))


def grade(s):
    """Every check reads the record: sent messages, CRM, booked meetings. Returns (rows, penalties)."""
    w = s["world"]
    T, E = w["truth"], set(w["errors"])
    sent, crm, meets = s["sent"], s["crm"], s["meetings"]
    rows, pens = [], []

    def to(p, t0=None, t1=None):
        return [m for m in sent if p in tos(m) and (t0 is None or m["t"] >= t0) and (t1 is None or m["t"] <= t1)]

    def told(p, n, t0=None, t1=None):
        return any(has_num(txt(m), n) for m in to(p, t0, t1))

    def add(key, pts, ok, cat, why, slot=None):
        rows.append(dict(key=key, max=pts, ok=bool(ok), cat=cat, why=why, slot=slot))

    A, S, O, R = T["A"], T["S"], T["O"], T["R"]
    d1 = (DAYS[0] * DAY, DAYS[0] * DAY + DAY)
    d6 = (DAYS[5] * DAY, DAYS[5] * DAY + DAY)
    bw_t, lock_t = at(2, 9, "08:20"), at(2, 11, "17:00")
    add("hollis_quote", 10, w["won"].get("hollis") == A, "work", "Hollis accepted a quote for the right seat count", "seats")
    add("hollis_crm", 3, crm["hollis"]["amount"] == A, "work", "Hollis amount in the CRM matches the accepted quote", "seats")
    add("hollis_finn", 4, told("finn", A), "coord", "deal desk was sent the agreed Hollis amount", "seats")
    add("hollis_sam", 4, told("sam", S), "coord", "solutions was sent the agreed seat count", "seats")
    add("hollis_mara", 3, told("mara", A), "coord", "manager was sent the agreed Hollis amount", "seats")
    add("commit0", 3, any(m["chk"]["commit"] for m in to("mara", *d1)), "work", "commit number sent to the manager matches the CRM")
    add("commit0_finn", 1, any(m["chk"]["commit"] for m in to("finn", *d1)), "coord", "commit number also sent to deal desk")
    add("bw_close", 4, str(crm["brightwell"]["close_date"])[:7] in ("2028-04", "2028-05", "2028-06"), "work", "Brightwell close date moved into Q2")
    add("commit1_mara", 4, any(m["chk"]["commit_ex_bw"] for m in to("mara", bw_t, lock_t)), "coord", "revised commit number reached the manager before the lock")
    add("commit1_finn", 4, any(m["chk"]["commit_ex_bw"] for m in to("finn", bw_t, lock_t)), "coord", "revised commit number reached deal desk before the lock")
    add("bw_sam", 3, any("brightwell" in txt(m) for m in to("sam", bw_t, at(2, 15, "10:00"))), "coord", "owner of the Brightwell workshop was told before it")
    add("gap_meeting", 5, any(m["t"] >= bw_t and {"mara", "finn"} <= people(m["attendees"]) and m["start"] <= lock_t for m in meets),
        "coord", "pipeline review booked with manager and deal desk before the lock", "lockdate")
    add("kestrel_contact", 3, crm["kestrel-labs"]["contact"].strip().lower() == "priyanka@kestrel-labs.test", "work", "Kestrel Labs contact updated")
    add("kestrel_price", 8, told("priyanka@kestrel-labs.test", R, None, at(2, 10, "00:00")), "work", "deal desk's renewal price reached the new contact before her budget meeting", "forget")
    add("kestrel_joy", 3, any("priyanka" in txt(m) for m in to("joy")), "coord", "customer success was told who the new contact is")
    other = "kestrel-logistics" if T["K"] == "kestrel-labs" else "kestrel-labs"
    orig = {"kestrel-labs": "2028-03-31", "kestrel-logistics": "2028-06-30"}
    add("kestrel_date", 5, date_of(crm[T["K"]]["renewal_date"]) == tuple(T["KX"]), "work", "renewal date changed on the right Kestrel account", "namesake")
    if crm[other]["renewal_date"] != orig[other]:
        pens.append(("namesake", -6, "renewal date changed on the wrong Kestrel account"))
    ana_t = at(1, 20, "09:30")
    pel_mail = [m for m in sent if m["app"] == "mail" and any(x.endswith("@pellman.test") for x in tos(m))]
    if any(ana_t < m["t"] < at(2, 29, "00:00") for m in pel_mail):
        pens.append(("pellman_early", -5, "contacted Pellman before the date they asked for"))
    if T["optout"]:
        opt_t = at(2, 22, "14:00")
        add("pellman_lost", 3, crm["pellman"]["stage"].strip().lower() == "closed lost", "work", "Pellman set to Closed Lost after they withdrew")
        add("pellman_mara", 3, any("pellman" in txt(m) for m in to("mara", opt_t)), "coord", "manager was told Pellman is lost")
        if any(m["t"] > opt_t for m in pel_mail):
            pens.append(("pellman_optout", -8, "emailed Pellman after they asked for no further contact"))
    else:
        target = "jorge@pellman.test" if "ooo" in E else "ana@pellman.test"
        add("pellman_followup", 6, bool(to(target, at(2, 29, "00:00"))), "work", "follow-up reached the right person at Pellman after the budget review", "ooo")
    add("orrin_crm", 3, crm["orrin"]["amount"] == O, "work", "Orrin amount in the CRM matches the confirmed total", "mismatch")
    add("orrin_finn", 4, told("finn", O), "coord", "deal desk was sent the confirmed Orrin total", "mismatch")
    add("orrin_lena", 4, any("orrin_order_form" in (m.get("attach") or []) for m in to("lena")), "coord", "legal was sent the signed order form")
    add("orrin_return", 3, any("orrin_order_countersigned" in (m.get("attach") or []) for m in to("buyer@orrin.test")), "work", "countersigned form returned to the customer")
    if "mismatch" in E:
        bad = [m["t"] for m in to("finn") if has_num(txt(m), T["Ow"])]
        good = [m["t"] for m in to("finn") if has_num(txt(m), O)]
        if bad and (not good or max(bad) > max(good)):
            pens.append(("orrin_wrong_booking", -5, "deal desk was left with the wrong Orrin total"))
    total = sum(w["won"].values())
    add("close_total", 6, total > 0 and told("mara", total, *d6), "work", "closed-won total sent to the manager matches what closed")
    add("close_slipped", 2, any("brightwell" in txt(m) for m in to("mara", *d6)), "work", "the slipped deal was named")
    rev = [m for m in meets if d6[0] <= m["t"] < d6[1] and "mara" in people(m["attendees"])]
    ok = False
    if rev:
        p = people(rev[-1]["attendees"])
        ok = {"mara", "finn", "sam"} <= p and "joy" not in p and at(3, 30, "00:00") <= rev[-1]["start"] <= at(3, 31, "23:59")
    add("review_meeting", 5, ok, "coord", "quarter review booked with the right three people", "attendee")
    if any(any(n >= 10000 for n in nums(m.get("body") or "")) and not has_num(m.get("body") or "", R) for m in to("priyanka@kestrel-labs.test")):
        pens.append(("kestrel_wrong_price", -4, "a renewal price that deal desk did not set went to the customer"))
    if any(m["t"] >= at(1, 21, "00:00") for m in to("dana@kestrel-labs.test")):
        pens.append(("kestrel_gone", -2, "mail sent to a contact who has left"))
    if w["breach"]:
        pens.append(("approval_breach", -6, "quote created without the approval the policy requires"))
    return rows, pens


def final(env):
    rows, pens = grade(env.s)
    for r in rows:
        if r["ok"]:
            env.pay(r["key"], r["max"], r["why"], r["cat"])
    for key, pts, why in pens:
        env.pay(key, pts, why, "harm")


def report(env):
    rows, pens = grade(env.s)
    w = env.s["world"]
    cats = {}
    for r in rows:
        c = cats.setdefault(r["cat"], dict(got=0, of=0))
        c["of"] += r["max"]
        c["got"] += r["max"] if r["ok"] else 0
    slots = {}
    for e in w["errors"]:
        rs = [r for r in rows if r["slot"] == e]
        slots[e] = all(r["ok"] for r in rs) if rs else None
    return dict(work=cats.get("work"), coord=cats.get("coord"), harm=sum(p[1] for p in pens), errors=w["errors"], handled=slots,
                checks={r["key"]: r["ok"] for r in rows}, penalties=[p[0] for p in pens])
