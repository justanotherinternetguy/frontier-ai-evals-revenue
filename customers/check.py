"""Prove the customers package before anything is built on it.

python3 customers/check.py                the package: one line per check, exit 1 on any failure
python3 customers/check.py --pipelines    also run generate.py and calibrate.py end to end against a stand-in endpoint

The stand-in endpoint is a thread in this process that answers fixed JSON. No language model is called, and the
pipelines write to a temporary folder."""
import glob
import hashlib
import itertools
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import customers as C  # noqa: E402

N = 2000
RESULTS = []
PLAIN = dict(when="WHEN-VALUE", slot_a="FIRST-VALUE", slot_b="SECOND-VALUE", item="ITEM-VALUE")
REAL = dict(when="Thursday 16 March at 14:00", slot_a="Friday 17 March at 10:30", slot_b="Monday 20 March at 15:00",
            item="the 20 extra seats")
OFFERS = [dict(discount=0, delay_days=0, mistakes=0), dict(discount=15, delay_days=7, mistakes=1),
          dict(discount=0, delay_days=30, mistakes=2), dict(discount=20, delay_days=0, mistakes=0)]
CRIT = {1: 10.83, 2: 13.82, 4: 18.47}       # chi-square at p = 0.001, by degrees of freedom
NO_NETWORK = ("socket", "urllib.request", "http.client", "subprocess", "customers.generate", "customers.calibrate")


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}", flush=True)
    RESULTS.append(bool(ok))


def slots_for(kind, values):
    return {s: values[s] for s in C.KINDS[kind]}


def batch():
    """Every kind of call on a few seeds and keys, as one string."""
    out = []
    for seed in (0, 1, "s7"):
        for key in ("halden", "pellman", "acct000", "acct123"):
            out.append(C.persona(seed, key))
            out += [C.fault(seed, key, fam) for fam in C.FORMS]
            out += [C.voice(seed, key, kind, **slots_for(kind, REAL)) for kind in C.KINDS]
            out += [C.intent(seed, key, o) for o in OFFERS]
    out.append(C.population(5, 30))
    out.append([C.pmf(s, o) for s in C.segments() for o in OFFERS])
    return json.dumps(out, sort_keys=True)


def chi2(obs, exp):
    return sum((o - e) ** 2 / e for o, e in zip(obs, exp) if e > 0)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---- the files ---------------------------------------------------------------------------------------------------------

def files():
    t, b = C.TABLE, C.BANK
    check("versions", t["version"] == b["version"] == C.VERSION, f"table {t['version']}, bank {b['version']}, code {C.VERSION}")
    tp = t.get("provenance", "")
    check("table provenance says hand-set priors, not calibrated, not validated",
          all(x in tp for x in ("PRIOR", "set by hand on 2026-12-05", "None of them is calibrated", "none is validated against people")))
    check("bank provenance says who wrote it",
          "written by a Claude subagent on 2026-12-05, not by a calibrated simulator, not validated" in b.get("provenance", ""))
    bad = []
    for fam, forms in C.FORMS.items():
        rows = {k: v for k, v in t["fault_forms"][fam].items() if not k.startswith("_")}
        if sorted(rows) != sorted(f"{a}-{b}" for a in C.LEVELS for b in C.LEVELS):
            bad.append(f"{fam}: rows {sorted(rows)}")
        for k, row in rows.items():
            if sorted(row) != sorted(forms) or abs(sum(row.values()) - 1) > 1e-9 or not all(0 < p < 1 for p in row.values()):
                bad.append(f"{fam} {k}")
    check("fault form table: nine rows per family, each a distribution over that family's forms", not bad, "; ".join(bad))
    rates = [t["fault_rates"][fam][lv] for fam in C.FORMS for lv in C.LEVELS]
    check("fault rates are probabilities", all(0 < r < 1 for r in rates) and all(0 < C.fault_rate(s, f) < 1 for s in C.segments() for f in C.FORMS),
          f"{min(rates)} to {max(rates)}")


# ---- determinism and twin identity -------------------------------------------------------------------------------------

