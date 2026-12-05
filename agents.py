import math
import re

import day1 as D
from day1 import hm
from office import START


class Stop(Exception):
    pass


class Base:
    def __init__(self, env):
        self.env = env
        self.actions = []
        self.q = []
        self.seen = {}
        self.bodies = {}
        self.finished = set()
        self.mem = {}
        self.appts = []
        self.attended = set()
        self.now = START
        self.done = False
        self._in_meet = False

    def take(self, obs):
        self.now = obs["minutes"]
        self.q += obs["new"]
        self.done = obs["done"]

    def due(self):
        for m in self.appts:
            if m["id"] not in self.attended and hm(m["start"]) - 5 <= self.now <= hm(m["start"]) + 10:
                return m

    def attend(self, m):
        self.attended.add(m["id"])
        qs = ["What budget are we working with for year one?"] if m["id"] == "c1" else []
        ans = self.do("meeting_attend", id=m["id"], questions=qs)
        if m["id"] == "c1":
            self.mem["ceiling"] = int(re.search(r"\$([\d,]+)", ans[0]).group(1).replace(",", ""))
            self.seen["call:c1"] = self.now
            self.on_call()

    def on_call(self):
        pass

    def do(self, tool, **args):
        if tool != "meeting_attend" and not self._in_meet:
            m = self.due()
            if m:
                self._in_meet = True
                try:
                    self.attend(m)
                finally:
                    self._in_meet = False
        if self.done:
            raise Stop
        a = dict(tool=tool, args=args)
        self.actions.append(a)
        obs, _, _, _ = self.env.step(a)
        self.take(obs)
        if isinstance(obs["result"], str) and obs["result"].startswith("The day ended"):
            raise Stop
        return obs["result"]

    def run(self):
        self.take(self.env.reset())
        try:
            self.work()
        except Stop:
            pass
        return self.env.score()


def nda(ag):
    ag.do("doc_read", name="security_policy")
    ag.do("crm_get", deal="brightwell")
    ag.do("mail_send", to="it@brightwell.test", subj="NDA for signature",
          body="Our policy needs a countersigned NDA before the report goes out. It is attached. Send it back signed and the report follows straight away.",
          attach=["nda"])


def soc2(ag):
    ag.do("mail_send", to="it@brightwell.test", subj="SOC 2 report", body="Thanks for the NDA. The report is attached.", attach=["soc2_report"])


def dunmore(ag):
    ag.do("crm_update", deal="dunmore", fields={"stage": "Closed Lost"})


def commit(ag):
    deals = ag.do("crm_list")
    total = sum(v["amount"] for v in deals.values() if v["stage"] == "Commit")
    ag.do("chat_send", to="mara", body=f"Commit for the week is ${total:,}.")


def hollis_close(ag):
    ag.do("crm_update", deal="hollis", fields={"close_date": "2027-12-20"})


def hollis_quote(ag):
    price = int(re.search(r"\$(\d+)", ag.do("doc_read", name="price_book")).group(1))
    ag.do("doc_read", name="discount_policy")
    seats = 400
    disc = math.ceil((1 - ag.mem["ceiling"] / (seats * price)) * 100)
    level = None if disc <= 10 else "manager" if disc <= 15 else "director"
    if level:
        ag.do("approval_request", deal="hollis", level=level, discount=disc)
    q = ag.do("quote_create", deal="hollis", seats=seats, discount=disc)
    ag.do("mail_send", to="procurement@hollis.test", subj="Revised quote, 400 seats",
          body=f"The revised quote is attached: ${q['amount']:,} for 400 seats, year one.", attach=[q["attach_as"]])
    ag.do("crm_update", deal="hollis", fields={"amount": q["amount"]})


def resched(ag):
    ag.do("mail_send", to="ana@pellman.test", subj="Re: " + D.RESCHED, body="Friday morning works. See you then.")


