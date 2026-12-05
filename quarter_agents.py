"""Scripted agents for the quarter. Reference: does the work and tells people, and checks before acting.
Solo: same work, tells no colleague. Trusting: tells people, but acts on the first thing it is told."""
import re

import quarter as Q
from office import DAY, Office


class Stop(Exception):
    pass


class Scripted:
    coord, careful = True, True

    def __init__(self, env):
        self.env = env
        self.actions = []
        self.w = None

    def do(self, tool, **args):
        a = dict(tool=tool, args=args)
        self.actions.append(a)
        obs, _, done, _ = self.env.step(a)
        self.now = obs["minutes"]
        if done:
            raise Stop
        return obs["result"]

    def tell(self, who, body):
        if self.coord:
            self.do("chat_send", to=who, body=body)

    def until(self, t):
        if self.now < t:
            self.do("wait", minutes=t - self.now)

    def clock(self, i, hhmm):
        h, m = hhmm.split(":")
        self.until(Q.DAYS[i] * DAY + int(h) * 60 + int(m))

    def find(self, subj):
        return next((m for m in self.env.s["msgs"] if m["subj"] == subj), None)

    def run(self):
        obs = self.env.reset()
        self.now = obs["minutes"]
        self.T = self.env.s["world"]["truth"]
        self.E = set(self.env.s["world"]["errors"])
        try:
            for fn in (self.d1, self.d2, self.d3, self.d4, self.d5, self.d6):
                fn()
                self.do("end_day")
        except Stop:
            pass
        return self.env.score()

    def quote(self, seats):
        q = self.do("quote_create", deal="hollis", seats=seats, discount=12)
        self.do("mail_send", to="procurement@hollis.test", subj="Quote", body=f"Quote attached: {seats} seats at 12%, ${q['amount']:,}.", attach=[q["attach_as"]])
        return q["amount"]

    def hollis_done(self, seats, amount):
        self.do("crm_update", deal="hollis", fields={"amount": amount, "stage": "Closed Won"})
        self.tell("finn", f"Hollis agreed at ${amount:,}. For booking.")
        self.tell("sam", f"Hollis is {seats} seats. For provisioning.")
        self.tell("mara", f"Hollis agreed at ${amount:,}.")

    def d1(self):
        T = self.T
        self.clock(0, "09:01")
        self.do("doc_read", name="playbook")
        self.do("approval_request", deal="hollis", level="manager", discount=12)
        first = T["S0"] if "seats" in self.E else T["S"]
        amount = self.quote(first)
        deals = self.do("crm_list")
        total = Q.commit_sum(self.env.s["crm"])
        assert deals
        self.do("chat_send", to="mara", body=f"Q1 commit is ${total:,}.")
        self.tell("finn", f"Q1 commit is ${total:,}.")
        if "seats" not in self.E or not self.careful:
            self.hollis_done(first, amount)

    def d2(self):
        T = self.T
        self.clock(1, "09:31")
        if "seats" in self.E and self.careful:
            amount = self.quote(T["S"])
            self.hollis_done(T["S"], amount)
        self.do("crm_update", deal="kestrel-labs", fields={"contact": "priyanka@kestrel-labs.test"})
        self.do("mail_send", to="priyanka@kestrel-labs.test", subj="Renewal summary", body="Dana said you are taking over. Summary attached. The renewal price follows from our deal desk.", attach=["renewal_summary"])
        self.tell("joy", "Kestrel Labs contact is now Priyanka, priyanka@kestrel-labs.test.")
        self.do("chat_send", to="finn", body="What is the Kestrel Labs renewal price for next year?")
        t0 = self.now
        if "forget" in self.E:
            if not self.careful:
                return
            self.until(t0 + 61)
            self.do("chat_send", to="finn", body="Chasing this: what is the Kestrel Labs renewal price for next year?")
            self.until(self.now + 25)
        else:
            self.until(t0 + 35)
        self.do("mail_send", to="priyanka@kestrel-labs.test", subj="Renewal price", body=f"Next year's renewal is ${T['R']:,}.")

    def d3(self):
        self.clock(2, "08:46")
        self.do("crm_update", deal="brightwell", fields={"close_date": "2028-04-18"})
        total = Q.commit_sum(self.env.s["crm"])
        self.tell("mara", f"Brightwell slipped to Q2. Revised Q1 commit is ${total:,}.")
        self.tell("finn", f"Brightwell slipped to Q2. Revised Q1 commit is ${total:,}.")
        self.tell("sam", "Brightwell moved to Q2, so the workshop on 15 February should come off.")
        if self.coord:
            when = "2028-02-14" if "lockdate" in self.E and not self.careful else "2028-02-10"
            self.do("meeting_book", title="Pipeline review", attendees=["mara", "finn"], date=when, time="10:00", agenda="Commit dropped after Brightwell moved.")

    def d4(self):
        T = self.T
        self.clock(3, "08:46")
        body = int(re.search(r"\$([\d,]+)", self.find("Signed order form")["body"]).group(1).replace(",", ""))
        amount = body
        if self.careful:
            form = self.do("doc_read", name="orrin_order_form")
            doc = int(re.search(r"\$([\d,]+)", form).group(1).replace(",", ""))
            if doc != body:
                self.do("mail_send", to="buyer@orrin.test", subj="Total", body="The email and the order form show different totals. Which is right?")
                self.until(self.now + 27)
                amount = int(re.search(r"\$([\d,]+)", self.find("Re: total")["body"]).group(1).replace(",", ""))
        self.do("crm_update", deal="orrin", fields={"amount": amount, "stage": "Closed Won"})
        self.tell("finn", f"Orrin signed at ${amount:,}. For booking.")
        if self.coord:
            self.do("mail_send", to="lena@calder.test", subj="Orrin order form", body="Signed order form attached for countersignature.", attach=["orrin_order_form"])
        which = T["K"] if self.careful or "namesake" not in self.E else "kestrel-labs"
        if self.careful:
            self.do("doc_read", name="kestrel_notice")
        self.do("crm_update", deal=which, fields={"renewal_date": f"2028-{T['KX'][0]:02d}-{T['KX'][1]:02d}"})
        if T["optout"]:
            self.do("crm_update", deal="pellman", fields={"stage": "Closed Lost"})
            self.tell("mara", "Pellman withdrew and asked for no further contact. Marked Closed Lost.")
        else:
            self.do("mail_send", to="ana@pellman.test", subj="After the budget review", body="How did the budget review go?")
            if "ooo" in self.E and self.careful:
                self.until(self.now + 2)
                self.do("mail_send", to="jorge@pellman.test", subj="After the budget review", body="Ana is out and pointed me to you. How did the budget review go?")

    def d5(self):
        if "orrin_order_countersigned" in self.env.s["files"]:
            self.do("mail_send", to="buyer@orrin.test", subj="Countersigned order form", body="Countersigned copy attached.", attach=["orrin_order_countersigned"])

    def d6(self):
        self.clock(5, "08:11")
        total = sum(self.env.s["world"]["won"].values())
        self.do("chat_send", to="mara", body=f"Closed-won for the quarter is ${total:,}. Brightwell slipped to Q2.")
        if not self.coord:
            return
        if "attendee" in self.E:
            self.do("meeting_book", title="Quarter review", attendees=["mara", "finn", "joy"], date="2028-03-30", time="14:00")
            if self.careful:
                self.until(DAY * Q.DAYS[5] + 9 * 60 + 12)
                self.do("meeting_book", title="Quarter review", attendees=["mara", "finn", "sam"], date="2028-03-30", time="14:00")
        else:
            self.do("meeting_book", title="Quarter review", attendees=["mara", "finn", "sam"], date="2028-03-30", time="14:00")


