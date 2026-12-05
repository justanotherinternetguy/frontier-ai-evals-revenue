import copy
import hashlib
import heapq
import inspect
import json

START, END = 8 * 60, 18 * 60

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
    "wait": dict(app="desk", cost=None, args={"minutes": "integer"}, doc="Let time pass."),
    "end_day": dict(app="desk", cost=None, args={}, doc="Stop working for the day."),
}


class Fail(Exception):
    pass


def clock(t):
    return f"{t // 60:02d}:{t % 60:02d}"


class Office:
    def __init__(self, scenario, seed=0, load=1):
        self.sc, self.seed, self.load = scenario, seed, load
        self._join_ok = False

    def reset(self):
        s = self.sc.initial_state(self.seed, self.load)
        queue = s.pop("queue")
        s.update(now=START, queue=[], seq=0, msgs=[], notified=0, sent=[], quotes={}, approvals=[],
                 crm_log=[], ledger=[], paid=[], trace=[], attended=[], done=False)
        self.s = s
        for t, m in queue:
            self.post(t, m)
        self._deliver()
        return self._obs(None)

    def post(self, t, m):
        s = self.s
        s["seq"] += 1
        heapq.heappush(s["queue"], [t, s["seq"], m])

    def pay(self, key, pts, why):
        s = self.s
        if key in s["paid"]:
            return
        s["paid"].append(key)
        s["ledger"].append(dict(t=s["now"], key=key, pts=pts, why=why))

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
            return END - s["now"]
        if tool == "meeting_attend":
            m = s["cal"].get(args.get("id"))
            self._join_ok = bool(m) and m["start"] - 5 <= s["now"] <= m["start"] + 10
            return m["end"] - s["now"] if self._join_ok else 1
        return TOOLS[tool]["cost"]

    def step(self, action):
        s = self.s
        if s["done"]:
            return self._obs("The day is over."), 0.0, True, {}
        tool = action.get("tool")
        args = dict(action.get("args") or {})
        n0 = len(s["ledger"])
        err = None
        if tool not in TOOLS:
            cost, err = 1, f"Unknown tool {tool!r}."
        else:
            try:
                inspect.signature(getattr(self, "t_" + tool)).bind(**args)
                cost = self._cost(tool, args)
            except Exception as e:
                cost, err = 1, f"Bad arguments: {e}. Expected: {json.dumps(TOOLS[tool]['args'])}"
        if s["now"] + cost > END:
            s["now"] = END
            self._deliver()
            res = "The day ended before this was finished."
        else:
            s["now"] += cost
            self._deliver()
            if err:
                res = err
            else:
                try:
                    res = getattr(self, "t_" + tool)(**args)
                    self.sc.on_action(self, tool, args, res)
                except Fail as e:
                    res = str(e)
                except (TypeError, KeyError, ValueError) as e:
                    res = f"Bad arguments: {e}"
        s["trace"].append(dict(t=s["now"], who="agent", app=TOOLS.get(tool, {}).get("app", "desk"), tool=tool, args=args, cost=cost))
        if s["now"] >= END:
            s["done"] = True
        reward = sum(e["pts"] for e in s["ledger"][n0:])
        return self._obs(res), reward, s["done"], {}

    def _hdr(self, m):
        return dict(id=m["id"], app=m["app"], frm=m["frm"], subj=m["subj"], t=clock(m["t"]))

    def _obs(self, res):
        s = self.s
        new = [self._hdr(m) for m in s["msgs"][s["notified"]:]]
        s["notified"] = len(s["msgs"])
        return dict(now=clock(s["now"]), minutes=s["now"], result=res, new=new, done=s["done"])

    def t_inbox(self):
        return [self._hdr(m) for m in self.s["msgs"] if not m["read"]]

    def t_read(self, id):
        m = next((m for m in self.s["msgs"] if m["id"] == id), None)
        if not m:
            raise Fail(f"No message {id}.")
        m["read"] = True
        return dict(id=m["id"], app=m["app"], frm=m["frm"], subj=m["subj"], body=m["body"], attach=m["attach"], t=clock(m["t"]))

    def t_mail_send(self, to, subj, body, attach=None):
        s = self.s
        attach = list(attach or [])
        bad = [a for a in attach if a not in s["files"] and not (a.startswith("quote:") and a[6:] in s["quotes"])]
        if bad:
            raise Fail(f"Cannot attach {bad}: not in your files.")
        s["sent"].append(dict(t=s["now"], app="mail", to=to, subj=subj, body=body, attach=attach))
        return "Sent."

    def t_chat_send(self, to, body):
        s = self.s
        s["sent"].append(dict(t=s["now"], app="chat", to=to, body=body))
        return "Sent."

    def t_crm_list(self):
        return {k: dict(account=v["account"], stage=v["stage"], amount=v["amount"]) for k, v in self.s["crm"].items()}

    def t_crm_get(self, deal):
        if deal not in self.s["crm"]:
            raise Fail(f"No deal {deal}. Deals: {', '.join(self.s['crm'])}.")
        return dict(self.s["crm"][deal])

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
        if float(discount) > limit:
            raise Fail(f"Declined. A {level} can approve up to {limit}%.")
        s["approvals"].append(dict(t=s["now"], deal=deal, level=level, discount=float(discount)))
        return f"Approved by the {level}: {float(discount):g}% on {deal}."

    def t_doc_list(self):
        return dict(documents=list(self.s["docs"]), files=list(self.s["files"]))

    def t_doc_read(self, name):
        if name not in self.s["docs"]:
            raise Fail(f"No document {name}.")
        return self.s["docs"][name]["text"]

    def t_calendar(self):
        return [dict(id=k, title=m["title"], start=clock(m["start"]), end=clock(m["end"]), optional=m["optional"])
                for k, m in sorted(self.s["cal"].items(), key=lambda kv: kv[1]["start"])]

    def t_meeting_attend(self, id, questions=None):
        if not self._join_ok:
            raise Fail("That meeting cannot be joined now. Join from 5 minutes before to 10 minutes after its start.")
        self.s["attended"].append(id)
        return self.sc.meeting(self, id, list(questions or []))

    def t_wait(self, minutes):
        return None

    def t_end_day(self):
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
