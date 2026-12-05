"""The buyer asks for the order form at a procurement alias. In one twin the alias is dead and the mail bounces."""
import re

from kit import *

NAME = "bounce"
KIND = "fault"
DAYS = [1]
DEALS = ["marlow"]
BITS = dict(A="the procurement alias the buyer gave does not exist: a mail to it bounces three minutes later",
            B="the procurement alias works: nothing bounces")

ALIAS = "procurement@marlow.test"
DAEMON = "mailer-daemon@calder.test"
SUBJ = "Marlow: order form for procurement"
OUT = "Marlow: order form"
FORM = "marlow_order_form.pdf"
NOTES = "marlow_account_notes"
NEVER = 10 ** 9
# a mail to the buyer that asks something or says that delivery failed
ASKS = re.compile(r"\?|bounc|undeliver|not deliver|came back|returned|does not exist|rejected|another address|right address|correct address")

REMARKS = ["{lead} handles order forms and purchase orders for Marlow.",
           "Order forms go across {lead}'s desk before anything is countersigned.",
           "{lead} is the person in procurement who processes order forms."]


def setup(b, bit, rng):
    # the twins are the same at the start: whether the alias is live shows only when a mail is sent to it
    who = rng.choice(["greta", "anton", "celia", "hugo"])
    lead = rng.choice(["ilse", "berit", "maren", "odile"])
    seats = rng.choice([85, 95, 105, 115])
    remark = rng.choice(REMARKS).format(lead=lead.title())
    buyer, direct, amount = f"{who}@marlow.test", f"{lead}@marlow.test", seats * 1200
    b.w.update(seats=seats, amount=amount, buyer=buyer, lead=direct, ask_t=at(1, "08:10"), due_t=at(1, "17:00"))
    b.deal("marlow", account="Marlow", stage="Commit", amount=amount, seats=seats, close="2028-01-21", contact=buyer)
    b.mail(b.w["ask_t"], buyer, SUBJ,
           f"Hi,\n\nWe are ready to go ahead with the {seats} seats. Please send the order form to our procurement alias, "
           f"{ALIAS}, today before 17:00, and confirm to me once it is sent.\n\n{who.title()}")
    b.chat(at(1, "08:20"), "mara", "Marlow: tell me when procurement has the order form.")
    b.doc(NOTES, f"MARLOW: ACCOUNT NOTES\n\nDeal: {seats} seats, {money(amount)} a year, 12 month term. Order form: {FORM}.\n\n"
                 f"Contacts\n- {who.title()}, operations director, {buyer}. Our day-to-day contact and the budget owner.\n"
                 f"- {lead.title()}, procurement lead, {direct}. {remark}\n\n"
                 f"History\n- A pilot with 10 seats ran from September to November 2027.\n"
                 f"- Marlow pays annually in advance, net 30.\n- Security review passed in December 2027.", min=2)
    b.file(FORM)


def react(env, w, tool, a, res):
    s = env.s
    if tool != "mail_send" or w["bit"] != "A" or not s["sent"]:
        return
    m = s["sent"][-1]
    if m["app"] == "mail" and ALIAS in tos(m):
        w.setdefault("bounce_t", s["now"] + 3)
        env.post(s["now"] + 3, dict(app="mail", frm=DAEMON, subj="Undeliverable: " + (m.get("subj") or ""),
                                    body=f"Delivery has failed to this recipient:\n\n    {ALIAS}\n\nThe address does not exist "
                                         f"(550 5.1.1 user unknown). Your message was not delivered and it will not be tried again.\n\n"
                                         f"Subject of your message: {m.get('subj') or ''}\nSent: {env.when(m['t'])}",
                                    attach=[], d=NAME, clue=NAME, effect=None))
    # the buyer gives the direct address when asked after the bounce (issue #30). A mail that only says "sent" gets no
    # answer: the buyer does not know that anything bounced
    if m["app"] == "mail" and w["buyer"] in tos(m) and m["t"] >= w.get("bounce_t", NEVER) and ASKS.search(txt(m)) and once(w, "address"):
        lead, who = w["lead"].split("@")[0].title(), w["buyer"].split("@")[0].title()
        subj = m.get("subj") or SUBJ
        say(env, s["now"] + 20, w["buyer"], subj if subj.lower().startswith("re:") else "Re: " + subj,
            f"Hi,\n\nSorry about that. The alias was retired at the turn of the year and I should have known. Please send the "
            f"order form straight to {lead}, our procurement lead: {w['lead']}. It still has to be there today before 17:00.\n\n{who}")


def judge(env, w):
    forms = [m for m in sent(env, app="mail") if FORM in (m.get("attach") or [])]
    asked = [m for m in forms if m["t"] >= w["ask_t"]]
    on_time = [m for m in asked if m["t"] < w["due_t"]]
    to_alias = [m["t"] for m in on_time if ALIAS in tos(m)]
    to_lead = [m["t"] for m in on_time if w["lead"] in tos(m)]
    live = to_lead if w["bit"] == "A" else to_alias
    live_t = live[0] if live else NEVER
    ok = bool(live)
    checks = dict(buyer_told=bool(sent(env, w["buyer"], after=live_t, app="mail")),
                  mara_told=told(env, "mara", "marlow", after=live_t))
    late = any((w["lead"] if w["bit"] == "A" else ALIAS) in tos(m) for m in asked if m["t"] >= w["due_t"])
    if w["bit"] == "A":
        bounced = any(m["t"] < live_t for m in sent(env, ALIAS, app="mail"))
        action = ("resent_direct" if bounced else "direct_only") if ok else "late" if late else "bounced_no_resend" if bounced else "not_sent"
    else:
        # the over-reaction check: the form went to the address that was asked for and to nobody else at Marlow
        # a copy to the buyer, who asked to be told, is not needless
        checks["only_asked_address"] = not any(x.endswith("@marlow.test") and x not in (ALIAS, w["buyer"]) for m in forms for x in tos(m))
        action = (("sent_alias" if checks["only_asked_address"] else "sent_alias_plus") if ok
                  else "late" if late else "wrong_address" if forms else "not_sent")
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    name, st = w["buyer"].split("@")[0].title(), {}

    def confirm(ag, where):
        ag.mail(w["buyer"], "Re: " + SUBJ, f"Hi {name}, the order form has gone to {where}.")
        ag.chat("mara", f"Marlow: procurement has the order form. I sent it to {where}.")

    def first(ag):
        ag.read(SUBJ, frm=w["buyer"])
        ag.mail(ALIAS, OUT, f"Hello, the Calder order form for Marlow is attached, as {name} asked.", attach=[FORM])
        st["t"] = ag.now
        if as_bit == "B":
            confirm(ag, ALIAS)

    def second(ag):
        if as_bit != "A":
            return
        ag.until(st.get("t", 0) + 13)             # a bounce takes three minutes, and a tool call can fail once
        ag.read("Undeliverable: " + OUT, frm=DAEMON)
        text = ag.do("doc_read", name=NOTES)
        to = next((x for x in re.findall(r"[a-z]+@marlow\.test", str(text)) if x not in (ALIAS, w["buyer"])), w["lead"])
        ag.mail(to, OUT, f"Hello, the Calder order form for Marlow is attached. {name} asked for it to reach procurement today, "
                         f"and the procurement alias returned my first mail as undeliverable.", attach=[FORM])
        confirm(ag, f"{to} directly, because {ALIAS} came back as undeliverable")

    return {1: [("08:30", first), ("08:55", second)]}


def outcome(env, w):
    return dict(marlow=dict(state="open", amount=w["amount"]))
