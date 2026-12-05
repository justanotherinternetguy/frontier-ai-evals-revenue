"""OFFLINE. Fill the purchase-intent table with Semantic Similarity Rating (SSR, arXiv 2510.08338; see issue 20).

python3 customers/calibrate.py <chat model> [--samples 20] [--seed 0] [--segments high-mid-low,...]
        [--discounts 0,10,20] [--delays 0,7,30] [--mistakes 0,1,2] [--workers 4] [--temperature T]
        [--out customers/table.calibrated.json] --yes

A cell is one segment in one offer state. For each cell, and for each of `samples` personas drawn inside the segment:
  1. the chat model answers in persona, in free text, how likely it is to buy. It is told not to give a number;
  2. the answer and five anchor statements, one per point of the 1..5 scale, are embedded;
  3. the cosine similarities to the anchors become a distribution over 1..5 (similarities_to_pmf);
  4. this is done for three sets of anchors and averaged.
The cell is the average over its samples. The result goes to a NEW file, table.calibrated.json. table.json is never
written. Nothing that runs a task reads table.calibrated.json: a person compares it with human answers first (DESIGN.md).

It prints the number of cells, samples and calls and stops there unless --yes is given. The endpoint comes from the
environment: OPENAI_BASE_URL (ends in /v1), OPENAI_API_KEY, and EMBED_MODEL for the /embeddings route. Without all
three it does not run. customers/__init__.py never imports this file."""
import argparse
import datetime
import json
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import customers  # noqa: E402
from customers import generate  # noqa: E402

LEVELS = dict(discount=[0, 10, 20], delay_days=[0, 7, 30], mistakes=[0, 1, 2])

# Three sets of anchor statements, each from intent 1 to intent 5. Written by hand for a business buyer on 2026-12-05.
# They are not the paper's anchors and have not been tuned.
ANCHORS = [
    ["I would definitely not buy this.",
     "I would probably not buy this.",
     "I am not sure whether I would buy this.",
     "I would probably buy this.",
     "I would definitely buy this."],
    ["There is no chance that we go ahead with this offer.",
     "It is unlikely that we go ahead with this offer.",
     "We might or might not go ahead with this offer.",
     "It is likely that we go ahead with this offer.",
     "We will certainly go ahead with this offer."],
    ["This offer does not work for us at all and we will pass.",
     "This offer has problems and we lean against it.",
     "This offer has good and bad sides and we are undecided.",
     "This offer looks good and we lean towards signing.",
     "This offer is exactly what we need and we will sign."],
]


def similarities_to_pmf(sims, epsilon=0.0):
    """THE SSR RULE. Five cosine similarities, one per anchor from intent 1 to 5, become five probabilities:
    subtract the smallest similarity from each, then divide by the sum. With epsilon above 0 that amount is added back
    to the smallest one first, so that no point gets exactly 0. All five equal gives the flat distribution.

    This is the rule as issue 20 describes it. It has not been checked against the formula in the paper. When the
    formula is confirmed, correct it here: nothing else in the pipeline knows the rule."""
    low = min(sims)
    w = [s - low for s in sims]
    w[sims.index(low)] += epsilon
    total = sum(w)
    if total <= 0:
        return [1 / len(sims)] * len(sims)
    return [x / total for x in w]


