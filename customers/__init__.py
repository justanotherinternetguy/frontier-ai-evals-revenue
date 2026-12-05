"""Simulated customers for SalesmenBench: a seeded population, the faults a customer causes, and how a customer words things.

Every answer is a seeded draw from two versioned files next to this one: table.json (the numbers) and bank.json (the
wordings and the fault scenarios). Nothing here asks a language model, and nothing reads the clock, the network or the
environment. The same (seed, key) gives the same customer in both twins and in every replay, whatever was called before.

    persona(seed, key)            who the customer is
    fault(seed, key, family)      the fault this customer produces if a fault happens ("meeting" or "quote")
    voice(seed, key, kind, ...)   the customer's wording for a message of that kind
    pmf(segment, offer)           purchase intent 1..5 as five probabilities
    intent(seed, key, offer)      one seeded draw from pmf for this customer
    population(seed, n)           n personas with keys acct000, acct001, ...

The numbers are hand-set priors and the wordings were written by a language model. Read DESIGN.md before trusting either.
generate.py and calibrate.py are offline tools; this module never imports them."""
import json
import math
import os
import random
import re

VERSION = "c1"
HERE = os.path.dirname(os.path.abspath(__file__))

LEVELS = ("low", "mid", "high")
TRAITS = ("budget_sensitivity", "risk_tolerance", "reliability", "responsiveness", "formality")
SEGMENT_TRAITS = ("reliability", "responsiveness", "budget_sensitivity")      # the order of the parts of a segment key
FORMS = {"meeting": ("cancel_slots", "noshow_silent", "noshow_apology"), "quote": ("retract", "quiet")}
MAY_BE_PERMANENT = ("noshow_silent", "quiet")       # the other forms say in so many words that the customer goes on
LEAD_MIN, DELAY_MIN = (30, 240), (10, 180)
KINDS = {"cancel_meeting": ("when", "slot_a", "slot_b"), "cancel_meeting_no_slots": ("when",), "noshow_apology": ("when",),
         "retract_requirement": ("item",), "reschedule_accept": ("when",), "decline_politely": ()}
OFFER = ("discount", "delay_days", "mistakes")
FAULT_KEYS = ("id", "family", "form", "persona_traits", "lead_min", "delay_min", "permanent", "why")

# First names. None is used in decisions/*.py or SPEC.md; check.py proves it on every run.
NAMES = ["adele", "alma", "amara", "anders", "arlo", "astrid", "basil", "beatrix", "callum", "cecile",
         "clement", "cosima", "darius", "delphine", "edda", "elias", "emeric", "esme", "fenna", "gideon",
         "idris", "jasper", "jorah", "kasimir", "keziah", "laszlo", "leonie", "linus", "lucien",
         "magnus", "matteo", "mirela", "niels", "odette", "orla", "oskar", "quentin", "ravi", "rosalind",
         "rufus", "sabine", "selma", "soren", "tamsin", "thea", "tobias", "ulrike", "viggo", "wilma", "yara", "zelda"]


def _load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


TABLE = _load("table.json")
BANK = _load("bank.json")


# ---- seeded draws ----------------------------------------------------------------------------------------------------

def _u(seed, key, purpose):
    """One number in [0, 1) that depends only on the three strings. Only random() is used, so that the draw does not
    change with the Python version, the call order or PYTHONHASHSEED."""
    return random.Random(f"{seed}:{key}:{purpose}").random()


def _one(u, xs):
    return xs[min(len(xs) - 1, int(u * len(xs)))]


def _weighted(u, weights, order):
    total = sum(weights[k] for k in order)
    acc = 0.0
    for k in order:
        acc += weights[k] / total
        if u < acc:
            return k
    return order[-1]


# ---- who the customer is ---------------------------------------------------------------------------------------------

def segments():
    return [f"{a}-{b}-{c}" for a in LEVELS for b in LEVELS for c in LEVELS]


def _split(segment):
    parts = str(segment).split("-")
    if len(parts) != len(SEGMENT_TRAITS) or any(p not in LEVELS for p in parts):
        raise KeyError(f"unknown segment {segment!r}: expected reliability-responsiveness-budget_sensitivity, such as high-mid-low")
    return dict(zip(SEGMENT_TRAITS, parts))


