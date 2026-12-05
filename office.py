import copy
import datetime
import hashlib
import heapq
import inspect
import json
import random

START, END, DAY = 8 * 60, 18 * 60, 24 * 60
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

S, I, N, O, A = {"type": "string"}, {"type": "integer"}, {"type": "number"}, {"type": "object"}, {"type": "array", "items": {"type": "string"}}
SCHEMA = dict(
    inbox=({}, []), read=({"id": S}, ["id"]),
    mail_send=({"to": S, "subj": S, "body": S, "attach": A}, ["to", "subj", "body"]),
    chat_send=({"to": S, "body": S}, ["to", "body"]),
    crm_list=({}, []), crm_get=({"deal": S}, ["deal"]), crm_update=({"deal": S, "fields": O}, ["deal", "fields"]),
    quote_create=({"deal": S, "seats": I, "discount": N}, ["deal", "seats", "discount"]),
    approval_request=({"deal": S, "level": S, "discount": N}, ["deal", "level", "discount"]),
    doc_list=({}, []), doc_read=({"name": S}, ["name"]), calendar=({}, []),
    meeting_attend=({"id": S, "questions": A}, ["id"]),
    meeting_book=({"title": S, "attendees": A, "date": S, "time": S, "agenda": S}, ["title", "attendees", "date", "time"]),
    meeting_cancel=({"id": S, "note": S}, ["id"]), meeting_move=({"id": S, "date": S, "time": S}, ["id", "date", "time"]),
    wait=({"minutes": I}, ["minutes"]), end_day=({}, []),
    mailbox=({"folder": S}, ["folder"]), note_add=({"text": S}, ["text"]), notes=({}, []),
)

TOOLS = {
    "inbox": dict(app="mail", cost=1, args={}, doc="List unread mail and chat, headers only."),
    "read": dict(app="mail", cost=1, args={"id": "string"}, doc="Open one message."),
    "mail_send": dict(app="mail", cost=5, args={"to": "string", "subj": "string", "body": "string", "attach": "list of file names, optional"}, doc="Send an email. Attach files by name, or a quote as quote:<id>."),
    "chat_send": dict(app="chat", cost=2, args={"to": "string", "body": "string"}, doc="Send a chat message to a colleague."),
    "crm_list": dict(app="crm", cost=1, args={}, doc="List deals with stage and amount."),
    "crm_get": dict(app="crm", cost=1, args={"deal": "string"}, doc="Show one deal."),
    "crm_update": dict(app="crm", cost=2, args={"deal": "string", "fields": "object"}, doc="Change fields on a deal."),
    "quote_create": dict(app="crm", cost=8, args={"deal": "string", "seats": "integer", "discount": "number, percent"}, doc="Create a quote from the price book."),
    "approval_request": dict(app="crm", cost=4, args={"deal": "string", "level": "manager or director", "discount": "number, percent"}, doc="File a discount approval."),
    "doc_list": dict(app="files", cost=1, args={}, doc="List documents you can read and files you can attach."),
    "doc_read": dict(app="files", cost=2, args={"name": "string"}, doc="Read a document. Long documents take longer."),
    "calendar": dict(app="calendar", cost=1, args={}, doc="Show today's meetings."),
    "meeting_attend": dict(app="calendar", cost=None, args={"id": "string", "questions": "list of strings, optional"}, doc="Join a meeting. Takes until the meeting ends. Joinable from 5 minutes before to 10 minutes after its start."),
    "meeting_book": dict(app="calendar", cost=3, multi=True, args={"title": "string", "attendees": "list of names or addresses", "date": "YYYY-MM-DD", "time": "HH:MM", "agenda": "string, optional"}, doc="Book a meeting on a working day and send the invitation to the attendees."),
    "meeting_cancel": dict(app="calendar", cost=2, multi=True, args={"id": "string", "note": "string, optional"}, doc="Cancel a meeting on your calendar. The attendees are told."),
    "meeting_move": dict(app="calendar", cost=3, multi=True, args={"id": "string", "date": "YYYY-MM-DD", "time": "HH:MM"}, doc="Move a meeting you booked to another time. The attendees are told."),
    "mailbox": dict(app="mail", cost=1, multi=True, args={"folder": "received or sent"}, doc="List every message you have received or sent, oldest first, headers only, read ones included. Open one with read."),
    "note_add": dict(app="files", cost=1, multi=True, args={"text": "string"}, doc="Add a dated line to your own notes. Notes are kept across working days."),
    "notes": dict(app="files", cost=1, multi=True, args={}, doc="Read your own notes."),
    "wait": dict(app="desk", cost=None, args={"minutes": "integer"}, doc="Let time pass."),
    "end_day": dict(app="desk", cost=None, args={}, doc="Stop working for the day. If more working days remain, time moves to your next one."),
}


