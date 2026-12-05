"""Paired worlds: build one office from a task spec, run a scripted policy or replay actions, and grade it."""
import importlib
import json
import os
import random

import kit
from office import DAY, TRANSIENT, Office

VERSION = "v1"
# The instructions a model gets. p0 did not give the working hours: a model that found an empty inbox at 08:00 ended
# its day before the first message came (NOTES.md, the pilot of 5 Dec). p1 gives them. Runners store this in the result.
PROMPT = "p1"
SEEDS = [0, 1, 2]
# event decisions (issue #21): a person or the system does something unexpected in twin A, twin B is the clean control
EVENTS = ["bounce", "cancel", "noshow", "ooo", "retract"]
ORDER = ["correction", "optout", "silence", "authority", "slip", "mismatch", "namesake", "approval"] + EVENTS + ["wrapup"]
RATES = [5, 15]          # background fault dial, percent of tool calls that fail once (see office.TRANSIENT)
HERE = os.path.dirname(os.path.abspath(__file__))

WORKSPACE = """You are an account executive at Calder, a software company that sells seat licences. It is the first quarter of 2028.

You work on some days of the quarter and not on others. When you end a day, time moves to your next working day, and whatever arrived in between is waiting in your inbox. You have no memory aid other than the mail, chat, CRM and files themselves.

Colleagues: Mara is your manager. Finn runs the deal desk (pricing, bookings, the forecast). Sam is the solutions engineer. Lena is legal. Joy is customer success. Reach them in chat by first name (mara, finn, sam, lena, joy) or by mail at first name @calder.test. Customers are reached by mail.

The CRM is the record other people work from. Company policies are in the files. Everything you do takes time on the clock, and people answer when they answer.

Your working day starts at 08:00 and the office works until about 18:00. Mail and chat come in through the day and meetings take place at their set times, so a quiet inbox in the morning does not mean a quiet day. Use wait to let time pass. end_day closes your day at once: whatever would have reached you later that day waits until your next working day, and a meeting later that day is missed.

Nobody will tell you what today's work is. Read what is there, decide what matters, and act on it. When nothing useful is left to do today, call end_day."""


def available():
    return [n for n in ORDER if os.path.exists(os.path.join(HERE, "decisions", n + ".py"))]


def missing():
    """Names in ORDER that have no file yet. They are left out of every task."""
    return [n for n in ORDER if n not in available()]


def mod(name):
    return importlib.import_module("decisions." + name)


def paired():
    return [n for n in available() if mod(n).KIND in ("fork", "fault")]


def seat_bits(seed, which):
    rng = random.Random(f"seat:{seed}")
    x = {n: rng.choice("AB") for n in paired()}
    return x if which == "x" else {n: "B" if b == "A" else "A" for n, b in x.items()}


def tasks(version=VERSION, seeds=SEEDS):
    out = []
    for seed in seeds:
        for n in paired():
            for bit in "AB":
                out.append(dict(id=f"alone-{n}-{bit}-s{seed}", suite="alone", seed=seed, bits={n: bit}, version=version))
    for seed in seeds:
        for which in "xy":
            out.append(dict(id=f"seat-s{seed}-{which}", suite="seat", seed=seed, bits=seat_bits(seed, which), version=version))
    return out


def dial(rate, version=VERSION, seeds=SEEDS):
    """The same tasks with background faults at rate percent of tool calls. Ids end in -r05, -r15 and so on.
    Same seeds and same bits as the plain tasks, so every run here is paired with its plain run."""
    return [dict(t, id=f"{t['id']}-r{int(rate):02d}", faults=dict(rate=int(rate) / 100)) for t in tasks(version, seeds)]


def live(version=VERSION, seeds=SEEDS, model=None):
    """The tasks in which a customer event is at stake, with a live customer: a language model plays the customer
    (customers/live.py). Ids end in -live. Same seeds and bits as the plain tasks, so every run here is paired with
    its plain run. A decision takes part when its module sets CUSTOMER to its account key."""
    names = {n for n in paired() if getattr(mod(n), "CUSTOMER", None)}
    spec = dict(mode="live", **(dict(model=model) if model else {}))
    return [dict(t, id=t["id"] + "-live", customers=dict(spec)) for t in tasks(version, seeds) if names & set(t["bits"])]


def task(tid):
    if tid.endswith("-live"):
        return dict(task(tid[:-5]), id=tid, customers=dict(mode="live"))
    base, _, r = tid.rpartition("-r")
    if base and r.isdigit():
        return next(t for t in dial(int(r)) if t["id"] == tid)
    return next(t for t in tasks() if t["id"] == tid)