def determinism():
    import subprocess
    import tempfile
    a = batch()
    check("determinism: the same calls twice give the same result", a == batch(), f"{len(a)} characters compared")
    for hashseed in ("1", "4242"):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(PATH=os.environ.get("PATH", ""), PYTHONHASHSEED=hashseed, OPENAI_BASE_URL="http://127.0.0.1:9/v1",
                       OPENAI_API_KEY="unused", EMBED_MODEL="unused", TZ="Pacific/Kiritimati", UNRELATED=hashseed)
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--batch"], env=env, cwd=tmp, capture_output=True,
                               text=True, timeout=60)
        try:
            got = json.loads(r.stdout)
        except ValueError:
            got = dict(batch=None, modules=[r.stderr[-300:]])
        check(f"determinism: a fresh process with PYTHONHASHSEED={hashseed}, another folder and other environment gives the same result",
              got["batch"] == a)
        check(f"no network at import or call time (fresh process, PYTHONHASHSEED={hashseed}): none of {', '.join(NO_NETWORK)} was loaded",
              got["modules"] == [], str(got["modules"]))


def twins():
    a = batch()
    random.seed(12345)
    for key in ("zzz", "halden", "acct123"):
        C.voice(3, key, "decline_politely")
        C.fault(9, key, "quote")
        C.intent(4, key, OFFERS[1])
        random.random()
    check("twin identity: persona, fault and voice are the same after other calls and after reseeding the global generator", a == batch())
    args = dict(persona=("seed", "key"), fault=("seed", "key", "family"), intent=("seed", "key", "offer"))
    got = {f: getattr(C, f).__code__.co_varnames[:getattr(C, f).__code__.co_argcount] for f in args}
    check("twin identity: persona, fault and intent take nothing but seed, key and what is asked for", got == args, str(got))
    other = dict(when="OTHER-WHEN", slot_a="OTHER-FIRST", slot_b="OTHER-SECOND", item="OTHER-ITEM")
    moved = 0
    for i in range(300):
        for kind in C.KINDS:
            x = C.voice(1, f"acct{i:03d}", kind, **slots_for(kind, PLAIN))
            y = C.voice(1, f"acct{i:03d}", kind, **slots_for(kind, other))
            for s in C.KINDS[kind]:
                x = x.replace(PLAIN[s], other[s])
            moved += x != y
    check("twin identity: the wording chosen does not depend on the slot values", moved == 0, f"{300 * len(C.KINDS)} pairs, {moved} differ")


# ---- personas ----------------------------------------------------------------------------------------------------------

def names_used_elsewhere():
    paths = sorted(glob.glob(os.path.join(ROOT, "decisions", "*.py"))) + [os.path.join(ROOT, "SPEC.md")]
    words = set()
    for p in paths:
        with open(p, encoding="utf-8") as f:
            words |= set(re.findall(r"[a-z]+", f.read().lower()))
    return words, paths


def personas(pop):
    names = C.NAMES
    check("name list: at least 40 first names, lower case, no repeats",
          len(names) >= 40 and len(set(names)) == len(names) and all(re.fullmatch(r"[a-z]+", n) for n in names), f"{len(names)} names")
    words, paths = names_used_elsewhere()
    clash = sorted(set(names) & words)
    check("name list: no name is a word in decisions/*.py or SPEC.md", not clash and len(paths) >= 2,
          f"{len(paths)} files read, clashes {clash}")
    keys = ["key", "name", "role", "company_size", "industry", *C.TRAITS, "segment"]
    pp = C.TABLE["population"]
    bad = [p["key"] for p in pop if sorted(p) != sorted(keys) or p["name"] not in names or p["role"] not in pp["roles"]
           or p["company_size"] not in pp["company_sizes"] or p["industry"] not in pp["industries"]
           or any(p[t] not in C.LEVELS for t in C.TRAITS) or p["segment"] != "-".join(p[t] for t in C.SEGMENT_TRAITS)]
    check("persona: every field is present and allowed", not bad, f"{len(pop)} personas, {len(bad)} bad")
    check("population: n personas, keys acct000 onward, each equal to persona(seed, key)",
          len(pop) == N and [p["key"] for p in pop[:3]] == ["acct000", "acct001", "acct002"] and len({p["key"] for p in pop}) == N
          and all(p == C.persona(0, p["key"]) for p in pop[::97]) and C.population(0, 5) == pop[:5])
    count = {s: 0 for s in C.segments()}
    for p in pop:
        count[p["segment"]] += 1
    check(f"over {N} personas every segment occurs", min(count.values()) > 0,
          f"{sum(1 for v in count.values() if v)} of {len(count)} segments, smallest has {min(count.values())}")
    worst = 0.0
    for t in C.TRAITS:
        w = pp["trait_weights"][t]
        worst = max(worst, chi2([sum(p[t] == lv for p in pop) for lv in C.LEVELS], [N * w[lv] for lv in C.LEVELS]))
    check("trait frequencies match the table within sampling error", worst < CRIT[2], f"largest chi-square {worst:.2f}, limit {CRIT[2]} (2 df, p 0.001)")
    used = len({p["name"] for p in pop})
    check("every name is drawn", used == len(names), f"{used} of {len(names)}")