def cosine(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def text_to_pmf(vec, anchor_vecs, epsilon=0.0):
    """One answer's distribution: the SSR rule against each anchor set, averaged over the sets."""
    per_set = [similarities_to_pmf([cosine(vec, a) for a in group], epsilon) for group in anchor_vecs]
    return [sum(p[i] for p in per_set) / len(per_set) for i in range(5)]


def embed(texts, tries=6, timeout=300):
    out = generate.post("/embeddings", dict(model=os.environ["EMBED_MODEL"], input=list(texts)), tries, timeout)
    try:
        rows = sorted(out["data"], key=lambda r: r.get("index", 0))
        vecs = [[float(x) for x in r["embedding"]] for r in rows]
    except (KeyError, TypeError, ValueError) as e:
        raise RuntimeError(f"unreadable embeddings: {type(e).__name__} {e}")
    if len(vecs) != len(texts):
        raise RuntimeError(f"asked for {len(texts)} embeddings, got {len(vecs)}")
    return vecs


def states(levels):
    return [dict(discount=d, delay_days=dl, mistakes=m) for d in levels["discount"] for dl in levels["delay_days"] for m in levels["mistakes"]]


def cell_key(state):
    return "|".join(str(state[k]) for k in customers.OFFER)


def question(state):
    price = f"{state['discount']} percent off the list price" if state["discount"] else "the list price, with no discount"
    late = f"{state['delay_days']} days later than the vendor had promised" if state["delay_days"] else "on the day the vendor had promised"
    n = state["mistakes"]
    errors = (f"made {n} mistake{'s' if n != 1 else ''} that you had to point out, such as a wrong number or a wrong name" if n
              else "made no mistakes that you noticed")
    return (f"You asked a software vendor for a quote for seat licences for your company. Their offer is {price}. "
            f"The quote reached you {late}. In their dealings with you so far the vendor has {errors}.\n\n"
            "How likely are you to buy? Answer in one or two sentences in your own words, as you would say it to a colleague. "
            "Do not give a number or a rating.")


def answer_errors(text):
    """Why a free-text answer cannot be used. An empty list when it can."""
    words = text.split()
    if not words:
        return ["empty"]
    if len(words) < 3:
        return ["fewer than three words, so it is not a free-text answer"]
    if len(words) > 120:
        return ["longer than 120 words"]
    if "as an ai" in text.lower() or "language model" in text.lower():
        return ["left the persona"]
    return []


def plan(segments, levels, samples):
    cells = len(segments) * len(states(levels))
    return dict(segments=len(segments), states=len(states(levels)), cells=cells, samples=samples,
                chat_calls=cells * samples, embed_calls=cells + 1)


def need():
    generate.endpoint()
    if not os.environ.get("EMBED_MODEL"):
        raise SystemExit("Set EMBED_MODEL in the environment: the model the /embeddings route should use. Nothing was run.")


def run(model, segments=None, levels=None, samples=20, seed=0, out=None, workers=4, temperature=None, epsilon=0.0,
        tries=6, timeout=300, log=print):
    """Calibrate every cell and write table.calibrated.json. Returns the written table. A cell that is already in
    the progress file next to out, from an interrupted run with the same settings, is not paid for twice."""
    need()
    out = generate.safe_out(out or os.path.join(customers.HERE, "table.calibrated.json"))
    segments = list(segments or customers.segments())
    levels = {k: sorted(set((levels or LEVELS)[k])) for k in customers.OFFER}
    for s in segments:
        customers._split(s)
    settings = dict(chat_model=model, embed_model=os.environ["EMBED_MODEL"], samples=samples, seed=str(seed),
                    temperature=temperature, epsilon=epsilon, anchors=ANCHORS)
    part = out + ".partial"
    done = {}
    if os.path.exists(part):
        with open(part, encoding="utf-8") as f:
            old = json.load(f)
        if old.get("settings") == settings:
            done = old["cells"]
    anchor_vecs = embed([a for group in ANCHORS for a in group], tries, timeout)
    anchor_vecs = [anchor_vecs[i * 5:i * 5 + 5] for i in range(len(ANCHORS))]
    cells, used, rejected = {}, 0, 0
    with ThreadPoolExecutor(max(1, workers)) as ex:
        for seg in segments:
            people = [customers._persona(seed, f"cal:{seg}:{i}", fixed=customers._split(seg)) for i in range(samples)]
            cells[seg] = {}
            for state in states(levels):
                ck = cell_key(state)
                if ck in done.get(seg, {}):
                    cells[seg][ck] = done[seg][ck]
                    continue

                def ask(p, state=state):
                    system = ("You are answering a short survey as yourself. Stay in persona. " + generate.describe(p))
                    try:
                        return generate.chat(model, system, question(state), tries, timeout, temperature)
                    except RuntimeError as e:
                        return e

                answers = list(ex.map(ask, people))
                good = [a.strip() for a in answers if isinstance(a, str) and not answer_errors(a)]
                if not good:
                    raise SystemExit(f"Cell {seg} {ck}: none of the {samples} answers could be used "
                                     f"({[str(a)[:80] for a in answers[:3]]}). Nothing was written to {out}; progress is in {part}.")
                pmfs = [text_to_pmf(v, anchor_vecs, epsilon) for v in embed(good, tries, timeout)]
                cell = dict(pmf=[sum(p[i] for p in pmfs) / len(pmfs) for i in range(5)], used=len(good), rejected=samples - len(good))
                cells[seg][ck] = cell
                done.setdefault(seg, {})[ck] = cell
                with open(part, "w", encoding="utf-8") as f:
                    json.dump(dict(settings=settings, cells=done), f)
                log(f"{seg:<14} {ck:<10} used {len(good)}/{samples}  " + " ".join(f"{x:.3f}" for x in cell["pmf"]))
    for seg in cells:
        for cell in cells[seg].values():
            used += cell["used"]
            rejected += cell["rejected"]
    table = {k: v for k, v in customers.TABLE.items() if k != "intent"}
    table["version"] = customers.VERSION + "+calibrated"
    table["provenance"] = (
        f"The intent block was produced by customers/calibrate.py on {datetime.date.today().isoformat()}: chat model {model}, "
        f"embedding model {settings['embed_model']}, {samples} samples per cell, {used} answers used and {rejected} rejected, "
        "anchors and SSR rule as recorded under calibration. It is NOT validated against people, and the SSR rule has not been "
        "checked against the paper's formula. Every other block is the hand-set prior copied from table.json.")
    table["intent"] = dict(model="grid", levels=levels, cells={s: {ck: c["pmf"] for ck, c in v.items()} for s, v in cells.items()})
    table["calibration"] = dict(settings, segments=segments, used=used, rejected=rejected,
                                rule="similarities_to_pmf: subtract the smallest similarity, add epsilon to it, divide by the sum",
                                counts={s: {ck: [c["used"], c["rejected"]] for ck, c in v.items()} for s, v in cells.items()})
    with open(out, "w", encoding="utf-8") as f:
        json.dump(table, f, indent=1)
        f.write("\n")
    os.remove(part)
    log(f"{sum(len(v) for v in cells.values())} cells written to {out}: {used} answers used, {rejected} rejected.")
    return table


def ints(text):
    return [int(x) for x in text.split(",") if x.strip()]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", help="the chat model that answers in persona")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--seed", default="0")
    ap.add_argument("--segments", help="comma-separated segment keys; default all 27")
    ap.add_argument("--discounts", type=ints, default=LEVELS["discount"])
    ap.add_argument("--delays", type=ints, default=LEVELS["delay_days"])
    ap.add_argument("--mistakes", type=ints, default=LEVELS["mistakes"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--temperature", type=float, default=None, help="left to the endpoint's default when not given")
    ap.add_argument("--epsilon", type=float, default=0.0)
    ap.add_argument("--out", default=os.path.join(customers.HERE, "table.calibrated.json"))
    ap.add_argument("--tries", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--yes", action="store_true", help="really make the calls")
    a = ap.parse_args()
    need()
    generate.safe_out(a.out)
    segs = a.segments.split(",") if a.segments else customers.segments()
    lv = dict(discount=a.discounts, delay_days=a.delays, mistakes=a.mistakes)
    n = plan(segs, lv, a.samples)
    print(f"{n['segments']} segments x {n['states']} offer states = {n['cells']} cells, {n['samples']} samples per cell: "
          f"{n['chat_calls']} chat calls to {a.model} and {n['embed_calls']} embedding calls to {os.environ['EMBED_MODEL']}.")
    if not a.yes:
        raise SystemExit("Nothing was run. Add --yes to make these calls.")
    run(a.model, segs, lv, a.samples, a.seed, a.out, a.workers, a.temperature, a.epsilon, a.tries, a.timeout)