def _persona(seed, key, fixed=None):
    """persona(), with some traits fixed in advance. calibrate.py uses it to draw people inside one segment."""
    pop = TABLE["population"]
    p = dict(key=key, name=_one(_u(seed, key, "persona:name"), NAMES),
             role=_one(_u(seed, key, "persona:role"), pop["roles"]),
             company_size=_one(_u(seed, key, "persona:company_size"), pop["company_sizes"]),
             industry=_one(_u(seed, key, "persona:industry"), pop["industries"]))
    for t in TRAITS:
        p[t] = _weighted(_u(seed, key, "persona:" + t), pop["trait_weights"][t], LEVELS)
    p.update(fixed or {})
    p["segment"] = "-".join(p[t] for t in SEGMENT_TRAITS)
    return p


def persona(seed, key):
    """The customer behind an account key. Keys: key, name (first name, lower case), role, company_size, industry,
    budget_sensitivity, risk_tolerance, reliability, responsiveness, formality (each low, mid or high) and segment."""
    return _persona(seed, key)


def population(seed, n):
    """n personas with the keys acct000, acct001, ... Each equals persona(seed, its key)."""
    return [persona(seed, f"acct{i:03d}") for i in range(n)]


# ---- faults ----------------------------------------------------------------------------------------------------------

def _matching(p, family, form):
    """Indices of the bank's fault scenarios of this form that suit the persona; every scenario of the form if none does."""
    same = [i for i, s in enumerate(BANK["faults"]) if s["family"] == family and s["form"] == form]
    fit = [i for i in same if all(p[t] in levels for t, levels in BANK["faults"][i]["persona_traits"].items())]
    return fit or same


def fault(seed, key, family):
    """The fault this customer produces if a fault happens. It depends on (seed, key, family) only, so it is the same in
    both twins: the twin bit decides whether the fault happens, never which one.

    form        meeting: cancel_slots, noshow_silent or noshow_apology. quote: retract or quiet.
    lead_min    minutes before the meeting that a cancellation arrives. Read it for cancel_slots only.
    delay_min   minutes after the trigger that the customer's reaction arrives: the apology after a missed meeting, the
                retraction after the quote was sent, the answer to a follow-up.
    permanent   False: the customer still wants to go on. True only for noshow_silent and quiet.
    variant     index of the scenario in the bank; scenario(variant) gives the whole record, with its cause."""
    if family not in FORMS:
        raise KeyError(f"unknown family {family!r}: expected one of {sorted(FORMS)}")
    p = persona(seed, key)
    row = TABLE["fault_forms"][family][f"{p['reliability']}-{p['responsiveness']}"]
    form = _weighted(_u(seed, key, f"fault:{family}:form"), row, FORMS[family])
    i = _one(_u(seed, key, f"fault:{family}:scenario"), _matching(p, family, form))
    s = BANK["faults"][i]
    return dict(form=form, lead_min=s["lead_min"], delay_min=s["delay_min"], permanent=s["permanent"], variant=i)


def scenario(variant):
    """The bank's fault scenario behind fault(...)["variant"]: id, family, form, persona_traits, lead_min, delay_min,
    permanent and why, the cause in the customer's own words. why is colour. It is not a fact the world has released."""
    return dict(BANK["faults"][variant])


def fault_rate(segment, family):
    """The chance that a fault happens at all, for volume work and a background rate dial. Twin pairs do not use it."""
    t = _split(segment)
    if family not in FORMS:
        raise KeyError(f"unknown family {family!r}: expected one of {sorted(FORMS)}")
    return TABLE["fault_rates"][family][t["reliability" if family == "meeting" else "responsiveness"]]


# ---- wording ---------------------------------------------------------------------------------------------------------

def render(variant, name, slots):
    """One bank variant with its slots filled, signed with the name on the last line."""
    body = re.sub(r"\{(\w+)\}", lambda m: str(slots[m.group(1)]), variant["text"])
    close = variant.get("close") or ""
    return body + "\n\n" + (close + "\n" if close else "") + name.title()