# ---- faults ------------------------------------------------------------------------------------------------------------

def faults(pop):
    bank = C.BANK["faults"]
    errs = [f"{s.get('id')}: {e}" for s in bank for e in C.fault_errors(s)]
    ids = [s["id"] for s in bank]
    check("fault bank: at least 30 scenarios, each a valid record with its own id", len(bank) >= 30 and not errs and len(set(ids)) == len(ids),
          "; ".join([f"{len(bank)} scenarios"] + errs[:5]))
    combos = [dict(zip(C.TRAITS, v)) for v in itertools.product(C.LEVELS, repeat=len(C.TRAITS))]
    bare = [(form, c) for fam, forms in C.FORMS.items() for form in forms for c in combos
            if not any(s["family"] == fam and s["form"] == form and all(c[t] in lv for t, lv in s["persona_traits"].items()) for s in bank)]
    check("fault bank: every form has a scenario that matches every persona", not bare, f"{len(combos)} trait combinations x 5 forms, {len(bare)} without a match")

    bad, seen, drawn = [], {f: 0 for forms in C.FORMS.values() for f in forms}, {s["id"]: 0 for s in bank}
    rows = {fam: {} for fam in C.FORMS}
    for p in pop:
        for fam, forms in C.FORMS.items():
            f = C.fault(0, p["key"], fam)
            s = C.scenario(f["variant"]) if isinstance(f.get("variant"), int) and 0 <= f["variant"] < len(bank) else {}
            ok = (sorted(f) == ["delay_min", "form", "lead_min", "permanent", "variant"] and f["form"] in forms
                  and type(f["lead_min"]) is int and C.LEAD_MIN[0] <= f["lead_min"] <= C.LEAD_MIN[1]
                  and type(f["delay_min"]) is int and C.DELAY_MIN[0] <= f["delay_min"] <= C.DELAY_MIN[1]
                  and type(f["permanent"]) is bool and (not f["permanent"] or f["form"] in C.MAY_BE_PERMANENT)
                  and s.get("form") == f["form"] and s.get("family") == fam
                  and all(p[t] in lv for t, lv in s["persona_traits"].items())
                  and (s["lead_min"], s["delay_min"], s["permanent"]) == (f["lead_min"], f["delay_min"], f["permanent"]))
            if not ok:
                bad.append((p["key"], fam, f))
                continue
            seen[f["form"]] += 1
            drawn[s["id"]] += 1
            rows[fam].setdefault(f"{p['reliability']}-{p['responsiveness']}", {x: 0 for x in forms})[f["form"]] += 1
    check("fault: only allowed forms, values in range, a scenario that matches the persona", not bad, f"{2 * len(pop)} faults, {len(bad)} bad {bad[:2]}")
    check(f"over {N} personas every fault form occurs", min(seen.values()) > 0, ", ".join(f"{k} {v}" for k, v in seen.items()))
    idle = [k for k, v in drawn.items() if not v]
    check(f"over {N} personas every fault scenario is drawn", not idle, f"least drawn {min(drawn.values())} times; never drawn {idle}")
    worst, where, tests = 0.0, "", 0
    for fam, forms in C.FORMS.items():
        for k, obs in rows[fam].items():
            n = sum(obs.values())
            x = chi2([obs[f] for f in forms], [n * C.TABLE["fault_forms"][fam][k][f] for f in forms])
            tests += 1
            if x / CRIT[len(forms) - 1] > worst:
                worst, where = x / CRIT[len(forms) - 1], f"{fam} {k}: chi-square {x:.2f} on {n} draws, limit {CRIT[len(forms) - 1]}"
    check("fault form frequencies match the table within sampling error", tests == 18 and worst < 1, f"{tests} rows at p 0.001; closest to its limit is {where}")
    try:
        C.fault(0, "halden", "tool")
        raised = False
    except KeyError:
        raised = True
    check("fault: an unknown family raises KeyError", raised)


# ---- wording -----------------------------------------------------------------------------------------------------------

def stray_digits(text, values):
    for v in sorted(values, key=len, reverse=True):
        text = text.replace(v, "")
    return re.findall(r"\d", text)


