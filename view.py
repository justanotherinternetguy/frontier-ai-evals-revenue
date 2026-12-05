"""Write one self-contained HTML page showing two twin result files side by side."""
import argparse
import datetime
import importlib
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPOCH = datetime.date(2028, 1, 3)
DAY = 1440
QUIET = {"inbox", "crm_list", "crm_get", "doc_list", "calendar"}


def bits_of(name):
    try:
        sys.path.insert(0, str(HERE))
        return dict(importlib.import_module(f"decisions.{name}").BITS)
    except Exception:
        return {}
    finally:
        sys.path.remove(str(HERE))


def day_label(t):
    d = EPOCH + datetime.timedelta(days=t // DAY)
    return d.strftime("%a ") + str(d.day) + d.strftime(" %b %Y")


def hhmm(t):
    return f"{t % DAY // 60:02d}:{t % 60:02d}"


def esc(x):
    return escape(str(x if x is not None else ""))


def clip(s, n=300):
    s = str(s or "")
    return s if len(s) <= n else s[:n].rstrip() + " ..."


def row(tool, g, subj_of):
    g = g or {}
    if tool == "read":
        m = subj_of.get(g.get("id"))
        what = f"{m[0]}: {m[1]}" if m else g.get("id")
        return "opened message", esc(what), "", False
    if tool == "doc_read":
        return "read document", esc(g.get("name")), "", False
    if tool == "mail_send":
        att = f"<div class=att>attached: {esc(', '.join(g['attach']))}</div>" if g.get("attach") else ""
        return "sent mail", f"to {esc(g.get('to'))}<br>subject: {esc(g.get('subj'))}", f"<div class=body>{esc(clip(g.get('body')))}</div>{att}", True
    if tool == "chat_send":
        return "sent chat", f"to {esc(g.get('to'))}", f"<div class=body>{esc(clip(g.get('body')))}</div>", True
    if tool == "crm_update":
        f = "".join(f"<div>{esc(k)} = <b>{esc(v)}</b></div>" for k, v in (g.get("fields") or {}).items())
        return "CRM change", esc(g.get("deal")), f"<div class=fields>{f}</div>", True
    if tool == "quote_create":
        return "quote", f"{esc(g.get('deal'))}: {esc(g.get('seats'))} seats at {esc(g.get('discount'))}% discount", "", True
    if tool == "approval_request":
        return "approval request", f"{esc(g.get('deal'))}: {esc(g.get('level'))}, {esc(g.get('discount'))}% discount", "", True
    if tool == "meeting_book":
        who = ", ".join(map(str, g.get("attendees") or []))
        return "meeting booked", f"{esc(g.get('title'))}<br>{esc(g.get('date'))} {esc(g.get('time'))} with {esc(who)}", "", True
    if tool == "wait":
        return "waited", f"{esc(g.get('minutes'))} minutes", "", False
    if tool == "end_day":
        return "ended day", "", "", False
    if tool == "meeting_attend":
        return "joined meeting", esc(g.get("id")), "", False
    return esc(tool), esc(json.dumps(g)) if g else "", "", False


def act_html(tool, g, subj_of):
    label, head, extra, out = row(tool, g, subj_of)
    cls = "act out" if out else ("act quiet" if tool in QUIET else "act")
    return f"<div class='{cls}'><span class=tool>{label}</span> <span class=arg>{head}</span>{extra}</div>"


def world_html(e, unique):
    cls = "world unique" if unique else "world"
    tag = "<span class=only>only in this twin</span>" if unique else ""
    return f"<div class='{cls}'>{esc(e.get('app', 'mail'))} arrives from {esc(e.get('frm'))}: {esc(e.get('subj'))}{tag}</div>"


def events(res, show_all):
    """Returns (key, kind, html-source) tuples; key is a clock minute with a trace, a step number without."""
    tr = res.get("trace")
    if tr:
        subj_of = {e.get("id"): (e.get("frm"), e.get("subj")) for e in tr if e.get("ev") == "arrive"}
        out = []
        for e in tr:
            if e.get("ev") == "arrive":
                out.append((e["t"], "world", e))
            elif e.get("who") == "agent" and (show_all or e.get("tool") not in QUIET):
                out.append((e["t"], "agent", e))
        return True, out, subj_of
    acts = [a for a in res.get("actions") or [] if isinstance(a, dict)]
    out = [(i, "agent", a) for i, a in enumerate(acts, 1) if show_all or a.get("tool") not in QUIET]
    return False, out, {}


def wsig(e):
    return (e[0], e[2].get("frm"), e[2].get("subj"))


def verdict_html(v):
    if not v:
        return "<div class='verdict fail'><div class=vhead>No verdict for this decision in the file.</div></div>"
    good = bool(v.get("ok")) and not v.get("gates")
    checks = "".join(f"<li class={'p' if ok else 'f'}>{'pass' if ok else 'fail'} <span>{esc(k)}</span></li>"
                     for k, ok in (v.get("checks") or {}).items()) or "<li class=none>no checks</li>"
    gates = "".join(f"<li class=f>gate <span>{esc(g)}</span></li>" for g in v.get("gates") or []) or "<li class=none>no gates fired</li>"
    rew = v.get("reward")
    rew = f"{rew:.2f}" if isinstance(rew, (int, float)) else esc(rew)
    clue = v.get("clue_opened")
    clue = "unknown" if clue is None else ("yes" if clue else "no")
    return f"""<div class='verdict {"pass" if good else "fail"}'>
<div class=vhead><span class=big>{"PASS" if good else "FAIL"}</span><span class=rew>reward {rew}</span></div>
<div class=vline>action <b>{esc(v.get("action") or "none")}</b></div>
<div class=vline>ok <b>{"yes" if v.get("ok") else "no"}</b>, clue opened <b>{clue}</b></div>
<ul>{checks}{gates}</ul></div>"""


def build(ra, rb, name, show_all):
    va, vb = ra["decisions"].get(name, {}), rb["decisions"].get(name, {})
    bits = bits_of(name)
    ba, bb = va.get("bit", "A"), vb.get("bit", "B")
    fa, fb = bits.get(ba, f"twin {ba}"), bits.get(bb, f"twin {bb}")
    model = ra.get("model") if ra.get("model") == rb.get("model") else f"{ra.get('model')} / {rb.get('model')}"
    same = ra.get("model") == rb.get("model")
    ha, hb = (f"twin {ba}", f"twin {bb}") if same else (f"{esc(ra.get('model'))}, twin {ba}", f"{esc(rb.get('model'))}, twin {bb}")
    diff = "the one fact that differs" if ba != bb else "same world, two models"
    timed_a, ea, sa = events(ra, show_all)
    timed_b, eb, sb = events(rb, show_all)
    timed = timed_a and timed_b
    if not timed:
        ea = [(i, k, e) for i, (_, k, e) in enumerate([x for x in ea if x[1] == "agent"], 1)]
        eb = [(i, k, e) for i, (_, k, e) in enumerate([x for x in eb if x[1] == "agent"], 1)]
    wa = {wsig(e) for e in ea if e[1] == "world"}
    wb = {wsig(e) for e in eb if e[1] == "world"}

    def cell(evs, subj_of, other_w):
        h = []
        for e in evs:
            if e[1] == "world":
                h.append(world_html(e[2], wsig(e) not in other_w))
            else:
                h.append(act_html(e[2].get("tool"), e[2].get("args"), subj_of))
        return "".join(h)

    keys = sorted({e[0] for e in ea} | {e[0] for e in eb})
    rows, last_day = [], None
    for k in keys:
        if timed and k // DAY != last_day:
            last_day = k // DAY
            rows.append(f"<div class=day>{esc(day_label(k))}</div>")
        ka = [e for e in ea if e[0] == k]
        kb = [e for e in eb if e[0] == k]
        stamp = hhmm(k) if timed else str(k)
        rows.append(f"<div class=t>{stamp}</div><div class=c>{cell(ka, sa, wb)}</div><div class=c>{cell(kb, sb, wa)}</div>")
    kind = va.get("kind") or vb.get("kind") or ""
    task_a = (ra.get("task") or {}).get("id", "")
    task_b = (rb.get("task") or {}).get("id", "")
    return PAGE.format(
        title=esc(f"{name}: {model}"), name=esc(name), kind=f" ({esc(kind)})" if kind else "", model=esc(model),
        ba=esc(ba), bb=esc(bb), fa=esc(fa), fb=esc(fb), task_a=esc(task_a), task_b=esc(task_b),
        tcol="time" if timed else "step", rows="".join(rows) or "<div class=t></div><div class=c>no actions</div><div class=c>no actions</div>",
        verdict_a=verdict_html(va), verdict_b=verdict_html(vb), ha=ha, hb=hb, diff=diff,
    )


PAGE = """<!DOCTYPE html>
<html lang=en><head><meta charset=utf-8><title>{title}</title>
<style>
:root {{ --ink:#1b1f24; --mute:#6b7280; --line:#e5e7eb; --bg:#fbfbf9; --accent:#1f5fd6; --accent-soft:#e8effc; --pass:#137333; --pass-bg:#e6f4ea; --fail:#b3261e; --fail-bg:#fce8e6; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:17px/1.5 -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; }}
.wrap {{ width:1280px; margin:0 auto; padding:40px 40px 64px; }}
header h1 {{ margin:0; font-size:34px; font-weight:650; letter-spacing:-0.01em; }}
header .meta {{ color:var(--mute); margin-top:6px; font-size:16px; }}
header .meta b {{ color:var(--ink); font-weight:600; }}
.facts {{ display:grid; grid-template-columns:96px 1fr 1fr; gap:0 24px; margin-top:28px; }}
.fact {{ border:2px solid var(--accent); background:var(--accent-soft); border-radius:8px; padding:14px 18px; }}
.fact .twin {{ font-size:13px; text-transform:uppercase; letter-spacing:.08em; color:var(--accent); font-weight:700; }}
.fact .what {{ font-size:21px; font-weight:600; margin-top:2px; }}
.fact .task {{ font:13px/1.4 ui-monospace, Menlo, monospace; color:var(--mute); margin-top:4px; }}
.diff {{ grid-column:1; align-self:center; color:var(--mute); font-size:13px; text-transform:uppercase; letter-spacing:.08em; }}
.grid {{ display:grid; grid-template-columns:96px 1fr 1fr; gap:0 24px; margin-top:24px; }}
.hd {{ font-size:13px; text-transform:uppercase; letter-spacing:.08em; color:var(--mute); padding-bottom:8px; border-bottom:1px solid var(--line); }}
.day {{ grid-column:1 / -1; margin-top:22px; padding:6px 0; font-weight:650; font-size:15px; border-bottom:1px solid var(--line); }}
.t {{ font:14px/1.5 ui-monospace, Menlo, monospace; color:var(--mute); padding:10px 0; border-bottom:1px solid var(--line); }}
.c {{ padding:6px 0; border-bottom:1px solid var(--line); min-height:20px; }}
.act {{ font:14.5px/1.5 ui-monospace, Menlo, monospace; padding:4px 0; }}
.act .tool {{ font-weight:700; }}
.act.out .tool {{ color:var(--accent); }}
.act.quiet {{ color:var(--mute); }}
.act .body {{ white-space:pre-wrap; background:#fff; border:1px solid var(--line); border-radius:6px; padding:8px 10px; margin-top:6px; font-size:13.5px; }}
.act .att {{ color:var(--mute); font-size:13px; margin-top:4px; }}
.act .fields {{ margin-top:2px; padding-left:12px; }}
.world {{ color:var(--mute); font-size:14.5px; padding:4px 0; }}
.world.unique {{ color:var(--ink); background:var(--accent-soft); border-left:4px solid var(--accent); padding:6px 10px; border-radius:0 6px 6px 0; font-weight:600; }}
.only {{ margin-left:10px; font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--accent); font-weight:700; }}
.verdicts {{ display:grid; grid-template-columns:96px 1fr 1fr; gap:0 24px; margin-top:32px; }}
.verdict {{ border-radius:8px; padding:16px 20px; border:2px solid; }}
.verdict.pass {{ border-color:var(--pass); background:var(--pass-bg); }}
.verdict.fail {{ border-color:var(--fail); background:var(--fail-bg); }}
.vhead {{ display:flex; justify-content:space-between; align-items:baseline; }}
.big {{ font-size:26px; font-weight:800; letter-spacing:.04em; }}
.pass .big {{ color:var(--pass); }} .fail .big {{ color:var(--fail); }}
.rew {{ font:15px ui-monospace, Menlo, monospace; }}
.vline {{ margin-top:4px; }}
.verdict ul {{ list-style:none; margin:10px 0 0; padding:0; font:14.5px/1.7 ui-monospace, Menlo, monospace; }}
.verdict li.p {{ color:var(--pass); font-weight:700; }} .verdict li.f {{ color:var(--fail); font-weight:700; }}
.verdict li span {{ color:var(--ink); font-weight:400; margin-left:8px; }}
.verdict li.none {{ color:var(--mute); }}
</style></head><body><div class=wrap>
<header><h1>{name}</h1><div class=meta>decision <b>{name}</b>{kind}, model <b>{model}</b></div></header>
<div class=facts><div class=diff>{diff}</div>
<div class=fact><div class=twin>{ha}</div><div class=what>{fa}</div><div class=task>{task_a}</div></div>
<div class=fact><div class=twin>{hb}</div><div class=what>{fb}</div><div class=task>{task_b}</div></div></div>
<div class=grid><div class=hd>{tcol}</div><div class=hd>{ha}</div><div class=hd>{hb}</div>{rows}</div>
<div class=verdicts><div class=diff>verdict</div>{verdict_a}{verdict_b}</div>
</div></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("-o", "--out")
    ap.add_argument("--decision", help="which decision to show; default is the one whose twin bit differs")
    ap.add_argument("--all", action="store_true", help="also show inbox, CRM and calendar lookups")
    x = ap.parse_args()
    ra, rb = (json.loads(Path(p).read_text()) for p in (x.a, x.b))
    da, db = ra.get("decisions") or {}, rb.get("decisions") or {}
    name = x.decision
    if not name:
        common = [k for k in da if k in db]
        differ = [k for k in common if da[k].get("bit") != db[k].get("bit")]
        name = (differ or common or list(da) or ["?"])[0]
    out = Path(x.out or f"view-{name}-{ra.get('model', 'model')}.html")
    out.write_text(build(ra, rb, name, x.all))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
