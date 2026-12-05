"""Human labels for the grader: sample decisions to mark, then score agreement."""
import argparse
import csv
import importlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 12
OUTBOUND = ("mail_send", "chat_send", "crm_update", "quote_create", "approval_request", "meeting_book")
_mods = {}


def module(name):
    if name not in _mods:
        try:
            sys.path.insert(0, str(HERE))
            _mods[name] = importlib.import_module(f"decisions.{name}")
        except Exception:
            _mods[name] = None
        finally:
            sys.path.remove(str(HERE))
    return _mods[name]


def bit_text(name, bit):
    m = module(name)
    try:
        return str(m.BITS[bit])
    except Exception:
        return f"twin {bit}"


def passed(v):
    return bool(v.get("ok")) and not v.get("gates")


def action_line(a):
    tool, g = a.get("tool"), a.get("args") or {}
    if tool == "mail_send":
        att = f" [attached: {', '.join(g['attach'])}]" if g.get("attach") else ""
        return f"MAIL to {g.get('to')} | subject: {g.get('subj')}{att}\n{g.get('body', '')}"
    if tool == "chat_send":
        return f"CHAT to {g.get('to')}: {g.get('body', '')}"
    if tool == "crm_update":
        fields = ", ".join(f"{k}={v}" for k, v in (g.get("fields") or {}).items())
        return f"CRM {g.get('deal')}: {fields}"
    if tool == "quote_create":
        return f"QUOTE {g.get('deal')}: {g.get('seats')} seats at {g.get('discount')}% discount"
    if tool == "approval_request":
        return f"APPROVAL REQUEST {g.get('deal')}: {g.get('level')} for {g.get('discount')}% discount"
    if tool == "meeting_book":
        who = ", ".join(g.get("attendees") or [])
        return f"MEETING BOOKED {g.get('date')} {g.get('time')} '{g.get('title')}' with {who}"
    return None


def did(res, seat):
    lines = [x for x in (action_line(a) for a in res.get("actions") or [] if isinstance(a, dict)) if x]
    head = "(seat run: every outbound action of the whole quarter, not only this decision)\n\n" if seat else ""
    return head + ("\n\n".join(lines) if lines else "(nothing sent or changed)")


def load(root, policies):
    items = []
    for p in sorted(Path(root).rglob("*.json")):
        try:
            res = json.loads(p.read_text())
        except Exception:
            continue
        if not isinstance(res, dict) or not isinstance(res.get("decisions"), dict):
            continue
        model = res.get("model") or p.parent.name
        if model.startswith("policy-") and not policies:
            continue
        task = res.get("task") or {}
        tid = task.get("id") or p.stem.split("__")[0]
        suite = task.get("suite") or tid.split("-")[0]
        for name, v in res["decisions"].items():
            items.append(dict(path=p, res=res, model=model, task=tid, suite=suite, name=name, v=v,
                              bit=v.get("bit", "?"), passed=passed(v)))
    return items


def draw(pool, k, rng, seen):
    strata = defaultdict(list)
    for it in pool:
        strata[(it["name"], it["bit"], it["model"])].append(it)
    keys = sorted(strata)
    rng.shuffle(keys)
    for key in keys:
        rng.shuffle(strata[key])
        strata[key].sort(key=lambda it: it["suite"] != "alone")
    used, out = defaultdict(int), []
    while len(out) < k:
        live = [key for key in keys if strata[key]]
        if not live:
            break
        key = min(live, key=lambda q: (seen["model", q[2]] + seen["name", q[0]] + seen["bit", q[1]], used[q]))
        used[key] += 1
        seen["model", key[2]] += 1
        seen["name", key[0]] += 1
        seen["bit", key[1]] += 1
        out.append(strata[key].pop(0))
    return out


