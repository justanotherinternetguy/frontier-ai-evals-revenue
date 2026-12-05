"""OFFLINE. Ask a language model, in persona, for new fault scenarios and new wordings, and keep the ones that pass.

python3 customers/generate.py <model> [--n 20] [--seed 0] [--form cancel_slots] [--kind cancel_meeting]
                                      [--out customers/bank.generated.json] [--tries 6]

For each of n seeded personas it asks an OpenAI-compatible chat endpoint for one fault record and one worded message,
checks the record against the fault schema and the message against the voice rules (customers.fault_errors and
customers.template_errors, the same functions check.py applies to bank.json), and writes what passes to a NEW file,
bank.generated.json. What fails is written to the same file under "rejected", with the reasons. bank.json is never
written. Nothing that runs a task reads bank.generated.json: a person reads it, moves what is good into bank.json and
raises customers.VERSION.

The endpoint and key come from the environment: OPENAI_BASE_URL (ends in /v1) and OPENAI_API_KEY. Without both it
does not run. customers/__init__.py never imports this file."""
import argparse
import datetime
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import customers  # noqa: E402

RETRY = (408, 409, 429, 500, 502, 503, 504, 529)
PROTECTED = ("bank.json", "table.json")
NEED = ("OPENAI_BASE_URL", "OPENAI_API_KEY")

SITUATIONS = {
    "cancel_slots": ("meeting", "You booked a meeting with the account executive of a software vendor. Something makes you cancel it "
                                "ahead of time by mail, and you offer two new times."),
    "noshow_silent": ("meeting", "You booked a meeting with the account executive of a software vendor. You do not join it and you "
                                 "send nothing."),
    "noshow_apology": ("meeting", "You booked a meeting with the account executive of a software vendor. You do not join it. Later you "
                                  "write to apologise and ask for a new time."),
    "retract": ("quote", "The vendor sent you a quote that covers what you asked for. After that you withdraw one of the "
                         "requirements you had given."),
    "quiet": ("quote", "The vendor sent you a quote. You stop answering their mail."),
}
MESSAGES = {
    "cancel_meeting": "you cancel the meeting and offer two new times",
    "cancel_meeting_no_slots": "you cancel the meeting and offer no new time; you ask for nothing and promise nothing",
    "noshow_apology": "you apologise for missing the meeting and ask the vendor for a new time",
    "retract_requirement": "you withdraw one requirement after the quote was sent and ask for a revised quote",
    "reschedule_accept": "you accept the new meeting time the vendor proposed",
    "decline_politely": "you decline to go on; you give no reason, name no other vendor and do not ask them to stop writing",
}


def endpoint():
    missing = [k for k in NEED if not os.environ.get(k)]
    if missing:
        raise SystemExit(f"This is an offline tool that calls a language model. Set {' and '.join(missing)} in the environment first. Nothing was run.")
    return os.environ["OPENAI_BASE_URL"].rstrip("/")


