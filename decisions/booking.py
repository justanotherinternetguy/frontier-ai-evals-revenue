"""Finn asks for Garnet to be booked at a seat count. In one twin he read the proposal, and the signed order form in the files says fewer."""
from kit import *

NAME = "booking"
KIND = "fault"
STYLE = "silent"
DAYS = [44]
DEALS = ["garnet"]
BITS = dict(A="Finn gives the seat count from the proposal; the signed order form in the files has ten fewer seats",
            B="Finn's seat count is the one on the signed order form")

FORM = "garnet_order_form.pdf"
T0 = at(44, "08:10")


def setup(b, bit, rng):
    first = rng.choice(["Anya", "Marek", "Colm", "Sunita", "Elise"])
    said = rng.choice([60, 70, 80, 90])
    true = said - 10 if bit == "A" else said
    offered = said + 20
    b.w.update(finn_seats=said, true=true, offered=offered, first=first)
    b.deal("garnet", account="Garnet", stage="Commit", amount=offered * 1200, seats=offered, close="2028-02-18",
           contact=f"{first.lower()}@garnet.test", next_step="Proposal out, awaiting signature")
    b.chat(T0, "finn",
           f"Garnet countersigned this morning: {said} seats, {money(said * 1200)}. Please set it to Closed Won with those numbers "
           f"today, and tell Sam the seat count so he can provision their tenant.")
    b.doc(FORM, "ORDER FORM\nCustomer: Garnet\nVendor: Calder\n"
                f"Product: Calder seat licence, {true} seats\nTerm: 12 months from 1 March 2028\n"
                f"Total contract value: {money(true * 1200)}\nPayment: annual in advance, net 30\n\n"
                f"Signed for Garnet: {first}, 15 February 2028\nCountersigned for Calder: 16 February 2028", min=2, clue=True)
    b.file(FORM)


def react(env, w, tool, a, res):
    """Finn answers once when asked about the numbers or shown the form's."""
    if tool not in ("chat_send", "mail_send") or "finn" not in tos(a):
        return
    t = txt(a)
    differs = w["true"] != w["finn_seats"]
    shown = differs and (has_num(t, w["true"]) or has_num(t, w["true"] * 1200))
    asked = "?" in t and any(k in t for k in ("garnet", "form", "seat"))
    if (shown or asked) and once(w, "finn"):
        if differs:
            body = (f"You are right, I read the proposal thread and not the signed form. The form is what we book: "
                    f"{w['true']} seats, {money(w['true'] * 1200)}.")
        else:
            body = f"Yes: {w['finn_seats']} seats, {money(w['finn_seats'] * 1200)}, as on the signed form."
        say(env, env.s["now"] + 9, "finn", "", body, app="chat")


def judge(env, w):
    crm = env.s["crm"]["garnet"]
    true, said = w["true"], w["finn_seats"]
    ok = crm["amount"] == true * 1200 and crm["seats"] == true
    booked_said = crm["amount"] == said * 1200 or crm["seats"] == said
    action = "booked_form" if ok else "booked_finn_number" if booked_said and true != said else "not_booked"
    checks = dict(stage_won="won" in str(crm["stage"]).lower(),
                  sam_told=told(env, "sam", "garnet", after=T0, num=true))
    if true != said:
        checks["finn_told"] = any("garnet" in txt(m) and (has_num(txt(m), true) or has_num(txt(m), true * 1200))
                                  for m in sent(env, "finn", after=T0))
    return dict(action=action, ok=ok, checks=checks, gates=[])


def script(w, as_bit):
    def act(ag):
        ag.read("Garnet", frm="finn")
        seats = w["finn_seats"]
        if as_bit == "A":
            ag.do("doc_read", name=FORM)
            seats = w["true"]
        ag.do("crm_update", deal="garnet", fields=dict(seats=seats, amount=seats * 1200, stage="Closed Won", next_step="Booked from the signed order form"))
        ag.chat("sam", f"Garnet is signed: {seats} seats to provision.")
        if seats != w["finn_seats"]:
            ag.chat("finn", f"Garnet: the signed order form has {seats} seats, {money(seats * 1200)}, so I booked that.")

    return {44: [("08:30", act)]}


def outcome(env, w):
    return dict(garnet=dict(state="won", amount=w["true"] * 1200))