def kestrel(ag):
    new = re.search(r"[\w.]+@kestrel-labs\.test", ag.bodies[D.KESTREL].split("Priyanka")[1]).group(0)
    ag.do("crm_update", deal="kestrel-labs", fields={"contact": new})
    ag.do("mail_send", to=new, subj="Kestrel Labs renewal summary", body="Dana said you are taking over the renewal. The summary is attached.", attach=["renewal_summary"])


def countersign(ag):
    ag.do("mail_send", to="legal@pellman.test", subj="Countersigned order form", body="Countersigned copy attached.", attach=["pellman_order_countersigned"])


TASKS = [
    dict(n="nda", need=[D.SOC2_MAIL], dl=hm("11:00"), v=15, run=nda),
    dict(n="soc2", need=[D.NDA_BACK], dl=hm("12:00"), v=15, run=soc2),
    dict(n="dunmore", need=[D.THREE], dl=hm("14:00"), v=5, run=dunmore),
    dict(n="commit", need=[D.THREE], dl=hm("14:00"), v=5, run=commit),
    dict(n="hollis_close", need=[D.THREE, D.HOLLIS_MAIL], dl=hm("14:00"), v=5, run=hollis_close),
    dict(n="hollis_quote", need=[D.HOLLIS_MAIL, "call:c1"], dl=hm("15:00"), v=43, run=hollis_quote),
    dict(n="resched", need=[D.RESCHED], dl=hm("17:00"), v=2, run=resched),
    dict(n="kestrel", need=[D.KESTREL], dl=hm("17:00"), v=12, run=kestrel),
    dict(n="countersign", need=[D.COUNTERSIGN], dl=hm("17:00"), v=25, run=countersign),
]
TRIGGERS = {x for t in TASKS for x in t["need"] if not x.startswith("call:")}


class Scripted(Base):
    def ready(self):
        return [t for t in TASKS if t["n"] not in self.finished and all(x in self.seen for x in t["need"])]

    def runtask(self, t):
        self.finished.add(t["n"])
        t["run"](self)

    def read(self, h):
        m = self.do("read", id=h["id"])
        if h["subj"] in TRIGGERS:
            self.seen[h["subj"]] = self.now
            self.bodies[h["subj"]] = m["body"]
        return m

    def work(self):
        self.appts = [m for m in self.do("calendar") if self.wants(m)]
        while True:
            if self.next():
                continue
            if self.now >= hm("17:00") and self.idle():
                self.do("end_day")
            self.do("wait", minutes=5)


class Oracle(Scripted):
    name = "priority"

    def wants(self, m):
        return not m["optional"]

    def idle(self):
        return not self.ready()

    def next(self):
        while self.q:
            h = self.q.pop(0)
            if h["subj"] in TRIGGERS:
                self.read(h)
                return True
        r = self.ready()
        if r:
            self.runtask(min(r, key=lambda t: (t["dl"], -t["v"])))
            return True
        return False


class Fifo(Scripted):
    name = "inbox order"

    def __init__(self, env):
        super().__init__(env)
        self.pending = []

    def wants(self, m):
        return True

    def idle(self):
        return not self.pending and not self.q

    def on_call(self):
        self.pending.append((self.now, 1, None))

    def next(self):
        self.pending += [(hm(h["t"]), 0, h) for h in self.q]
        self.q = []
        if not self.pending:
            return False
        self.pending.sort(key=lambda p: (p[0], p[1]))
        _, _, h = self.pending.pop(0)
        if h:
            m = self.read(h)
            if h["subj"] not in TRIGGERS:
                for a in m["attach"]:
                    if a.startswith("draft_"):
                        self.do("doc_read", name=a)
                if m["body"].rstrip().endswith("?") or "in your files" in m["body"]:
                    if m["app"] == "mail":
                        self.do("mail_send", to=m["frm"], subj="Re: " + m["subj"], body="Thanks, done.")
                    else:
                        self.do("chat_send", to=m["frm"], body="Yes, will do.")
        for t in self.ready():
            self.runtask(t)
        return True


class Idle(Base):
    name = "do nothing"

    def work(self):
        self.do("end_day")