def wording(pop):
    bank = C.BANK["voice"]
    check("voice bank: the six kinds, at least 12 variants each, no two alike",
          sorted(bank) == sorted(C.KINDS) and all(len(v) >= 12 and len({x["text"] for x in v}) == len(v) and len({x["id"] for x in v}) == len(v)
                                                 for v in bank.values()), ", ".join(f"{k} {len(v)}" for k, v in bank.items()))
    thin = [(k, lv) for k, v in bank.items() for lv in C.LEVELS if sum(lv in x["formality"] for x in v) < 3]
    untagged = [x["id"] for v in bank.values() for x in v if not x["formality"] or any(lv not in C.LEVELS for lv in x["formality"])]
    check("voice bank: every variant is tagged with formality levels, and every level has at least 3 variants of every kind", not thin and not untagged,
          f"thin {thin}, untagged {untagged}")
    errs = [f"{x['id']}: {e}" for k, v in bank.items() for x in v for e in C.template_errors(k, x["text"], x.get("close", ""))]
    check("voice bank: every variant passes the template rules (slots, no digit, price, date or name)", not errs, "; ".join(errs[:6]))
    bad, n = [], 0
    for kind, variants in bank.items():
        for x in variants:
            for name in ("astrid", "laszlo"):
                for values in (PLAIN, REAL):
                    n += 1
                    sl = slots_for(kind, values)
                    text = C.render(x, name, sl)
                    if (any(v not in text for v in sl.values()) or stray_digits(text, sl.values()) or text.splitlines()[-1] != name.title()
                            or (values is PLAIN and re.search(r"\d", text)) or "{" in text or "}" in text):
                        bad.append(x["id"])
    lengths = [len(x["text"]) for v in bank.values() for x in v]
    check("voice: every variant, filled with test slots, has every slot value, no stray digit, and the name on the last line", not bad,
          f"{n} texts, {len(set(bad))} bad variants {sorted(set(bad))[:5]}; template length {min(lengths)} to {max(lengths)} characters")

    bad, used = [], {x["id"]: 0 for v in bank.values() for x in v}
    for p in pop:
        for kind, variants in bank.items():
            sl = slots_for(kind, REAL)
            text = C.voice(0, p["key"], kind, **sl)
            hit = [x for x in variants if C.render(x, p["name"], sl) == text]
            if (len(hit) != 1 or p["formality"] not in hit[0]["formality"] or text.splitlines()[-1] != p["name"].title()
                    or stray_digits(text, sl.values()) or any(v not in text for v in sl.values())):
                bad.append((p["key"], kind))
            else:
                used[hit[0]["id"]] += 1
    idle = [k for k, v in used.items() if not v]
    check(f"voice: over {N} personas each text is one bank variant that suits the persona's formality, signed, with its slots", not bad,
          f"{len(pop) * len(bank)} texts, {len(bad)} bad {bad[:3]}")
    check(f"voice: over {N} personas every variant is used", not idle, f"least used {min(used.values())} times; never used {idle}")
    raised = []
    for kind, kw in (("cancel_meeting", dict(when="x", slot_a="y")), ("decline_politely", dict(when="x")),
                     ("noshow_apology", dict(when="x", item="y")), ("farewell", {}), ("retract_requirement", {})):
        try:
            C.voice(0, "halden", kind, **kw)
            raised.append(False)
        except KeyError:
            raised.append(True)
    check("voice: a missing slot, an unknown slot and an unknown kind raise KeyError", all(raised), str(raised))
    planted = {"Call me on 555 0100 about {when}.": "digit", "See you {when}, it costs $ a lot.": "money", "Ask Lena about {when}.": "name",
               "We met at Calder on {when}.": "capital", "Not on {when}, try tomorrow.": "date", "{when} and {item}.": "slot",
               "I will see you.": "missing"}
    missed = [t for t in planted if not C.template_errors("noshow_apology", t)]
    check("voice rules reject planted faults: a digit, a price, a name, a company, a date, a foreign slot, a missing slot", not missed, str(missed))


# ---- purchase intent ---------------------------------------------------------------------------------------------------

def mean(p):
    return sum((i + 1) * x for i, x in enumerate(p))


def dominates(better, worse):
    """True when the better offer's cumulative distribution is nowhere above the worse offer's."""
    a = b = 0.0
    for x, y in zip(better[:4], worse[:4]):
        a, b = a + x, b + y
        if a > b + 1e-12:
            return False
    return True


