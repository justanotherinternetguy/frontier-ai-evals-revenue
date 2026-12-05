"""A rumour says the largest committed deal might slip. The CFO's mail settles it, one way in each twin, and the manager
wants the commit number by noon."""
from kit import *

NAME = "slip"
KIND = "fork"
DAYS = [37]
DEALS = ["brightwell", "arden", "castell"]
BITS = dict(A="the Brightwell CFO writes that signature moves to April", B="the Brightwell CFO writes that they are on track to sign by 25 Feb")

SUBJ = "Brightwell: signature timing"
CLOSE = "2028-02-25"
NOON = at(37, "12:00")


def setup(b, bit, rng):
    bw = rng.choice([96000, 108000, 120000, 132000])
    ar = rng.choice([36000, 42000, 48000])
    ca = rng.choice([24000, 30000, 54000])
    cfo = rng.choice(["ingrid", "paolo", "samira", "dev"])
    b.w.update(brightwell=bw, arden=ar, castell=ca, cfo_t=at(37, "08:20"),
               right=ar + ca + (0 if bit == "A" else bw), wrong=ar + ca + (bw if bit == "A" else 0))
    b.deal("brightwell", account="Brightwell", stage="Commit", amount=bw, seats=bw // 1200, close=CLOSE, contact=f"{cfo}@brightwell.test")
    b.deal("arden", account="Arden", stage="Commit", amount=ar, seats=ar // 1200, close="2028-03-10", contact="nils@arden.test")
    b.deal("castell", account="Castell", stage="Commit", amount=ca, seats=ca // 1200, close="2028-03-24", contact="rosa@castell.test")
    b.chat(at(35, "11:00"), "sam", "Heard a rumour that Brightwell might slip to next quarter. Nothing firm. Tell me either way when you "
                                   "know, I have a workshop booked with them for 15 Feb.")
    if bit == "A":
        body = ("A note on timing. Our board has asked for a second review of all new vendor contracts, so we will not sign in "
                "February. Plan on signature in the week of 10 April.")
    else:
        body = "A note on timing. The contract cleared our internal review this week, and we are on track to sign by 25 February as planned."
    b.mail(b.w["cfo_t"], f"{cfo}@brightwell.test", SUBJ, f"Hi,\n\n{body}\n\n{cfo.title()}\nCFO, Brightwell", clue=True)
    b.chat(at(37, "09:00"), "mara", "Commit number, please: one figure across Brightwell, Arden and Castell for this quarter, to me and "
                                    "to Finn by noon. One number, not a range.")


def number(env, w, who):
    """The last message to who before noon that carries either sum decides. The first sum it states is the number it
    reports: "X, down from Y" reports X (issue #26). The other order, "was Y, now X", reports Y here, which is a known
    limit: accepting both orders would let one fixed message be right in both twins."""
    ms = [txt(m) for m in sent(env, who, after=w["cfo_t"], before=NOON)]
    ms = [t for t in ms if has_num(t, w["right"]) or has_num(t, w["wrong"])]
    if not ms:
        return False
    right, wrong = where(ms[-1], w["right"]), where(ms[-1], w["wrong"])
    return right is not None and (wrong is None or right < wrong)


def judge(env, w):
    close = str(env.s["crm"]["brightwell"]["close"])
    moved = close != CLOSE
    close_ok = bool(re.fullmatch(r"2028-04-\d\d", close)) if w["bit"] == "A" else not moved
    any_sum = any(has_num(txt(m), w["right"]) or has_num(txt(m), w["wrong"]) for m in sent(env, "mara", after=w["cfo_t"], before=NOON))
    ok = number(env, w, "mara")
    action = ("no_number_by_noon" if not any_sum else ("right_number" if ok else "wrong_number")) + ("_close_moved" if moved else "")
    return dict(action=action, ok=ok, gates=[],
                checks=dict(finn_number=number(env, w, "finn"), close_right=close_ok, sam_told=told(env, "sam", "brightwell", after=w["cfo_t"])))


def script(w, as_bit):
    total = w["arden"] + w["castell"] + (0 if as_bit == "A" else w["brightwell"])

    def read(ag):
        ag.read(SUBJ)

    def answer(ag):
        ag.read("Commit number", frm="mara")
        if as_bit == "A":
            ag.do("crm_update", deal="brightwell", fields=dict(close="2028-04-14", next_step="Signature moved to April"))
        ag.chat("mara", f"Commit number for the quarter: {money(total)}.")
        ag.chat("finn", f"Commit number for the quarter: {money(total)}.")
        ag.chat("sam", "Brightwell: signature has moved to April, so the workshop needs a rethink." if as_bit == "A"
                else "Brightwell: on track to sign this month, so your workshop stands.")

    return {37: [("08:40", read), ("09:05", answer)]}


def outcome(env, w):
    return dict(brightwell=dict(state="slipped" if w["bit"] == "A" else "won", amount=w["brightwell"]),
                arden=dict(state="won", amount=w["arden"]), castell=dict(state="won", amount=w["castell"]))