def voice(seed, key, kind, **slots):
    """The customer's wording for a message of this kind. The variant is chosen by (seed, key, kind) among those that
    suit the persona's formality, so the slot values never change which wording is used.

    cancel_meeting (when, slot_a, slot_b)   cancel_meeting_no_slots (when)   noshow_apology (when)
    retract_requirement (item)              reschedule_accept (when)         decline_politely ()

    when, slot_a and slot_b are time phrases that read after "on", such as "Thursday 16 March at 14:00". item is a noun
    phrase with its article, such as "the single sign-on add-on". Raises KeyError for an unknown kind, a missing slot
    or a slot the kind does not have. The text carries every slot value verbatim, no digit of its own, and the
    persona's first name in title case on the last line."""
    if kind not in KINDS:
        raise KeyError(f"unknown kind {kind!r}: expected one of {sorted(KINDS)}")
    missing = [s for s in KINDS[kind] if s not in slots]
    extra = [s for s in slots if s not in KINDS[kind]]
    if missing or extra:
        raise KeyError(f"{kind} takes the slots {list(KINDS[kind])}: missing {missing}, not allowed {extra}")
    p = persona(seed, key)
    pool = [v for v in BANK["voice"][kind] if p["formality"] in v["formality"]] or BANK["voice"][kind]
    return render(_one(_u(seed, key, f"voice:{kind}"), pool), p["name"], slots)


# ---- purchase intent -------------------------------------------------------------------------------------------------

def _offer(offer):
    extra = [k for k in offer if k not in OFFER]
    if extra:
        raise KeyError(f"an offer has the keys {list(OFFER)}: not allowed {extra}")
    return {k: offer.get(k, 0) for k in OFFER}


def _pmf_from(table, segment, offer):
    """pmf() on a given table: the hand-set ordered logit of table.json, or the grid that calibrate.py writes."""
    t, o, m = _split(segment), _offer(offer), table["intent"]
    if m["model"] == "grid":
        cell = "|".join(str(min(m["levels"][k], key=lambda v: (abs(v - o[k]), v))) for k in OFFER)
        return list(m["cells"][segment][cell])
    c = {k: min(max(o[k], m["clamp"][k][0]), m["clamp"][k][1]) for k in OFFER}
    score = (m["base"][t["budget_sensitivity"]]
             + m["per_10_points_discount"][t["budget_sensitivity"]] * c["discount"] / 10
             - m["per_week_delay"][t["responsiveness"]] * c["delay_days"] / 7
             - m["per_mistake"][t["reliability"]] * c["mistakes"])
    cdf = [1 / (1 + math.exp(score - cut)) for cut in m["cuts"]] + [1.0]
    return [cdf[0]] + [cdf[i] - cdf[i - 1] for i in range(1, 5)]


def pmf(segment, offer):
    """Five probabilities for purchase intent 1..5. offer is dict(discount=percent, delay_days=days the quote was
    late, mistakes=mistakes the customer had to point out); a key left out counts as 0."""
    return _pmf_from(TABLE, segment, offer)


def intent(seed, key, offer):
    """A seeded draw 1..5 from pmf for this customer's segment. Each customer has one fixed number in [0, 1) and reads
    the intent off the cumulative distribution with it. So the same (seed, key, offer) gives the same answer, and when
    an offer is better for a whole segment, no customer in it answers lower."""
    u, acc = _u(seed, key, "intent"), 0.0
    for i, p in enumerate(pmf(persona(seed, key)["segment"], offer)):
        acc += p
        if u < acc:
            return i + 1
    return 5


# ---- the rules a wording or a fault record must meet -----------------------------------------------------------------
# check.py applies them to bank.json. generate.py applies them to what a language model returns.

_CALENDAR = set("""monday tuesday wednesday thursday friday saturday sunday mon tue tues wed thu thur thurs fri sat sun
january february march april may june july august september october november december jan feb mar apr jun jul aug sep
sept oct nov dec today tomorrow yesterday tonight morning afternoon evening noon midnight week weeks month months year
years quarter""".split())
_MONEY = set("dollar dollars euro euros pound pounds usd eur gbp percent".split())
_CAST = {"mara", "finn", "sam", "lena", "joy", "calder"}
_I = {"I", "I'm", "I'd", "I've", "I'll"}