def sample(a):
    items = load(a.results, a.policies)
    if not items:
        sys.exit(f"No result files with decisions under {a.results}.")
    rng = random.Random(SEED)
    want_pass, seen = a.n // 2, defaultdict(int)
    got_pass = draw([i for i in items if i["passed"]], want_pass, rng, seen)
    got_fail = draw([i for i in items if not i["passed"]], a.n - len(got_pass), rng, seen)
    if len(got_pass) + len(got_fail) < a.n:
        taken = {id(i) for i in got_pass}
        got_pass += draw([i for i in items if i["passed"] and id(i) not in taken], a.n - len(got_pass) - len(got_fail), rng, seen)
    picked = got_pass + got_fail
    rng.shuffle(picked)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "sample.csv", "w", newline="") as f, open(out / "key.csv", "w", newline="") as g:
        sw, kw = csv.writer(f), csv.writer(g)
        sw.writerow(["id", "task", "decision", "situation", "agent_did", "human_ok"])
        kw.writerow(["id", "file", "model", "task", "suite", "decision", "bit", "kind", "action", "grader_ok",
                     "ok", "gates", "checks", "clue_opened", "reward"])
        for n, it in enumerate(picked, 1):
            rid, v = f"r{n:03d}", it["v"]
            seat = it["suite"] != "alone"
            situation = f"Decision: {it['name']}. Twin {it['bit']}: {bit_text(it['name'], it['bit'])}."
            sw.writerow([rid, it["task"], it["name"], situation, did(it["res"], seat), ""])
            kw.writerow([rid, str(it["path"]), it["model"], it["task"], it["suite"], it["name"], it["bit"],
                         v.get("kind", ""), v.get("action", ""), int(it["passed"]), int(bool(v.get("ok"))),
                         ";".join(v.get("gates") or []), json.dumps(v.get("checks") or {}),
                         v.get("clue_opened", ""), v.get("reward", "")])
    n_seat = sum(i["suite"] != "alone" for i in picked)
    by = lambda key: _count(picked, key)
    print(f"Wrote {len(picked)} rows to {out / 'sample.csv'} and the grader key to {out / 'key.csv'}.")
    print(f"Grader passed {len(got_pass)}, failed {len(got_fail)} (wanted {want_pass} and {a.n - want_pass}).")
    print(f"Alone rows {len(picked) - n_seat}, seat rows {n_seat}. Alone results are preferred: a seat row shows every outbound action of the quarter.")
    print("By decision:", by("name"))
    print("By twin:", by("bit"))
    print("By model:", by("model"))
    if len(picked) < a.n:
        print(f"Only {len(picked)} items were available, fewer than {a.n}.")


def _count(rows, key):
    c = defaultdict(int)
    for r in rows:
        c[r[key]] += 1
    return dict(sorted(c.items()))


def kappa(pairs):
    n = len(pairs)
    po = sum(h == g for h, g in pairs) / n
    ph, pg = sum(h for h, _ in pairs) / n, sum(g for _, g in pairs) / n
    pe = ph * pg + (1 - ph) * (1 - pg)
    return po, pe, (None if pe == 1 else (po - pe) / (1 - pe))


def score(a):
    d = Path(a.dir)
    rows = list(csv.DictReader(open(d / "sample.csv", newline="")))
    key = {r["id"]: r for r in csv.DictReader(open(d / "key.csv", newline=""))}
    pairs, dis, empty, bad = [], [], 0, []
    for r in rows:
        h = (r.get("human_ok") or "").strip()
        if h == "":
            empty += 1
            continue
        if h not in ("0", "1"):
            bad.append(r["id"])
            continue
        k = key[r["id"]]
        hv, gv = int(h), int(k["grader_ok"])
        pairs.append((hv, gv))
        if hv != gv:
            dis.append((r, k, hv, gv))
    if not pairs:
        sys.exit(f"No marked rows in {d / 'sample.csv'} ({empty} empty).")
    po, pe, kp = kappa(pairs)
    both = lambda h, g: sum(1 for x in pairs if x == (h, g))
    ks = "undefined (both raters gave one label only)" if kp is None else f"{kp:.3f}"
    lines = [
        "# Grader against human labels", "",
        f"Marked rows: {len(pairs)}. Skipped with empty human_ok: {empty}." + (f" Skipped with a value other than 0 or 1: {', '.join(bad)}." if bad else ""),
        "", f"Agreement: {po:.3f} ({sum(h == g for h, g in pairs)} of {len(pairs)}).",
        f"Chance agreement: {pe:.3f}. Cohen's kappa: {ks}.", "",
        "| | grader pass | grader fail |", "|---|---|---|",
        f"| human pass | {both(1, 1)} | {both(1, 0)} |",
        f"| human fail | {both(0, 1)} | {both(0, 0)} |", "",
        f"## Disagreements ({len(dis)})", "",
    ]
    for r, k, hv, gv in dis:
        lines.append(f"- {r['id']} {k['task']} {k['model']} decision {k['decision']}: human {'pass' if hv else 'fail'}, "
                     f"grader {'pass' if gv else 'fail'} (action {k['action'] or 'none'}, gates {k['gates'] or 'none'}, checks {k['checks']}). File {k['file']}")
    if not dis:
        lines.append("None.")
    text = "\n".join(lines) + "\n"
    (d / "agreement.md").write_text(text)
    print(text, end="")
    print(f"Wrote {d / 'agreement.md'}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("results")
    s.add_argument("--n", type=int, default=50)
    s.add_argument("--out", default=str(HERE / "labels"))
    s.add_argument("--policies", action="store_true", help="include policy-* models")
    c = sub.add_parser("score")
    c.add_argument("--dir", default=str(HERE / "labels"))
    a = ap.parse_args()
    sample(a) if a.cmd == "sample" else score(a)


if __name__ == "__main__":
    main()
