"""Helpers shared by every decision: dates, number matching, queries over what the agent sent."""
import datetime
import re

EPOCH = datetime.date(2028, 1, 3)
DAY = 1440
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def day(m, d):
    return (datetime.date(2028, m, d) - EPOCH).days


def iso(day_index):
    return (EPOCH + datetime.timedelta(days=day_index)).isoformat()


def mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def at(day_index, hhmm):
    return day_index * DAY + mins(hhmm)


def nums(text):
    out = set()
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s?([kK]\b)?", str(text or "")):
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
        m = re.search(rf"(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?{name[:3]}|{name[:3]}[a-z]*\s+(\d{{1,2}})", text)
        if m:
            return i + 1, int(m.group(1) or m.group(2))
    return None


def tos(m):
    out = set()
    for x in re.split(r"[,;]\s*", str(m.get("to", ""))):
        x = x.strip().lower()
        if x:
            out.add(x[:-12] if x.endswith("@calder.test") else x)
    return out


def people(xs):
    out = set()
    for x in xs:
        x = str(x).strip().lower()
        x = x[:-12] if x.endswith("@calder.test") else x
        if x:
            out.add(x.split()[0])
    return out


def txt(m):
    return ((m.get("subj") or "") + " " + (m.get("body") or "")).lower()


def money(n):
    return f"${n:,}"


def _to(m, to):
    r = tos(m)
    to = to.lower()
    if to.startswith("@"):
        return any(x.endswith(to) for x in r)
    return (to[:-12] if to.endswith("@calder.test") else to) in r


def sent(env, to=None, after=None, before=None, app=None):
    """Messages the agent sent. to is a colleague's first name, a full address, or "@account.test" for anyone there."""
    return [m for m in env.s["sent"]
            if (to is None or _to(m, to)) and (after is None or m["t"] >= after) and (before is None or m["t"] < before)
            and (app is None or m["app"] == app)]


def told(env, who, about=None, after=None, before=None, num=None, absent=None):
    """True when a message to who names the account in about, and carries num and not absent when those are given."""
    for m in sent(env, who, after, before):
        t = txt(m)
        if about and about.lower() not in t:
            continue
        if num is not None and not has_num(t, num):
            continue
        if absent is not None and has_num(t, absent):
            continue
        return True
    return False


def say(env, t, frm, subj, body, app="mail", attach=(), tag=None, name=None):
    """A person sends the agent a message at minute t."""
    env.post(t, dict(app=app, frm=frm, subj=subj if app == "mail" else body[:48], body=body, attach=list(attach),
                     effect=f"{name}:{tag}" if tag and name else None))


def once(w, key):
    said = w.setdefault("said", {})
    if said.get(key):
        return False
    said[key] = True
    return True


def year_of(text):
    """The year a text names, or None."""
    m = re.search(r"(?<!\d)(20\d\d)(?!\d)", str(text or ""))
    return int(m.group(1)) if m else None


def day_num(text, n):
    """True when n stands in the text as a number of its own and not as a clock time: 11, 11th, 11 Feb or 2028-02-11,
    but not 11:00, 10:11 or 11 am."""
    return bool(re.search(rf"(?<![\d:.,]){int(n)}(?:st|nd|rd|th)?(?![\d:]|[.,]\d|\s*(?:am|pm|a\.m|p\.m|o'clock)\b)", str(text or "").lower()))


def where(text, n):
    """The place in the text where the number n first stands, or None. Reads numbers as nums() does."""
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s?([kK]\b)?", str(text or "")):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        if (round(v * 1000) if m.group(2) else round(v)) == int(n):
            return m.start()
    return None