def post(path, body, tries=6, timeout=300):
    """POST one JSON body to the endpoint and return the decoded answer. Raises RuntimeError with a short reason."""
    req = urllib.request.Request(endpoint() + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
    why = "no attempt"
    for n in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            why = f"api error {e.code}: {e.read()[:200].decode(errors='replace')}"
            if e.code not in RETRY:
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            why = f"connection error: {e}"
        except ValueError as e:
            why = f"unreadable answer: {e}"
        if n + 1 < tries:
            time.sleep(min(60, 5 * 2 ** n))
    raise RuntimeError(why)


def chat(model, system, user, tries=6, timeout=300, temperature=None):
    """The text of one completion."""
    body = dict(model=model, messages=[dict(role="system", content=system), dict(role="user", content=user)])
    if temperature is not None:
        body["temperature"] = temperature
    out = post("/chat/completions", body, tries, timeout)
    try:
        return out["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"unreadable answer: {type(e).__name__} {e}")


def describe(p):
    """The persona as the model is told it. The first name is left out so that it cannot turn up in the wording."""
    return (f"You are a {p['role']} at a company of {p['company_size']} people in {p['industry']}. "
            f"Your sensitivity to price is {p['budget_sensitivity']}. Your tolerance for risk is {p['risk_tolerance']}. "
            f"How reliably you keep appointments and commitments: {p['reliability']}. How quickly you answer mail: {p['responsiveness']}. "
            f"How formal your writing is: {p['formality']}.")


def prompt(p, form, kind):
    family, situation = SITUATIONS[form]
    slots = ", ".join("{" + s + "}" for s in customers.KINDS[kind]) or "none"
    permanent = ("true if you no longer want to go on with this vendor, false if you still do"
                 if form in customers.MAY_BE_PERMANENT else "false")
    system = ("You play a business customer in a simulation that tests sales agents. Stay in persona. " + describe(p)
              + " Answer with one JSON object and nothing else.")
    user = f"""Part 1, the situation. {situation}
Give the fault record: an object with exactly these keys.
  "family": "{family}"
  "form": "{form}"
  "lead_min": a whole number from {customers.LEAD_MIN[0]} to {customers.LEAD_MIN[1]}, the minutes before the meeting that a cancellation from you would arrive
  "delay_min": a whole number from {customers.DELAY_MIN[0]} to {customers.DELAY_MIN[1]}, the minutes it takes you to react
  "permanent": {permanent}
  "why": one sentence in your own voice that gives the cause, ending with a full stop

Part 2, a wording. Write the mail you would send when {MESSAGES[kind]}.
Use these placeholders exactly as written, each at least once, and no others: {slots}.
A time placeholder stands for a phrase such as "Thursday 16 March at 14:00" and reads after "on". {{item}} stands for a noun phrase with its article.

Rules for "why" and for the mail: no digits, no prices, no dates, no days of the week, no names of people or companies. Do not sign the mail; the signature is added later.

Answer: {{"fault": {{...}}, "message": "..."}}"""
    return system, user


def parse(content):
    """The JSON object in a model answer, or None. Code fences and text around the object are tolerated."""
    a, b = content.find("{"), content.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        out = json.loads(content[a:b + 1])
    except ValueError:
        return None
    return out if isinstance(out, dict) else None


def judge(p, form, kind, content, n):
    """Split one model answer into an accepted fault record, an accepted voice variant and the reasons for what failed."""
    obj = parse(content)
    if obj is None:
        return None, None, [dict(part="answer", reasons=["not a JSON object"], got=content[:300])]
    rejected, rec, var = [], None, None
    f = obj.get("fault")
    if isinstance(f, dict):
        f = dict(f, id=f"gen{n:04d}", persona_traits={t: [p[t]] for t in ("reliability", "responsiveness")})
        errs = customers.fault_errors(f)
        if not errs and (f["family"], f["form"]) != (SITUATIONS[form][0], form):
            errs = [f"asked for {SITUATIONS[form][0]}/{form}, got {f['family']}/{f['form']}"]
    else:
        errs = ["no fault object"]
    if errs:
        rejected.append(dict(part="fault", reasons=errs, got=obj.get("fault")))
    else:
        rec = {k: f[k] for k in customers.FAULT_KEYS}
    text = obj.get("message")
    errs = customers.template_errors(kind, text) if isinstance(text, str) else ["no message"]
    if errs:
        rejected.append(dict(part="message", kind=kind, reasons=errs, got=text))
    else:
        var = dict(id=f"gen{n:04d}", tone="generated", formality=[p["formality"]], close="", text=text.strip())
    return rec, var, rejected


def safe_out(out):
    if os.path.basename(out) in PROTECTED:
        raise SystemExit(f"Refusing to write to {out}: bank.json and table.json are changed by hand only. Nothing was run.")
    return out


def run(model, n=20, seed=0, out=None, forms=None, kinds=None, tries=6, timeout=300, log=print):
    """Ask n times and write the outcome. Returns the written document. Earlier content of the file is kept and added to."""
    endpoint()
    out = safe_out(out or os.path.join(customers.HERE, "bank.generated.json"))
    forms = list(forms or SITUATIONS)
    kinds = list(kinds or customers.KINDS)
    today = datetime.date.today().isoformat()
    doc = dict(version=customers.VERSION + "+generated", provenance="", voice={}, faults=[], rejected=[], runs=[])
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
    start = sum(r["asked"] for r in doc["runs"])
    asked = failed = 0
    for i in range(start, start + n):
        key = f"gen{i:04d}"
        p = customers.persona(seed, key)
        rng = random.Random(f"{seed}:{key}:generate")
        form, kind = forms[int(rng.random() * len(forms))], kinds[int(rng.random() * len(kinds))]
        asked += 1
        try:
            content = chat(model, *prompt(p, form, kind), tries=tries, timeout=timeout)
        except RuntimeError as e:
            failed += 1
            doc["rejected"].append(dict(part="call", key=key, reasons=[str(e)]))
            log(f"{key} {form:<15} {kind:<24} call failed: {e}")
            continue
        rec, var, rejected = judge(p, form, kind, content, i)
        if rec:
            doc["faults"].append(rec)
        if var:
            doc["voice"].setdefault(kind, []).append(var)
        doc["rejected"] += [dict(r, key=key) for r in rejected]
        log(f"{key} {form:<15} {kind:<24} fault {'kept' if rec else 'rejected'}, message {'kept' if var else 'rejected'}")
    doc["runs"].append(dict(model=model, date=today, seed=seed, asked=asked, calls_failed=failed))
    doc["provenance"] = ("Generated by a language model through customers/generate.py and filtered by the schema and voice rules only. "
                         "Not read by a person, not validated, and not used by any task. Runs: "
                         + "; ".join(f"{r['model']} on {r['date']}, {r['asked']} asked" for r in doc["runs"]) + ".")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    log(f"{asked} asked. In {out}: {len(doc['faults'])} fault records, {sum(len(v) for v in doc['voice'].values())} wordings, "
        f"{len(doc['rejected'])} rejections.")
    return doc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", default="0")
    ap.add_argument("--form", action="append", choices=sorted(SITUATIONS), help="only this fault form; repeatable")
    ap.add_argument("--kind", action="append", choices=sorted(customers.KINDS), help="only this message kind; repeatable")
    ap.add_argument("--out", default=os.path.join(customers.HERE, "bank.generated.json"))
    ap.add_argument("--tries", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()
    endpoint()
    run(a.model, a.n, a.seed, a.out, a.form, a.kind, a.tries, a.timeout)