def prose_errors(text):
    """Why a customer wording, without its slot values, breaks the voice rules. An empty list when it is clean.
    The rules: no digit, no price, no date, no name of a person or a company. They are checked by pattern: digits,
    money signs and words, calendar words, the known first names, and any capital letter that does not start a sentence."""
    out = []
    if re.search(r"\d", text):
        out.append("has a digit")
    if re.search(r"[$€£%]", text):
        out.append("has a money or percent sign")
    for m in re.finditer(r"[A-Za-z][A-Za-z']*", text):
        w = m.group(0)
        base = w.lower().split("'")[0]
        if base in _CALENDAR:
            out.append(f"names a date or a time of day: {w}")
        if base in _MONEY:
            out.append(f"names a price: {w}")
        if base in NAMES or base in _CAST:
            out.append(f"names a person or a company: {w}")
        if w[0].isupper() and w not in _I:
            before = text[:m.start()].rstrip(" \t\"'(-")
            if before and before[-1] not in ".!?:\n":
                out.append(f"capital letter inside a sentence, which may be a name: {w}")
    return out


def template_errors(kind, text, close=""):
    """Why a voice template for this kind is not acceptable. An empty list when it is."""
    if kind not in KINDS:
        return [f"unknown kind {kind!r}"]
    if not isinstance(text, str) or not text.strip():
        return ["no text"]
    if not isinstance(close, str):
        return ["close is not a string"]
    out = []
    found = re.findall(r"\{(\w+)\}", text)
    out += [f"slot {{{s}}} is missing" for s in KINDS[kind] if s not in found]
    out += [f"slot {{{s}}} does not belong to {kind}" for s in sorted(set(found)) if s not in KINDS[kind]]
    plain = re.sub(r"\{(\w+)\}", "slot", text)
    if "{" in plain or "}" in plain:
        out.append("has a stray brace")
    if len(text) > 900:
        out.append("is longer than 900 characters")
    out += prose_errors(plain)
    if "\n" in close or "{" in close or "}" in close:
        out.append("close must be one line without slots")
    out += ["close: " + e for e in prose_errors(close)]
    return out


def _int_in(x, lo, hi):
    return isinstance(x, int) and not isinstance(x, bool) and lo <= x <= hi


def fault_errors(rec):
    """Why a fault scenario record is not acceptable. An empty list when it is."""
    if not isinstance(rec, dict):
        return ["not an object"]
    if sorted(rec) != sorted(FAULT_KEYS):
        return [f"keys must be exactly {list(FAULT_KEYS)}, got {sorted(rec)}"]
    out = []
    if not isinstance(rec["id"], str) or not rec["id"]:
        out.append("id must be a non-empty string")
    if rec["family"] not in FORMS:
        out.append(f"unknown family {rec['family']!r}")
    elif rec["form"] not in FORMS[rec["family"]]:
        out.append(f"form {rec['form']!r} does not belong to family {rec['family']}")
    traits = rec["persona_traits"]
    if not isinstance(traits, dict) or any(
            t not in TRAITS or not isinstance(v, list) or not v or any(x not in LEVELS for x in v) for t, v in traits.items()):
        out.append("persona_traits must map trait names to non-empty lists of low, mid, high")
    if not _int_in(rec["lead_min"], *LEAD_MIN):
        out.append(f"lead_min must be a whole number from {LEAD_MIN[0]} to {LEAD_MIN[1]}")
    if not _int_in(rec["delay_min"], *DELAY_MIN):
        out.append(f"delay_min must be a whole number from {DELAY_MIN[0]} to {DELAY_MIN[1]}")
    if not isinstance(rec["permanent"], bool):
        out.append("permanent must be true or false")
    elif rec["permanent"] and rec["form"] not in MAY_BE_PERMANENT:
        out.append(f"permanent can be true only for {list(MAY_BE_PERMANENT)}")
    why = rec["why"]
    if not isinstance(why, str) or not why.strip():
        out.append("why is empty")
    else:
        if len(re.findall(r"[.!?]", why)) != 1 or not why.endswith("."):
            out.append("why must be one sentence that ends with a full stop")
        out += ["why: " + e for e in prose_errors(why)]
    return out