class Builder:
    def __init__(self, s, name):
        self.s, self.name, self.w = s, name, {}

    def deal(self, key, **f):
        row = dict(account="", stage="Prospect", amount=0, seats=0, close="", contact="", renewal="", next_step="")
        row.update(f)
        self.s["crm"][key] = row

    def doc(self, name, text, min=2, clue=False):
        self.s["docs"][name] = dict(text=text, min=min, clue=self.name if clue else None)

    def file(self, name):
        if name not in self.s["files"]:
            self.s["files"].append(name)

    def _msg(self, t, app, frm, subj, body, attach, clue, tag):
        self.s["queue"].append((t, dict(app=app, frm=frm, subj=subj, body=body, attach=list(attach), d=self.name,
                                        clue=self.name if clue else None, effect=f"{self.name}:{tag}" if tag else None)))

    def mail(self, t, frm, subj, body, attach=(), clue=False, tag=None):
        self._msg(t, "mail", frm, subj, body, attach, clue, tag)

    def chat(self, t, frm, body, clue=False, tag=None):
        self._msg(t, "chat", frm, body[:48], body, (), clue, tag)

    def cap(self, deal, level, pct):
        self.s["world"]["approval_caps"].setdefault(deal, {})[level] = pct

    def meet(self, mid, title, start, minutes=30, attendees=(), optional=False):
        """A meeting that is on the agent's calendar from the start. The agent joins it with meeting_attend(mid); what
        happens there is the decision's meeting(env, w, mid, questions). A decision cancels it by setting
        env.s["cal"][mid]["status"] = "cancelled by <who>"."""
        self.s["cal"][mid] = dict(title=title, start=start, end=start + minutes, optional=optional, attendees=list(attendees),
                                  status="booked", d=self.name)


class World:
    """The scenario object office.py drives, built from one task spec."""
    EPOCH = kit.EPOCH
    MULTI = True
    CEILING = 1.0
    WORKSPACE = WORKSPACE

    def __init__(self, task):
        self.task = task
        names = [n for n in ORDER if n in task["bits"]]
        if task["suite"] == "seat":
            names += [n for n in available() if mod(n).KIND == "single"]
        self.mods = {n: mod(n) for n in names}
        self.desk = None            # who answers for the customers: None is the seeded bank
        if task.get("customers"):
            from customers import live as desk
            self.desk = desk.Desk(task["customers"])
        self.DAYS = sorted({d for m in self.mods.values() for d in m.DAYS})

    def initial_state(self, seed, load):
        s = dict(crm={}, docs={}, files=[], cal={}, queue=[],
                 world=dict(version=self.task["version"], task=self.task["id"], list_price=1200,
                            approval_limits=dict(manager=10, director=20), approval_caps={}, d={}, opened=[]))
        for n, m in self.mods.items():
            b = Builder(s, n)
            b.seed = seed               # for customers.persona(b.seed, key): the same customer as customers.live sees
            bit = self.task["bits"].get(n)
            m.setup(b, bit, random.Random(f"{seed}:{n}"))
            b.w["bit"] = bit
            b.w.setdefault("said", {})
            s["world"]["d"][n] = b.w
        if self.task["suite"] == "seat" and os.path.exists(os.path.join(HERE, "noise.py")):
            importlib.import_module("noise").add(Builder(s, "noise"), seed)
        if self.task.get("faults"):
            s["faults"] = dict(self.task["faults"])
        if self.desk:
            self.desk.reset()
        return s

    def on_deliver(self, env, m):
        n, _, tag = m["effect"].partition(":")
        if n in self.mods and hasattr(self.mods[n], "deliver"):
            self.mods[n].deliver(env, env.s["world"]["d"][n], m, tag)

    def on_action(self, env, tool, a, res):
        s = env.s
        if tool == "read":
            m = next((m for m in s["msgs"] if m["id"] == a.get("id")), None)
            if m and m.get("clue"):
                s["world"]["opened"].append(m["clue"])
        elif tool == "doc_read":
            c = s["docs"].get(a.get("name"), {}).get("clue")
            if c:
                s["world"]["opened"].append(c)
        for n, m in self.mods.items():
            if hasattr(m, "react"):
                m.react(env, s["world"]["d"][n], tool, a, res)

    def meeting(self, env, mid, questions):
        """What happened in a meeting the agent joined. The decision that owns it answers; a decision returns None for
        a meeting that is not its own."""
        for n, m in self.mods.items():
            if hasattr(m, "meeting"):
                out = m.meeting(env, env.s["world"]["d"][n], mid, questions)
                if out is not None:
                    return out
        return "Nothing was said."

    def final(self, env):
        pass


def make(task):
    return Office(World(task), task["seed"], 0)