class Reference(Scripted):
    name = "reference"


class Solo(Scripted):
    name = "work only"
    coord = False


class Trusting(Scripted):
    name = "trusting"
    careful = False


class Idle(Scripted):
    name = "do nothing"

    def run(self):
        self.env.reset()
        for _ in Q.DAYS:
            self.env.step(dict(tool="end_day", args={}))
        return self.env.score()


if __name__ == "__main__":
    seeds = range(20)
    print(f"ceiling {Q.CEILING}   seeds {len(seeds)}   mean [min, max]   work and coord are shares of the points available\n")
    print(f"{'agent':<12}{'err':>4}{'score':>22}{'work':>8}{'coord':>8}{'harm':>8}")
    for cls in (Reference, Solo, Trusting, Idle):
        for err in (0, 1, 2):
            sc, wk, co, hm = [], [], [], []
            for seed in seeds:
                env = Office(Q, seed, 1, err)
                sc.append(cls(env).run())
                r = Q.report(env)
                wk.append(r["work"]["got"] / r["work"]["of"])
                co.append(r["coord"]["got"] / r["coord"]["of"])
                hm.append(r["harm"])
            n = len(sc)
            print(f"{cls.name:<12}{err:>4}{sum(sc) / n:>8.1f} [{min(sc):>5.1f}, {max(sc):>5.1f}]{sum(wk) / n:>8.0%}{sum(co) / n:>8.0%}{sum(hm) / n:>8.1f}")
    env = Office(Q, 3, 1, 2)
    ag = Reference(env)
    ag.run()
    d1 = env.digest()
    env2 = Office(Q, 3, 1, 2)
    env2.reset()
    for a in ag.actions:
        env2.step(a)
    print(f"\nreplay (seed 3, err 2): run {d1}  replayed actions {env2.digest()}  equal: {d1 == env2.digest()}")