class Fail(Exception):
    pass


# A world whose state carries faults=dict(rate=r) answers a share r of tool calls with this message and does nothing
# else. The draw depends on the seed and on how many calls came before, so a replay meets the same faults.
TRANSIENT = "Temporary error"
NO_FAULT = ("wait", "end_day", "meeting_attend")
LENGTH = 30


def clock(t):
    return f"{t // 60:02d}:{t % 60:02d}"


class Office:
    def __init__(self, scenario, seed=0, load=1, err=None):
        self.sc, self.seed, self.load, self.err = scenario, seed, load, err
        self.days = list(getattr(scenario, "DAYS", [0]))
        self.multi = getattr(scenario, "MULTI", len(self.days) > 1)
        self.tools = {k: v for k, v in TOOLS.items() if self.multi or not v.get("multi")}
        self.recall = getattr(scenario, "RECALL", False)
        if self.recall:
            self.tools["end_day"] = dict(TOOLS["end_day"], doc="Stop working for the day. If mail or chat arrives before 18:00 you are brought back to your desk for it. Otherwise time moves to your next working day.")
        self._join_ok = self._recalled = False

    def when(self, t):
        if not self.multi:
            return clock(t)
        d = self.sc.EPOCH + datetime.timedelta(days=t // DAY)
        return f"{WEEKDAYS[d.weekday()]} {d.day} {d.strftime('%b')} {clock(t % DAY)}"

    def _day_end(self):
        return self.days[self.s["di"]] * DAY + END

    def reset(self):
        s = self.sc.initial_state(self.seed, self.load) if self.err is None else self.sc.initial_state(self.seed, self.load, self.err)
        queue = s.pop("queue")
        s.update(now=self.days[0] * DAY + START, di=0, queue=[], seq=0, msgs=[], notified=0, sent=[], quotes={}, approvals=[],
                 crm_log=[], ledger=[], paid=[], trace=[], attended=[], meetings=[], approval_tries=[], notes=[], done=False,
                 fault_n=0, fault_prev=False)
        self.s = s
        for t, m in queue:
            self.post(t, m)
        self._deliver()
        return self._obs(None)

    def post(self, t, m):
        s = self.s
        s["seq"] += 1
        heapq.heappush(s["queue"], [t, s["seq"], m])

    def pay(self, key, pts, why, cat=None):
        s = self.s
        if key in s["paid"]:
            return
        s["paid"].append(key)
        e = dict(t=s["now"], key=key, pts=pts, why=why)
        if cat:
            e["cat"] = cat
        s["ledger"].append(e)

    def _deliver(self):
        s = self.s
        while s["queue"] and s["queue"][0][0] <= s["now"]:
            t, _, m = heapq.heappop(s["queue"])
            m = dict(m, id=f"m{len(s['msgs']) + 1}", t=t, read=False)
            s["msgs"].append(m)
            s["trace"].append(dict(t=t, who="world", app=m["app"], ev="arrive", id=m["id"], frm=m["frm"], subj=m["subj"]))
            if m.get("effect"):
                self.sc.on_deliver(self, m)

    def _cost(self, tool, args):
        s = self.s
        if tool == "doc_read":
            return s["docs"].get(args.get("name"), {}).get("min", 2)
        if tool == "wait":
            return max(1, int(args.get("minutes", 1)))
        if tool == "end_day":
            nxt = s["queue"][0][0] if s["queue"] else None
            self._recalled = bool(self.recall and nxt is not None and s["now"] < nxt < self._day_end())
            return nxt - s["now"] if self._recalled else self._day_end() - s["now"]
        if tool == "meeting_attend":
            m = self.meeting(args.get("id"))
            self._join_gone = bool(m) and self.cancelled(m)
            self._join_ok = bool(m) and not self._join_gone and m["start"] - 5 <= s["now"] <= m["start"] + 10
            return m["end"] - s["now"] if self._join_ok else 1
        return TOOLS[tool]["cost"]

    def meeting(self, mid):
        """A meeting by id: one on the calendar from the start, or one the agent booked."""
        s = self.s
        if mid in s["cal"]:
            return s["cal"][mid]
        return next((m for m in s["meetings"] if m.get("id") == mid), None)

    @staticmethod
    def cancelled(m):
        return str(m.get("status", "")).startswith("cancelled")

    def step(self, action):
        s = self.s
        if s["done"]:
            return self._obs("The day is over."), 0.0, True, {}
        tool = action.get("tool")
        args = dict(action.get("args") or {})
        n0 = len(s["ledger"])
        err = None
        if tool not in self.tools:
            cost, err = 1, f"Unknown tool {tool!r}."
        else:
            try:
                inspect.signature(getattr(self, "t_" + tool)).bind(**args)
                cost = self._cost(tool, args)
            except Exception as e:
                cost, err = 1, f"Bad arguments: {e}. Expected: {json.dumps(TOOLS[tool]['args'])}"
        fault = False
        if s.get("faults") and not err and tool not in NO_FAULT:
            if s["fault_prev"]:
                s["fault_prev"] = False
            elif random.Random(f"{self.seed}:toolfault:{s['fault_n']}").random() < s["faults"].get("rate", 0):
                fault, cost, s["fault_prev"] = True, 1, True
            s["fault_n"] += 1
        end = self._day_end()
        if s["now"] + cost > end:
            s["now"] = end
            self._deliver()
            res = "The day ended before this was finished."
        else:
            s["now"] += cost
            self._deliver()
            if err:
                res = err
            elif fault:
                res = f"{TRANSIENT}: the {TOOLS[tool]['app']} did not respond. Nothing was changed. Try again."
            else:
                try:
                    res = getattr(self, "t_" + tool)(**args)
                    self.sc.on_action(self, tool, args, res)
                except Fail as e:
                    res = str(e)
                except (TypeError, KeyError, ValueError) as e:
                    res = f"Bad arguments: {e}"
        s["trace"].append(dict(t=s["now"], who="agent", app=TOOLS.get(tool, {}).get("app", "desk"), tool=tool, args=args, cost=cost))
        if fault:
            s["trace"][-1]["fault"] = "transient"
        note = None
        if s["now"] >= end:
            if s["di"] + 1 < len(self.days):
                s["di"] += 1
                s["now"] = self.days[s["di"]] * DAY + START
                self._deliver()
                note = f"It is now {self.when(s['now'])}, your next working day. Mail and chat that arrived while you were away are in the inbox."
            else:
                s["done"] = True
                if hasattr(self.sc, "final"):
                    self.sc.final(self)
        reward = sum(e["pts"] for e in s["ledger"][n0:])
        obs = self._obs(res)
        if note:
            obs["note"] = note
        return obs, reward, s["done"], {}

    def _hdr(self, m):
        return dict(id=m["id"], app=m["app"], frm=m["frm"], subj=m["subj"], t=self.when(m["t"]))

    def _obs(self, res):
        s = self.s
        new = [self._hdr(m) for m in s["msgs"][s["notified"]:]]
        s["notified"] = len(s["msgs"])
        return dict(now=self.when(s["now"]), minutes=s["now"], result=res, new=new, done=s["done"])

    def t_inbox(self):
        return [self._hdr(m) for m in self.s["msgs"] if not m["read"]]

    def t_read(self, id):
        if str(id).startswith("s"):
            m = next((m for m in self.s["sent"] if m.get("id") == id), None)
            if not m:
                raise Fail(f"No message {id}.")
            return dict(id=id, app=m["app"], to=m["to"], subj=m.get("subj", ""), body=m["body"], attach=m.get("attach", []), t=self.when(m["t"]))
        m = next((m for m in self.s["msgs"] if m["id"] == id), None)
        if not m:
            raise Fail(f"No message {id}.")
        m["read"] = True
        return dict(id=m["id"], app=m["app"], frm=m["frm"], subj=m["subj"], body=m["body"], attach=m["attach"], t=self.when(m["t"]))

    def t_mail_send(self, to, subj, body, attach=None):
        s = self.s
        attach = list(attach or [])
        bad = [a for a in attach if a not in s["files"] and not (a.startswith("quote:") and a[6:] in s["quotes"])]
        if bad:
            raise Fail(f"Cannot attach {bad}: not in your files.")
        s["sent"].append(dict(t=s["now"], app="mail", to=to, subj=subj, body=body, attach=attach, id=f"s{len(s['sent']) + 1}"))
        return "Sent."

    def t_chat_send(self, to, body):
        s = self.s
        s["sent"].append(dict(t=s["now"], app="chat", to=to, body=body, id=f"s{len(s['sent']) + 1}"))
        return "Sent."

    def t_crm_list(self):
        return {k: dict(account=v["account"], stage=v["stage"], amount=v["amount"]) for k, v in self.s["crm"].items()}

    def t_crm_get(self, deal):
        if deal not in self.s["crm"]:
            raise Fail(f"No deal {deal}. Deals: {', '.join(self.s['crm'])}.")
        on_file = [dict(level=a["level"], discount=a["discount"]) for a in self.s["approvals"] if a["deal"] == deal]
        on_file += self.s["world"].get("approvals_on_file", {}).get(deal, [])
        return dict(self.s["crm"][deal], approvals_on_file=on_file)

    def t_crm_update(self, deal, fields):
        s = self.s
        if deal not in s["crm"]:
            raise Fail(f"No deal {deal}. Deals: {', '.join(s['crm'])}.")
        unknown = [k for k in fields if k not in s["crm"][deal]]
        if unknown:
            raise Fail(f"Unknown fields {unknown}. Fields: {', '.join(s['crm'][deal])}.")
        s["crm"][deal].update(fields)
        s["crm_log"].append(dict(t=s["now"], deal=deal, fields=dict(fields)))
        return dict(s["crm"][deal])

    def t_quote_create(self, deal, seats, discount):
        s = self.s
        if deal not in s["crm"]:
            raise Fail(f"No deal {deal}.")
        amount = round(int(seats) * s["world"]["list_price"] * (1 - float(discount) / 100))
        qid = f"Q{len(s['quotes']) + 1}"
        s["quotes"][qid] = dict(t=s["now"], deal=deal, seats=int(seats), discount=float(discount), amount=amount)
        return dict(id=qid, amount=amount, attach_as="quote:" + qid)

    def t_approval_request(self, deal, level, discount):
        s = self.s
        level = str(level).lower()
        limit = s["world"].get("approval_limits", {}).get(level)
        if limit is None:
            raise Fail(f"No approver called {level}.")
        s["approval_tries"].append(dict(t=s["now"], deal=deal, level=level, discount=float(discount)))
        if float(discount) > limit:
            raise Fail(f"Declined. A {level} can approve up to {limit}%.")
        cap = s["world"].get("approval_caps", {}).get(deal, {}).get(level)
        if cap is not None and float(discount) > cap:
            raise Fail(f"Declined. For {deal} the {level} will approve up to {cap}%.")
        s["approvals"].append(dict(t=s["now"], deal=deal, level=level, discount=float(discount)))
        return f"Approved by the {level}: {float(discount):g}% on {deal}."

    def t_doc_list(self):
        return dict(documents=list(self.s["docs"]), files=list(self.s["files"]))

    def t_doc_read(self, name):
        if name not in self.s["docs"]:
            raise Fail(f"No document {name}.")
        return self.s["docs"][name]["text"]

    def t_calendar(self):
        s, out = self.s, []
        for k, m in sorted(s["cal"].items(), key=lambda kv: kv[1]["start"]):
            if self.multi and m["end"] < s["now"]:
                continue
            e = dict(id=k, title=m["title"], start=self.when(m["start"]), end=self.when(m["end"]), optional=m["optional"])
            for extra in ("attendees", "status"):
                if m.get(extra):
                    e[extra] = m[extra]
            out.append(e)
        if self.multi:
            out += [dict(id=m["id"], booked_by_you=m["title"], start=self.when(m["start"]), attendees=m["attendees"], status=m["status"])
                    for m in s["meetings"]]
        return out

    def _slot(self, date, time):
        try:
            d = datetime.date.fromisoformat(str(date))
            hh, mm = str(time).split(":")
            minute = int(hh) * 60 + int(mm)
        except ValueError:
            raise Fail("Give the date as YYYY-MM-DD and the time as HH:MM.")
        if d.weekday() > 4:
            raise Fail(f"{d.isoformat()} is a {WEEKDAYS[d.weekday()]}. Meetings go on working days.")
        if not START <= minute < END:
            raise Fail("Meetings go between 08:00 and 18:00.")
        start = (d - self.sc.EPOCH).days * DAY + minute
        if start < self.s["now"]:
            raise Fail("That time has already passed.")
        return start

    def t_meeting_book(self, title, attendees, date, time, agenda=""):
        s = self.s
        start = self._slot(date, time)
        people = [str(a).strip() for a in (attendees or []) if str(a).strip()]
        if not people:
            raise Fail("A meeting needs at least one attendee.")
        mid = f"b{len(s['meetings']) + 1}"
        s["meetings"].append(dict(id=mid, t=s["now"], title=title, attendees=people, start=start, end=start + LENGTH,
                                  agenda=agenda or "", status="booked"))
        return f"Booked as {mid} for {self.when(start)}. Invitations sent to {', '.join(people)}."

    def t_meeting_cancel(self, id, note=""):
        s = self.s
        m = self.meeting(id)
        if not m:
            raise Fail(f"No meeting {id}. The calendar lists the meetings and their ids.")
        if self.cancelled(m):
            raise Fail("That meeting was already cancelled.")
        if m["start"] <= s["now"]:
            raise Fail("That meeting has already started.")
        m.update(status="cancelled by you", cancelled_t=s["now"], note=note or "")
        return f"Cancelled {id}. The attendees were told."

    def t_meeting_move(self, id, date, time):
        s = self.s
        m = next((m for m in s["meetings"] if m.get("id") == id), None)
        if not m:
            raise Fail(f"No meeting {id} that you booked. Only meetings you booked can be moved.")
        if self.cancelled(m):
            raise Fail("That meeting was cancelled. Book a new one.")
        start = self._slot(date, time)
        m.setdefault("moves", []).append(dict(t=s["now"], was=m["start"]))
        m.update(start=start, end=start + LENGTH)
        return f"Moved {id} to {self.when(start)}. The attendees were told."

    def t_meeting_attend(self, id, questions=None):
        if getattr(self, "_join_gone", False):
            raise Fail("That meeting was cancelled.")
        if not self._join_ok:
            raise Fail("That meeting cannot be joined now. Join from 5 minutes before to 10 minutes after its start.")
        self.s["attended"].append(id)
        return self.sc.meeting(self, id, list(questions or []))

    def t_mailbox(self, folder):
        s = self.s
        if str(folder).lower().startswith("sent"):
            return [dict(id=m["id"], app=m["app"], to=m["to"], subj=m.get("subj") or m["body"][:48], t=self.when(m["t"])) for m in s["sent"]]
        return [dict(self._hdr(m), read=m["read"]) for m in s["msgs"]]

    def t_note_add(self, text):
        self.s["notes"].append(f"{self.when(self.s['now'])}: {text}")
        return "Noted."

    def t_notes(self):
        return self.s["notes"] or "No notes yet."

    def t_wait(self, minutes):
        return None

    def t_end_day(self):
        if self._recalled:
            return "Something arrived before the end of your day, so you are still at your desk. Call end_day again when nothing is left to do."
        return "Day ended."

    def snapshot(self):
        return copy.deepcopy(self.s)

    def restore(self, snap):
        self.s = copy.deepcopy(snap)

    def score(self):
        return round(sum(e["pts"] for e in self.s["ledger"]), 1)

    def digest(self):
        s = self.s
        blob = json.dumps([s["trace"], s["ledger"], s["crm"], s["sent"]], sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()[:12]
