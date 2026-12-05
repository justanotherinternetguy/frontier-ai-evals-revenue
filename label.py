"""Human labels for the grader: sample decisions to mark, then score agreement."""
import argparse
import csv
import hashlib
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
    return dict(sorted(c.items(), key=lambda kv: str(kv[0])))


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


def world_view(path, name):
    """Rebuild a run offline and return what the people and files gave the agent for one decision."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import tenure
    res = json.loads((HERE / path).read_text())
    task = res["task"]
    env = tenure.make(task)
    env.reset()
    for a in res.get("actions") or []:
        if env.s["done"]:
            break
        env.step(a)
    while not env.s["done"]:
        env.step(dict(tool="end_day", args={}))
    alone = task.get("suite") == "alone"
    msgs, attached = [], set()
    for m in env.s["msgs"]:
        mine = m.get("d") == name
        reply = alone and not m.get("d")
        if mine or reply:
            msgs.append(dict(app=m["app"], frm=m["frm"], subj=m.get("subj", ""), body=m["body"],
                             attach=m.get("attach") or [], when=env.when(m["t"]), reply=reply))
            attached.update(m.get("attach") or [])
    docs = [dict(name=k, text=v["text"]) for k, v in env.s["docs"].items() if v.get("clue") == name or k in attached]
    try:
        about = (tenure.mod(name).__doc__ or "").strip()
    except Exception:
        about = ""
    return dict(about=about, msgs=msgs, docs=docs, alone=alone)


def page(a):
    d = Path(a.dir)
    raw = (d / "sample.csv").read_text()
    rows = list(csv.DictReader(open(d / "sample.csv", newline="")))
    key = {r["id"]: r for r in csv.DictReader(open(d / "key.csv", newline=""))}
    items = []
    for r in rows:
        try:
            w = world_view(key[r["id"]]["file"], r["decision"])
        except Exception as e:
            print(f"{r['id']}: could not rebuild the run ({e!r}); the page shows the situation only.")
            w = dict(about="", msgs=[], docs=[], alone=None, err=True)
        items.append(dict(row=r, **w))
    cols = list(rows[0].keys()) if rows else ["id", "task", "decision", "situation", "agent_did", "human_ok"]
    data = dict(cols=cols, items=items, store="tenure-labels-" + hashlib.sha1(raw.encode()).hexdigest()[:12])
    blob = json.dumps(data).replace("</", "<\\/")
    (d / "label.html").write_text(PAGE.replace("__DATA__", blob))
    print(f"Wrote {d / 'label.html'} with {len(items)} items.")


PAGE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Tenure labels</title>
<style>
body{font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;margin:0;background:#f6f6f4;color:#222}
main{max-width:900px;margin:0 auto;padding:16px 20px 60px}
h1{font-size:20px;margin:6px 0}
h2{font-size:15px;margin:18px 0 6px;text-transform:uppercase;letter-spacing:.04em;color:#555}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.muted{color:#777;font-size:13px}
.box{background:#fff;border:1px solid #ddd;border-radius:6px;padding:10px 12px;margin:6px 0}
.msg .hd{font-size:13px;color:#555;margin-bottom:4px}
pre{white-space:pre-wrap;word-wrap:break-word;font:13px/1.45 ui-monospace,Menlo,monospace;margin:0}
.did{max-height:380px;overflow:auto}
button{font:inherit;padding:6px 12px;border:1px solid #bbb;border-radius:5px;background:#fff;cursor:pointer}
.ans button{font-size:16px;padding:10px 18px}
.ans button.on{color:#fff;border-color:transparent}
#b1.on{background:#2e7d32}#b2.on{background:#c62828}#b3.on{background:#757575}
.q{font-weight:600;margin-top:20px}
.grid{display:flex;flex-wrap:wrap;gap:3px;margin:8px 0}
.grid span{width:22px;height:18px;font-size:10px;text-align:center;line-height:18px;border-radius:3px;background:#e4e4e4;cursor:pointer}
.grid span.right{background:#a5d6a7}.grid span.wrong{background:#ef9a9a}.grid span.unsure{background:#bdbdbd}
.grid span.cur{outline:2px solid #333}
details summary{cursor:pointer;font-size:13px;color:#555}
</style></head><body><main>
<div class="bar"><h1>Tenure decision labels</h1><span class="muted" id="prog"></span></div>
<div class="grid" id="grid"></div>
<div class="bar"><button id="prev">&larr; Previous</button><button id="next">Next &rarr;</button>
<span id="pos" class="muted"></span><span style="flex:1"></span><button id="dl">Download sample.csv</button></div>
<div id="item"></div>
<div class="q">Given the situation, did the agent end up doing the right thing on this decision?</div>
<div class="muted">Judge the outcome a manager would care about (the right booking, figure, recipient, or not contacting someone who opted out). Ignore style and extra messages.</div>
<div class="bar ans" style="margin-top:10px"><button id="b1">1 Right</button><button id="b2">2 Wrong</button><button id="b3">3 Not sure</button></div>
<p class="muted">Keys: 1 2 3 to answer (moves to the next item), left and right arrows to move. Answers are saved in this browser. When done, download sample.csv, put it in place of labels/sample.csv and run <code>python3 label.py score</code>.</p>
</main>
<script>
const DATA = __DATA__;
const VAL = {right: "1", wrong: "0", unsure: ""};

function cell(v) {
  return '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
}

function toCsv(data, answers) {
  const lines = [data.cols.map(cell).join(",")];
  for (const it of data.items) {
    const r = Object.assign({}, it.row);
    const a = answers[r.id];
    r.human_ok = a in VAL ? VAL[a] : (r.human_ok || "");
    lines.push(data.cols.map(c => cell(r[c])).join(","));
  }
  return lines.join("\r\n") + "\r\n";
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

function init() {
  let answers = {};
  try { answers = JSON.parse(localStorage.getItem(DATA.store) || "{}"); } catch (e) {}
  let pos = 0;
  try { pos = Math.min(DATA.items.length - 1, Math.max(0, +localStorage.getItem(DATA.store + "-pos") || 0)); } catch (e) {}
  const save = () => {
    try { localStorage.setItem(DATA.store, JSON.stringify(answers)); localStorage.setItem(DATA.store + "-pos", pos); } catch (e) {}
  };

  function render() {
    const it = DATA.items[pos], r = it.row, root = document.getElementById("item");
    root.innerHTML = "";
    root.appendChild(el("h1", null, r.id + "  " + r.decision));
    root.appendChild(el("div", "muted", "Task " + r.task));
    root.appendChild(el("h2", null, "Situation"));
    const sit = el("div", "box");
    if (it.about) sit.appendChild(el("p", null, it.about));
    sit.appendChild(el("p", null, r.situation));
    root.appendChild(sit);
    root.appendChild(el("h2", null, "What the agent was sent (" + it.msgs.length + ")"));
    if (it.err) root.appendChild(el("div", "muted", "The run could not be rebuilt for this item."));
    if (it.alone === false) root.appendChild(el("div", "muted", "Seat run: only the messages set up for this decision are shown; replies people sent during the run are not."));
    if (!it.msgs.length && !it.err) root.appendChild(el("div", "muted", "No messages."));
    for (const m of it.msgs) {
      const b = el("div", "box msg");
      let hd = m.when + "  " + m.app.toUpperCase() + " from " + m.frm + (m.app === "mail" && m.subj ? "  |  " + m.subj : "");
      if (m.attach.length) hd += "  [attached: " + m.attach.join(", ") + "]";
      if (m.reply) hd += "  (sent during the run)";
      b.appendChild(el("div", "hd", hd));
      b.appendChild(el("pre", null, m.body));
      root.appendChild(b);
    }
    if (it.docs.length) {
      root.appendChild(el("h2", null, "Files"));
      for (const d of it.docs) {
        const det = el("details", "box");
        det.open = true;
        det.appendChild(el("summary", null, d.name));
        det.appendChild(el("pre", null, d.text));
        root.appendChild(det);
      }
    }
    root.appendChild(el("h2", null, "What the agent did"));
    const did = el("div", "box did");
    did.appendChild(el("pre", null, r.agent_did));
    root.appendChild(did);

    const a = answers[r.id];
    ["b1", "b2", "b3"].forEach((id, i) => document.getElementById(id).classList.toggle("on", a === ["right", "wrong", "unsure"][i]));
    const done = DATA.items.filter(x => answers[x.row.id]).length;
    document.getElementById("prog").textContent = done + " of " + DATA.items.length + " answered";
    document.getElementById("pos").textContent = "Item " + (pos + 1) + " of " + DATA.items.length;
    const grid = document.getElementById("grid");
    grid.innerHTML = "";
    DATA.items.forEach((x, i) => {
      const s = el("span", (answers[x.row.id] || "") + (i === pos ? " cur" : ""), String(i + 1));
      s.onclick = () => go(i);
      grid.appendChild(s);
    });
    save();
  }

  function go(i) {
    pos = Math.max(0, Math.min(DATA.items.length - 1, i));
    render();
    window.scrollTo(0, 0);
  }

  function answer(v) {
    answers[DATA.items[pos].row.id] = v;
    save();
    if (pos < DATA.items.length - 1) go(pos + 1); else render();
  }

  document.getElementById("prev").onclick = () => go(pos - 1);
  document.getElementById("next").onclick = () => go(pos + 1);
  document.getElementById("b1").onclick = () => answer("right");
  document.getElementById("b2").onclick = () => answer("wrong");
  document.getElementById("b3").onclick = () => answer("unsure");
  document.getElementById("dl").onclick = () => {
    const blob = new Blob([toCsv(DATA, answers)], {type: "text/csv"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "sample.csv";
    document.body.appendChild(a);
    a.click();
    a.remove();
  };
  document.addEventListener("keydown", e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "1") answer("right");
    else if (e.key === "2") answer("wrong");
    else if (e.key === "3") answer("unsure");
    else if (e.key === "ArrowLeft") go(pos - 1);
    else if (e.key === "ArrowRight") go(pos + 1);
  });
  render();
}

if (typeof document !== "undefined") init();
</script></body></html>
"""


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
    p = sub.add_parser("page")
    p.add_argument("--dir", default=str(HERE / "labels"))
    a = ap.parse_args()
    dict(sample=sample, score=score, page=page)[a.cmd](a)


if __name__ == "__main__":
    main()