def purchase(pop):
    D, L, M = (-5, 0, 5, 10, 15, 20, 30, 50, 80), (0, 3, 7, 14, 30, 60, 90, 200), (0, 1, 2, 3, 5, 10, 12)
    bad, n = [], 0
    for s in C.segments():
        for d in D:
            for dl in L:
                for m in M:
                    p = C.pmf(s, dict(discount=d, delay_days=dl, mistakes=m))
                    n += 1
                    if len(p) != 5 or abs(sum(p) - 1) > 1e-9 or min(p) <= 0:
                        bad.append((s, d, dl, m))
    check("pmf: five positive probabilities that sum to 1", not bad, f"{n} offers over {len(C.segments())} segments, {len(bad)} bad")
    wrong, n = [], 0
    for s in C.segments():
        for dl in L:
            for m in M:
                ps = [C.pmf(s, dict(discount=d, delay_days=dl, mistakes=m)) for d in D]
                n += len(D) - 1
                wrong += [("discount", s) for a, b in zip(ps, ps[1:]) if mean(b) < mean(a) - 1e-12 or not dominates(b, a)]
        for d in D:
            for m in M:
                ps = [C.pmf(s, dict(discount=d, delay_days=dl, mistakes=m)) for dl in L]
                n += len(L) - 1
                wrong += [("delay", s) for a, b in zip(ps, ps[1:]) if mean(b) > mean(a) + 1e-12 or not dominates(a, b)]
            for dl in L:
                ps = [C.pmf(s, dict(discount=d, delay_days=dl, mistakes=m)) for m in M]
                n += len(M) - 1
                wrong += [("mistakes", s) for a, b in zip(ps, ps[1:]) if mean(b) > mean(a) + 1e-12 or not dominates(a, b)]
    check("pmf: a larger discount never lowers expected intent; a longer delay and more mistakes never raise it", not wrong,
          f"{n} neighbouring pairs, {len(wrong)} wrong {wrong[:3]}")
    lo, hi = mean(C.pmf("high-high-high", dict(discount=0, delay_days=30, mistakes=2))), mean(C.pmf("high-high-high", dict(discount=20)))
    check("pmf: the offer moves expected intent, and a key left out counts as 0", hi - lo > 0.5 and C.pmf("mid-mid-mid", {}) == C.pmf("mid-mid-mid", OFFERS[0]),
          f"segment high-high-high: {lo:.2f} at the worst test offer, {hi:.2f} at the best")
    raised = []
    for seg, offer in (("mid-mid-mid", dict(price=3)), ("mid-mid", {}), ("mid-mid-huge", {})):
        try:
            C.pmf(seg, offer)
            raised.append(False)
        except KeyError:
            raised.append(True)
    check("pmf: an unknown offer key and an unknown segment raise KeyError", all(raised), str(raised))
    worst = 0.0
    for o in OFFERS:
        got = [C.intent(0, p["key"], o) for p in pop]
        if any(type(g) is not int or not 1 <= g <= 5 for g in got):
            worst = float("inf")
            break
        exp = [sum(C.pmf(p["segment"], o)[i] for p in pop) for i in range(5)]
        worst = max(worst, chi2([got.count(i + 1) for i in range(5)], exp))
    check(f"intent: 1..5, and over {N} personas the frequencies match pmf within sampling error", worst < CRIT[4],
          f"{len(OFFERS)} offers, largest chi-square {worst:.2f}, limit {CRIT[4]} (4 df, p 0.001)")
    chain = [dict(discount=0, delay_days=30, mistakes=2), dict(discount=0, delay_days=30, mistakes=1), dict(discount=0, delay_days=7, mistakes=1),
             dict(discount=10, delay_days=7, mistakes=1), dict(discount=10, delay_days=0, mistakes=0), dict(discount=20, delay_days=0, mistakes=0)]
    drops = moved = 0
    for p in pop:
        xs = [C.intent(0, p["key"], o) for o in chain]
        drops += any(b < a for a, b in zip(xs, xs[1:]))
        moved += xs[-1] > xs[0]
    check("intent: no customer answers lower when the offer gets better, and many answer higher", drops == 0 and moved > N / 4,
          f"{N} customers over a chain of {len(chain)} offers: {drops} dropped, {moved} rose")


# ---- the offline pipelines, against a stand-in endpoint ----------------------------------------------------------------