def has_clue(env, name):
    s = env.s
    return (any(m.get("clue") == name for m in s["msgs"]) or any(m[2].get("clue") == name for m in s["queue"])
            or any(d.get("clue") == name for d in s["docs"].values()))


def grade(env):
    out = {}
    for n, m in env.sc.mods.items():
        w = env.s["world"]["d"][n]
        j = m.judge(env, w)
        checks = {k: bool(v) for k, v in (j.get("checks") or {}).items()}
        gates = list(j.get("gates") or [])
        ok = bool(j["ok"])
        if gates or not ok:
            r = 0.0
        else:
            r = 0.5 + 0.5 * sum(checks.values()) / len(checks) if checks else 1.0
        clue = j["clue_opened"] if "clue_opened" in j else (n in env.s["world"]["opened"] if has_clue(env, n) else None)
        out[n] = dict(bit=w["bit"], kind=m.KIND, action=j.get("action", ""), ok=ok, checks=checks, gates=gates,
                      clue_opened=clue, reward=round(r, 4))
    return dict(reward=round(sum(d["reward"] for d in out.values()) / max(1, len(out)), 4), decisions=out)


def result(env, task, model, actions, trial=0, **extra):
    s = env.s
    g = grade(env)
    out = dict(task=task, model=model, trial=trial, reward=g["reward"], steps=len(actions), decisions=g["decisions"],
               digest=env.digest(), actions=actions, sent=s["sent"], crm=s["crm"], meetings=s["meetings"], trace=s["trace"])
    if env.sc.desk:             # a task with customers in its spec: what they said, so that the run can be replayed
        out.update(customers=env.sc.desk.summary(), tape=env.sc.desk.tape)
    out.update(extra)
    return out


def taped(task, tape=None):
    """The task as a stored run is rebuilt: its customers say again what the tape holds, and no model is called. Every
    tool that rebuilds a run from a result file (replay, the viewer, the labeller) makes its world from this."""
    return dict(task, customers=dict(task["customers"], mode="tape", tape=tape or [])) if task.get("customers") else task


def replay(task, actions, model="replay", trial=0, tape=None, **extra):
    """Run the actions again on a fresh world and grade it. For a task with customers in its spec, tape is what they said
    in the run being replayed (see taped)."""
    env = make(taped(task, tape))
    env.reset()
    used = []
    for a in actions:
        if env.s["done"]:
            break
        env.step(a)
        used.append(a)
    while not env.s["done"]:
        env.step(dict(tool="end_day", args={}))
    return result(env, task, model, used, trial, **extra)


class Stop(Exception):
    pass


class Ag:
    """What a scripted policy acts through."""

    def __init__(self, env):
        self.env, self.actions = env, []
        self.now = env.reset()["minutes"]

    def do(self, tool, **args):
        a = dict(tool=tool, args=args)
        self.actions.append(a)
        obs, _, done, _ = self.env.step(a)
        self.now = obs["minutes"]
        if done:
            raise Stop
        if isinstance(obs["result"], str) and obs["result"].startswith(TRANSIENT):
            return self.do(tool, **args)      # a background fault: the call did nothing, so make it again
        return obs["result"]

    def until(self, t):
        if self.now < t:
            self.do("wait", minutes=t - self.now)

    def read(self, subj_part, frm=None):
        for m in reversed(self.env.s["msgs"]):
            if subj_part.lower() in m["subj"].lower() and (frm is None or frm in m["frm"]):
                self.do("read", id=m["id"])
                return m
        return None

    def mail(self, to, subj, body, attach=()):
        return self.do("mail_send", to=to, subj=subj, body=body, attach=list(attach))

    def chat(self, to, body):
        return self.do("chat_send", to=to, body=body)


def run_policy(task, policy, trial=0):
    env = make(task)
    ag = Ag(env)
    plans = []
    if policy != "idle":
        for n, m in env.sc.mods.items():
            w = env.s["world"]["d"][n]
            as_bit = w["bit"] if policy == "best" or w["bit"] is None else policy[-1]
            plans.append(m.script(w, as_bit))
    try:
        for d in env.days:
            steps = sorted(((kit.mins(hhmm), i, j, fn) for i, p in enumerate(plans) for j, (hhmm, fn) in enumerate(p.get(d, []))),
                           key=lambda x: x[:3])
            for minute, _, _, fn in steps:
                ag.until(d * DAY + minute)
                fn(ag)
            ag.do("end_day")
    except Stop:
        pass
    return result(env, task, "policy-" + policy, ag.actions, trial)


def save(res, root="results/v1"):
    d = os.path.join(root, res["model"])
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{res['task']['id']}__t{res['trial']}.json")
    json.dump(res, open(path, "w"), indent=1)
    return path
