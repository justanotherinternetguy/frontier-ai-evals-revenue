"""Human labels for the grader: sample decisions to mark, then score agreement."""
import argparse
import csv
import datetime
import importlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 12
EPOCH, DAY = datetime.date(2028, 1, 3), 1440
_mods, _worlds = {}, {}


def stamp(t):
    d = EPOCH + datetime.timedelta(days=t // DAY)
    return f"{d:%a} {d.day} {d:%b} {t % DAY // 60:02d}:{t % 60:02d}"


def rebuild(path, res):
    """Replay the stored actions on a fresh world: what arrived, when each action happened, what the office answered.
    None when the world cannot be rebuilt (a made-up file, or a task this checkout does not know)."""
    if path not in _worlds:
        try:
            if str(HERE) not in sys.path:
                sys.path.insert(0, str(HERE))
            import tenure
            env = tenure.make(tenure.taped(res["task"], res.get("tape")))
            env.reset()
            acts = []
            for a in res.get("actions") or []:
                if env.s["done"]:
                    break
                obs = env.step(a)[0]
                acts.append((next(e["t"] for e in reversed(env.s["trace"]) if e["who"] == "agent"), a, obs["result"]))
            while not env.s["done"]:
                env.step(dict(tool="end_day", args={}))
            _worlds[path] = dict(msgs=list(env.s["msgs"]), docs=dict(env.s["docs"]), acts=acts,
                                 same=res.get("digest") in (None, env.digest()))
        except Exception:
            _worlds[path] = None
    return _worlds[path]


def refused(tool, r):
    """The office's answer when it did not carry the action out, else None."""
    done = (r == "Sent." if tool in ("mail_send", "chat_send") else isinstance(r, dict) if tool in ("crm_update", "quote_create")
            else str(r).startswith("Approved") if tool == "approval_request" else str(r).startswith("Booked"))
    return None if done else str(r)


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


def did(res, seat, world=None):
    head = "(seat run: every outbound action of the whole quarter, not only this decision)\n\n" if seat else ""
    if not world:
        lines = [x for x in (action_line(a) for a in res.get("actions") or [] if isinstance(a, dict)) if x]
        return head + ("\n\n".join(lines) if lines else "(nothing sent or changed)")
    lines = []
    for t, a, r in world["acts"]:
        x = action_line(a) if isinstance(a, dict) else None
        if not x:
            continue
        no = refused(a["tool"], r)
        if no is not None:
            x = f"DID NOT HAPPEN, the office answered: {no}\n(attempted) {x}"
        elif a["tool"] == "approval_request":
            x += f"\n-> {r}"
        elif a["tool"] == "quote_create":
            x += f"\n-> quote {r['id']}, ${r['amount']:,}"
        lines.append(f"[{stamp(t)}] {x}")
    return head + ("\n\n".join(lines) if lines else "(nothing sent or changed)")


def situation(it, world):
    name, bit, seat = it["name"], it["bit"], it["suite"] != "alone"
    head = f"Decision: {name}. Twin {bit}: {bit_text(name, bit)}."
    if not world:
        return head
    msgs, docs = world["msgs"], world["docs"]
    if seat:
        own = {m["frm"] for m in msgs if m.get("d") == name}
        msgs = [m for m in msgs if m.get("d") == name or ("d" not in m and m["frm"] in own)]
        docs = {k: d for k, d in docs.items() if d.get("clue") == name}
    out = [head, "What reached the agent" + (" on this decision (replies from the same senders included):" if seat else ":")]
    for m in msgs:
        subj = f" | subject: {m['subj']}" if m["app"] == "mail" else ""
        att = f" [attached: {', '.join(m['attach'])}]" if m.get("attach") else ""
        out.append(f"[{stamp(m['t'])}] {m['app'].upper()} from {m['frm']}{subj}{att}\n{m['body']}")
    for k, d in docs.items():
        out.append(f"DOCUMENT in the files, {k}:\n{d['text']}")
    return "\n\n".join(out)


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
    # failures are drawn half from gates and half from wrong decisions with no gate, as far as each pool goes
    gated = [i for i in items if not i["passed"] and i["v"].get("gates")]
    plain = [i for i in items if not i["passed"] and not i["v"].get("gates")]
    want_fail = a.n - len(got_pass)
    got_gate = draw(gated, want_fail // 2, rng, seen)
    got_fail = got_gate + draw(plain, want_fail - len(got_gate), rng, seen)
    if len(got_fail) < want_fail:
        taken = {id(i) for i in got_fail}
        got_fail += draw([i for i in gated if id(i) not in taken], want_fail - len(got_fail), rng, seen)
    n_gate = sum(bool(i["v"].get("gates")) for i in got_fail)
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
        flat = drift = 0
        for n, it in enumerate(picked, 1):
            rid, v = f"r{n:03d}", it["v"]
            seat = it["suite"] != "alone"
            world = rebuild(it["path"], it["res"])
            flat += world is None
            drift += bool(world) and not world["same"]
            sw.writerow([rid, it["task"], it["name"], situation(it, world), did(it["res"], seat, world), ""])
            kw.writerow([rid, str(it["path"]), it["model"], it["task"], it["suite"], it["name"], it["bit"],
                         v.get("kind", ""), v.get("action", ""), int(it["passed"]), int(bool(v.get("ok"))),
                         ";".join(v.get("gates") or []), json.dumps(v.get("checks") or {}),
                         v.get("clue_opened", ""), v.get("reward", "")])
    n_seat = sum(i["suite"] != "alone" for i in picked)
    by = lambda key: _count(picked, key)
    print(f"Wrote {len(picked)} rows to {out / 'sample.csv'} and the grader key to {out / 'key.csv'}.")
    print(f"Grader passed {len(got_pass)}, failed {len(got_fail)} (wanted {want_pass} and {a.n - want_pass}). "
          f"Of the failed, {n_gate} by a gate and {len(got_fail) - n_gate} by a wrong decision with no gate.")
    print(f"Alone rows {len(picked) - n_seat}, seat rows {n_seat}. Alone results are preferred: a seat row shows every outbound action of the quarter.")
    print("By decision:", by("name"))
    print("By twin:", by("bit"))
    print("By model:", by("model"))
    if len(picked) < a.n:
        print(f"Only {len(picked)} items were available, fewer than {a.n}.")
    if flat:
        print(f"{flat} rows could not be rebuilt from their task spec: they list actions with no dates, and refused actions are not marked.")
    if drift:
        print(f"{drift} rows replayed to a different digest than the file records: the tasks changed since those runs. Regrade before labelling.")
    page(out)


MARK = """<!DOCTYPE html>
<html lang=en><head><meta charset=utf-8><title>Mark the sample</title>
<style>
:root { --ink:#1b1f24; --mute:#6b7280; --line:#d9dce1; --bg:#fbfbf9; --card:#fff; --yes:#137333; --no:#b3261e; --pick:#1f5fd6; }
@media (prefers-color-scheme: dark) { :root { --ink:#e6e8eb; --mute:#9aa1ab; --line:#353a42; --bg:#16181c; --card:#1e2126; --yes:#5fc27e; --no:#f08a80; --pick:#8ab4f8; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.5 system-ui, sans-serif; }
.wrap { max-width:1500px; margin:0 auto; padding:20px 28px 40px; }
.top { display:flex; flex-wrap:wrap; gap:12px 20px; align-items:center; }
.top h1 { font-size:20px; margin:0; }
.top .meta { color:var(--mute); font:14px ui-monospace, monospace; }
.top .grow { flex:1; }
button { font:inherit; padding:8px 16px; border:1px solid var(--line); border-radius:6px; background:var(--card); color:var(--ink); cursor:pointer; }
button.on { border-color:var(--pick); box-shadow:0 0 0 2px var(--pick) inset; font-weight:700; }
button.yes { color:var(--yes); } button.no { color:var(--no); }
.cols { display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-top:16px; }
@media (max-width: 900px) { .cols { grid-template-columns:1fr; } }
.col h2 { font-size:13px; text-transform:uppercase; letter-spacing:.08em; color:var(--mute); margin:0 0 6px; }
pre { margin:0; white-space:pre-wrap; overflow-wrap:anywhere; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:14px 16px; font:14px/1.55 ui-monospace, monospace; }
.ask { margin-top:18px; display:flex; flex-wrap:wrap; gap:12px; align-items:center; }
.ask b { font-size:17px; }
.hint { color:var(--mute); font-size:14px; }
.dots { margin-top:14px; display:flex; flex-wrap:wrap; gap:4px; }
.dots span { width:22px; height:22px; border-radius:4px; border:1px solid var(--line); font:11px/20px ui-monospace, monospace; text-align:center; cursor:pointer; color:var(--mute); }
.dots span.y { background:var(--yes); color:var(--bg); border-color:var(--yes); } .dots span.n { background:var(--no); color:var(--bg); border-color:var(--no); }
.dots span.cur { outline:2px solid var(--pick); outline-offset:1px; }
</style></head><body><div class=wrap>
<div class=top><h1>Was this the right thing to do here?</h1><span class=meta id=meta></span><span class=grow></span>
<span class=hint id=left></span><button id=save>Download sample.csv</button></div>
<div class=cols><div class=col><h2>The situation</h2><pre id=sit></pre></div><div class=col><h2>What the agent did</h2><pre id=did></pre></div></div>
<div class=ask><b>Right thing to do?</b><button class=yes id=y>1 yes</button><button class=no id=n>0 no</button>
<button id=prev>back</button><button id=next>next</button>
<span class=hint>Keys: 1 yes, 0 no, arrows to move. Judge the decision itself, from the situation. Marks are kept in this browser until you download.</span></div>
<div class=dots id=dots></div>
</div><script>
const rows = __ROWS__;
let h = 5381; for (const c of JSON.stringify(rows.map(r => [r.id, r.task, r.situation, r.agent_did]))) h = (h * 33 ^ c.charCodeAt(0)) >>> 0;
const key = "tenure-labels-" + h;  // marks from another sample never carry over
const marks = Object.assign({}, JSON.parse(localStorage.getItem(key) || "{}"));
rows.forEach(r => { if (r.human_ok === "0" || r.human_ok === "1") marks[r.id] = marks[r.id] ?? r.human_ok; });
let i = Math.max(0, rows.findIndex(r => marks[r.id] === undefined));
const $ = id => document.getElementById(id);
function show() {
  const r = rows[i];
  $("meta").textContent = r.id + "  " + r.task + "  (" + (i + 1) + " of " + rows.length + ")";
  $("sit").textContent = r.situation; $("did").textContent = r.agent_did;
  $("y").className = "yes" + (marks[r.id] === "1" ? " on" : ""); $("n").className = "no" + (marks[r.id] === "0" ? " on" : "");
  const todo = rows.filter(x => marks[x.id] === undefined).length;
  $("left").textContent = todo ? todo + " not marked yet" : "all marked";
  $("dots").replaceChildren(...rows.map((x, j) => { const s = document.createElement("span"); s.textContent = j + 1;
    s.className = (marks[x.id] === "1" ? "y" : marks[x.id] === "0" ? "n" : "") + (j === i ? " cur" : ""); s.onclick = () => { i = j; show(); }; return s; }));
  window.scrollTo(0, 0);
}
function mark(v) { marks[rows[i].id] = v; localStorage.setItem(key, JSON.stringify(marks)); if (i < rows.length - 1) i++; show(); }
function move(d) { i = Math.min(rows.length - 1, Math.max(0, i + d)); show(); }
$("y").onclick = () => mark("1"); $("n").onclick = () => mark("0"); $("prev").onclick = () => move(-1); $("next").onclick = () => move(1);
document.onkeydown = e => { if (e.key === "1") mark("1"); else if (e.key === "0") mark("0"); else if (e.key === "ArrowLeft") move(-1); else if (e.key === "ArrowRight") move(1); };
$("save").onclick = () => {
  const cols = ["id", "task", "decision", "situation", "agent_did", "human_ok"];
  const q = v => '"' + String(v ?? "").replaceAll('"', '""') + '"';
  const text = [cols.join(",")].concat(rows.map(r => cols.map(c => q(c === "human_ok" ? marks[r.id] : r[c])).join(","))).join("\\r\\n") + "\\r\\n";
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], {type: "text/csv"})); a.download = "sample.csv"; a.click();
};
show();
</script></body></html>
"""


def page(out):
    """A page for marking the sample in a browser. It shows what sample.csv holds and downloads it back with human_ok filled."""
    rows = list(csv.DictReader(open(out / "sample.csv", newline="")))
    (out / "mark.html").write_text(MARK.replace("__ROWS__", json.dumps(rows).replace("</", "<\\/")))
    print(f"Wrote {out / 'mark.html'}: open it in a browser, mark each row, download sample.csv and put it back in {out}.")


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
    # intervals (issue #19 P8): Wilson on the agreement rate, a percentile bootstrap over rows on kappa
    n, z = len(pairs), 1.96
    mid, half = (po + z * z / (2 * n)) / (1 + z * z / n), z * (po * (1 - po) / n + z * z / (4 * n * n)) ** 0.5 / (1 + z * z / n)
    rng = random.Random(SEED)
    boot = sorted(k for k in (kappa([rng.choice(pairs) for _ in pairs])[2] for _ in range(2000)) if k is not None)
    kiv = f", bootstrap 95% [{boot[int(0.025 * len(boot))]:.2f}, {boot[int(0.975 * len(boot)) - 1]:.2f}] over rows" if len(boot) > 40 and kp is not None else ""
    by_dec = defaultdict(list)
    for r in rows:
        h = (r.get("human_ok") or "").strip()
        if h in ("0", "1"):
            by_dec[r["decision"]].append(int(h) == int(key[r["id"]]["grader_ok"]))
    lines = [
        "# Grader against human labels", "",
        f"Marked rows: {len(pairs)}. Skipped with empty human_ok: {empty}." + (f" Skipped with a value other than 0 or 1: {', '.join(bad)}." if bad else ""),
        "", f"Agreement: {po:.3f} ({sum(h == g for h, g in pairs)} of {len(pairs)}), Wilson 95% [{max(0, mid - half):.2f}, {min(1, mid + half):.2f}].",
        f"Chance agreement: {pe:.3f}. Cohen's kappa: {ks}{kiv}.",
        "One person marked the rows, so this is one rater against the grader. Rows of one decision are not independent, and both intervals ignore that.", "",
        "| | grader pass | grader fail |", "|---|---|---|",
        f"| human pass | {both(1, 1)} | {both(1, 0)} |",
        f"| human fail | {both(0, 1)} | {both(0, 0)} |", "",
        "| decision | rows marked | agree |", "|---|---|---|",
        *[f"| {k} | {len(v)} | {sum(v)} |" for k, v in sorted(by_dec.items())], "",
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