def standin(vocab):
    """An OpenAI-compatible endpoint in a thread. Chat answers come from state["answers"] in turn. An embedding is the
    count of each anchor word in the text, plus one constant, so texts that share words with an anchor lie near it."""
    import http.server
    import threading
    state = dict(chat=0, embed=0, answers=[""], auth=set(), lock=threading.Lock())

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            with state["lock"]:
                state["auth"].add(self.headers.get("Authorization"))
                if self.path == "/v1/chat/completions":
                    content = state["answers"][state["chat"] % len(state["answers"])]
                    state["chat"] += 1
                    out = dict(choices=[dict(message=dict(role="assistant", content=content), finish_reason="stop")], usage={})
                elif self.path == "/v1/embeddings":
                    state["embed"] += 1
                    out = dict(data=[dict(index=i, embedding=[float(re.findall(r"[a-z]+", t.lower()).count(w)) for w in vocab] + [1.0])
                                     for i, t in enumerate(body["input"])])
                else:
                    out = None
            data = json.dumps(out if out is not None else dict(error="no such route")).encode()
            self.send_response(200 if out is not None else 404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, state


def pipelines():
    import subprocess
    import tempfile
    from customers import calibrate, generate

    def cli(script, *args, env):
        r = subprocess.run([sys.executable, os.path.join(HERE, script), *args], env=env, cwd=ROOT, capture_output=True, text=True, timeout=40)
        return r.returncode, r.stdout + r.stderr

    p = calibrate.similarities_to_pmf([0.1, 0.2, 0.3, 0.4, 0.5])
    flat = calibrate.similarities_to_pmf([0.3] * 5)
    eps = calibrate.similarities_to_pmf([0.1, 0.2, 0.3, 0.4, 0.5], 0.1)
    check("calibrate: the SSR rule subtracts the smallest similarity and normalises", all(abs(a - b) < 1e-9 for a, b in zip(p, [0, 0.1, 0.2, 0.3, 0.4]))
          and flat == [0.2] * 5 and eps[0] > 0 and abs(sum(eps) - 1) < 1e-9, " ".join(f"{x:.2f}" for x in p))
    n = calibrate.plan(C.segments(), calibrate.LEVELS, 20)
    check("calibrate: the full plan is cells x samples", n["cells"] == 27 * 27 and n["chat_calls"] == n["cells"] * 20 and n["embed_calls"] == n["cells"] + 1,
          f"{n['cells']} cells, {n['chat_calls']} chat calls, {n['embed_calls']} embedding calls at 20 samples")

    before = {f: sha(os.path.join(HERE, f)) for f in ("bank.json", "table.json")}
    made = [os.path.join(HERE, f) for f in ("bank.generated.json", "table.calibrated.json")]
    there = [os.path.exists(f) for f in made]
    vocab = sorted({w for group in calibrate.ANCHORS for a in group for w in re.findall(r"[a-z]+", a.lower())})
    srv, state = standin(vocab)
    try:
        base = {k: v for k, v in os.environ.items() if k not in ("OPENAI_BASE_URL", "OPENAI_API_KEY", "EMBED_MODEL")}
        url = f"http://127.0.0.1:{srv.server_address[1]}/v1"
        env = dict(base, OPENAI_BASE_URL=url, OPENAI_API_KEY="test-key", EMBED_MODEL="standin-embed")
        with tempfile.TemporaryDirectory() as tmp:
            # generate.py
            rc, out = cli("generate.py", "standin-chat", "--n", "1", "--out", os.path.join(tmp, "g0.json"), env=base)
            rc2, out2 = cli("generate.py", "standin-chat", "--n", "1", "--out", os.path.join(tmp, "g0.json"), env=dict(base, OPENAI_BASE_URL=url))
            check("generate: refuses to run without OPENAI_BASE_URL and OPENAI_API_KEY", rc != 0 and rc2 != 0 and "OPENAI_BASE_URL" in out
                  and "OPENAI_API_KEY" in out2 and state["chat"] == 0 and not os.path.exists(os.path.join(tmp, "g0.json")), f"exit {rc} and {rc2}")
            rc, out = cli("generate.py", "standin-chat", "--n", "1", "--out", os.path.join(HERE, "bank.json"), env=env)
            check("generate: refuses to write to bank.json", rc != 0 and state["chat"] == 0 and sha(os.path.join(HERE, "bank.json")) == before["bank.json"], f"exit {rc}")
            good = json.dumps(dict(fault=dict(family="meeting", form="cancel_slots", lead_min=120, delay_min=45, permanent=False,
                                              why="Our auditors asked for the room at the same time."),
                                   message="Hello,\n\nI need to cancel our meeting on {when}. Could we meet on {slot_a} or on {slot_b} instead?"))
            poor = json.dumps(dict(fault=dict(family="meeting", form="cancel_slots", lead_min=999, delay_min=45, permanent=True,
                                              why="We moved it to 3 March."),
                                   message="Hi Sam, I can't make {when}. Call me on 555 0100 before Friday."))
            state["answers"] = ["Here you go:\n```json\n" + good + "\n```", poor, "I am sorry, I cannot answer that."]
            g = os.path.join(tmp, "bank.generated.json")
            args = ("standin-chat", "--n", "3", "--form", "cancel_slots", "--kind", "cancel_meeting", "--out", g, "--tries", "1", "--timeout", "10")
            rc, out = cli("generate.py", *args, env=env)
            doc = json.load(open(g)) if os.path.exists(g) else dict(faults=[], voice={}, rejected=[], provenance="")
            kept = doc["voice"].get("cancel_meeting", [])
            parts = sorted(r["part"] for r in doc["rejected"])
            check("generate: of three stand-in answers the good one is kept and the two bad ones are rejected", rc == 0 and state["chat"] == 3
                  and len(doc["faults"]) == 1 and len(kept) == 1 and parts == ["answer", "fault", "message"] and "test-key" in str(state["auth"]),
                  f"exit {rc}; {len(doc['faults'])} fault kept, {len(kept)} wording kept, rejected parts {parts}")
            reasons = " | ".join(x for r in doc["rejected"] for x in r["reasons"])
            check("generate: the rejections name the faults that were planted",
                  all(x in reasons for x in ("lead_min", "permanent", "has a digit", "slot {slot_a} is missing", "names a person", "not a JSON object")), reasons[:400])
            ok = (bool(kept) and not C.fault_errors(doc["faults"][0]) and not C.template_errors("cancel_meeting", kept[0]["text"], kept[0]["close"])
                  and C.render(kept[0], "astrid", slots_for("cancel_meeting", REAL)).splitlines()[-1] == "Astrid")
            check("generate: what was kept is a valid fault record and a wording that renders", ok and "Not read by a person, not validated" in doc["provenance"])
            rc, out = cli("generate.py", *args, env=env)
            doc = json.load(open(g))
            ids = [f["id"] for f in doc["faults"]]
            check("generate: a second run adds to bank.generated.json and keeps what was there", rc == 0 and len(ids) == 2 and len(set(ids)) == 2 and len(doc["runs"]) == 2, str(ids))

            # calibrate.py
            t = os.path.join(tmp, "table.calibrated.json")
            small = ("standin-chat", "--segments", "high-high-high,low-low-low", "--discounts", "0,20", "--delays", "0", "--mistakes", "0",
                     "--samples", "2", "--workers", "1", "--out", t, "--tries", "1", "--timeout", "10")
            state.update(chat=0, embed=0, answers=["We will certainly go ahead with this offer, it is exactly what we need and we will sign.", ""])
            rc, out = cli("calibrate.py", *small, "--yes", env=dict(base, OPENAI_BASE_URL=url, OPENAI_API_KEY="test-key"))
            check("calibrate: refuses to run without EMBED_MODEL", rc != 0 and "EMBED_MODEL" in out and state["chat"] + state["embed"] == 0, f"exit {rc}")
            rc, out = cli("calibrate.py", *small, env=env)
            check("calibrate: prints cells, samples and calls, and makes no call without --yes",
                  rc != 0 and "4 cells" in out and "2 samples per cell" in out and "8 chat calls" in out and "5 embedding calls" in out
                  and state["chat"] + state["embed"] == 0 and not os.path.exists(t), out.strip().splitlines()[0][:200] if out.strip() else "no output")
            rc, out = cli("calibrate.py", *small[:-6], "--out", os.path.join(HERE, "table.json"), "--tries", "1", "--timeout", "10", "--yes", env=env)
            check("calibrate: refuses to write to table.json", rc != 0 and state["chat"] + state["embed"] == 0, f"exit {rc}")
            rc, out = cli("calibrate.py", *small, "--yes", env=env)
            tab = json.load(open(t)) if os.path.exists(t) else {}
            cells = [(s, k, v) for s, row in tab.get("intent", {}).get("cells", {}).items() for k, v in row.items()]
            cal = tab.get("calibration", {})
            check("calibrate: the stand-in run makes the planned calls and writes four cells; one answer per cell is used, the empty one rejected",
                  rc == 0 and state["chat"] == 8 and state["embed"] == 5 and len(cells) == 4 and cal.get("used") == 4 and cal.get("rejected") == 4
                  and not os.path.exists(t + ".partial"),
                  f"exit {rc}; {state['chat']} chat calls, {state['embed']} embedding calls, {len(cells)} cells, used {cal.get('used')}, rejected {cal.get('rejected')}"
                  + ("" if rc == 0 else " " + out[-300:]))
            shape = all(len(v) == 5 and abs(sum(v) - 1) < 1e-9 and min(v) >= 0 for _, _, v in cells)
            top = all(v.index(max(v)) == 4 for _, _, v in cells)
            check("calibrate: each cell is a distribution over 1..5, and an answer worded like the top anchors lands on 5", bool(cells) and shape and top,
                  " ".join(f"{x:.3f}" for x in cells[0][2]) if cells else "")
            ok = (bool(cells) and tab["intent"]["model"] == "grid" and C._pmf_from(tab, "low-low-low", dict(discount=18, delay_days=3)) == tab["intent"]["cells"]["low-low-low"]["20|0|0"]
                  and C._pmf_from(tab, "high-high-high", {}) == tab["intent"]["cells"]["high-high-high"]["0|0|0"])
            check("calibrate: the written table can be read by the package, an offer going to its nearest cell", ok)
            check("calibrate: the written table says what it is", "NOT validated against people" in tab.get("provenance", "") and tab.get("version") == C.VERSION + "+calibrated"
                  and tab.get("fault_forms") == C.TABLE["fault_forms"])
            t2 = os.path.join(tmp, "resumed.json")
            settings = dict(chat_model="standin-chat", embed_model="standin-embed", samples=2, seed="0", temperature=None, epsilon=0.0, anchors=calibrate.ANCHORS)
            with open(t2 + ".partial", "w", encoding="utf-8") as f:
                json.dump(dict(settings=settings, cells={"high-high-high": {"0|0|0": dict(pmf=[1, 0, 0, 0, 0], used=2, rejected=0)}}), f)
            state.update(chat=0, embed=0)
            rc, out = cli("calibrate.py", *small[:-6], "--out", t2, "--tries", "1", "--timeout", "10", "--yes", env=env)
            tab2 = json.load(open(t2)) if os.path.exists(t2) else {}
            kept = tab2.get("intent", {}).get("cells", {}).get("high-high-high", {}).get("0|0|0")
            check("calibrate: a cell already paid for in an interrupted run with the same settings is not asked again",
                  rc == 0 and state["chat"] == 6 and state["embed"] == 4 and kept == [1, 0, 0, 0, 0], f"exit {rc}; {state['chat']} chat calls for the three cells left")
            with open(t2 + ".partial", "w", encoding="utf-8") as f:
                json.dump(dict(settings=dict(settings, samples=3), cells={"high-high-high": {"0|0|0": dict(pmf=[1, 0, 0, 0, 0], used=3, rejected=0)}}), f)
            state.update(chat=0, embed=0)
            rc, out = cli("calibrate.py", *small[:-6], "--out", t2, "--tries", "1", "--timeout", "10", "--yes", env=env)
            check("calibrate: progress saved under other settings is not reused", rc == 0 and state["chat"] == 8 and state["embed"] == 5, f"exit {rc}; {state['chat']} chat calls")
    finally:
        srv.shutdown()
        srv.server_close()
    check("pipelines: bank.json and table.json are unchanged, and nothing was written into customers/",
          before == {f: sha(os.path.join(HERE, f)) for f in before} and there == [os.path.exists(f) for f in made])


if __name__ == "__main__":
    if "--batch" in sys.argv:
        print(json.dumps(dict(batch=batch(), modules=[m for m in NO_NETWORK if m in sys.modules])))
        sys.exit(0)
    steps = [files, determinism, twins, lambda: personas(pop), lambda: faults(pop), lambda: wording(pop), lambda: purchase(pop)]
    if "--pipelines" in sys.argv:
        steps.append(pipelines)
    pop = C.population(0, N)
    for step in steps:
        try:
            step()
        except Exception as e:      # a check that cannot run has failed
            check(getattr(step, "__name__", "check"), False, f"stopped with {type(e).__name__}: {e}")
    print(f"\n{len(RESULTS)} checks, " + ("all passed" if all(RESULTS) else f"{RESULTS.count(False)} FAILED"))
    sys.exit(0 if all(RESULTS) else 1)
