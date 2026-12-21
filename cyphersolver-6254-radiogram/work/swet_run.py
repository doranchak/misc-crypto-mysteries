"""Run the open SWET transcriptions through (1) the swet1921 order bank and (2) a fresh
order search, with shuffled-group controls for both. Needs numpy (use the venv python).

Phase 1, bank: every order in the swet1921 bank (pool.tsv, wires.json, the Latin-table
orders, and 090b from 590), with the body aligned to the indicator length: as is, one or
two masked groups inserted / surplus groups deleted (best place), and one deletion plus
one insertion. Placement is chosen with the fast pair score; the best few configurations
are then scored with the character 5-gram model (lm.py).

Phase 2, fresh: for messages that phase 1 does not read, simulated annealing over column
orders for widths 14-32 (swet_solve2.anneal), table fixed.

Controls: the same procedure on copies of the message with body groups 11..n-3 shuffled
(indicators and end kept).

usage: python swet_run.py bank [ids...]      -> results/bank.json
       python swet_run.py fresh [ids...]     -> results/fresh/<id>.json
       python swet_run.py controls N          -> results/controls.json
"""
import json
import os
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import swet
import swet_batch as sb
import swet_solve2 as s2

HERE = Path(__file__).resolve().parent
OPEN = HERE.parent / "swet_open"
TR = OPEN / "transcripts"
RES = OPEN / "results"


def lengths_for(body, ind):
    out = []
    for x in (ind["c"], ind["e"], ind["b"]):
        if x.isdigit() and 100 <= int(x) <= 998 and int(x) not in out:
            out.append(int(x))
    out.sort(key=lambda L: abs(sb.expected_groups(L)[0] - len(body)))
    good = [L for L in out if abs(sb.expected_groups(L)[0] - len(body)) <= 2]
    if not good:
        # derive from the body, trying fills 0-4 consistent with the last group
        last = body[-1]
        for f in range(4, -1, -1):
            if f == 0 or last.endswith("0" * f):
                good.append((len(body) - 2) * 5 - 10 - f)
                break
    return good


def seqarr(body, fill):
    s = [c for c, _ in swet.stream(body)]
    s = s[: len(s) - fill] if fill else s
    return np.array([int(c) if c.isdigit() else -1 for c in s], dtype=np.int16)


def variants(body, exp):
    """Yield (edit label, body) aligning body to exp groups."""
    n = len(body)
    d = n - exp
    if d == 0:
        yield "", body
        for i in range(10, n - 3):
            b1 = body[:i] + body[i + 1:]
            for j in range(10, n - 3):
                if abs(i - j) < 1:
                    continue
                yield f"D{i + 1}I{j + 1}", b1[:j] + ["?????"] + b1[j:]
    elif d < 0:
        if d == -1:
            for i in range(10, n):
                yield f"I{i + 1}", body[:i] + ["?????"] + body[i:]
        elif d == -2:
            for i in range(10, n):
                b1 = body[:i] + ["?????"] + body[i:]
                for j in range(i, n + 1):
                    yield f"I{i + 1}I{j + 1}", b1[:j] + ["?????"] + b1[j:]
    else:
        if d == 1:
            for i in range(10, n - 3):
                yield f"D{i + 1}", body[:i] + body[i + 1:]
        elif d == 2:
            for i in range(10, n - 3):
                b1 = body[:i] + body[i + 1:]
                for j in range(i, n - 4):
                    yield f"D{i + 1}D{j + 2}", b1[:j] + b1[j + 1:]


def bank_one(path, shuffle=None, topk=4):
    p = sb.parse(path)
    if p is None or len(p["body"]) < 16:
        return dict(id=Path(path).stem, status="too short or empty")
    body = list(p["body"])
    if shuffle is not None:
        rng = random.Random(shuffle)
        mid = body[10:-3]
        rng.shuffle(mid)
        body = body[:10] + mid + body[-3:]
    ind = swet.indicators(body)
    codes = []
    for c in (ind["a"], ind["b"], ind["e"]):
        if "?" not in c and c.startswith("0") and c not in codes:
            codes.append(c)
    cands = []
    for L in lengths_for(body, ind):
        exp, fill = sb.expected_groups(L)
        if L <= 0:
            continue
        for lab, b in variants(body, exp):
            seq = seqarr(b, fill)
            if len(seq) != L:
                continue
            m = s2.Msg(seq)
            for code, olab, o in sb.ALL_ORDERS:
                if len(o) * 2 > L:
                    continue
                cands.append((s2.pscore([m], o), L, fill, lab, code, olab, o, b))
        # keep memory bounded
        cands.sort(key=lambda x: -x[0])
        cands = cands[:200]
    lm = sb.lm()
    scored = []
    seen = set()
    for c in cands:
        key = (c[5], c[3])
        if key in seen:
            continue
        seen.add(key)
        ps, L, fill, lab, code, olab, o, b = c
        text = "".join(x[1] for x in swet.decode(b, o, fill))
        scored.append(dict(lm=round(lm.score(text)[0], 4), pair=round(ps, 4), length=L, fill=fill,
                           edit=lab, code=code, order_label=olab, order=o, text=text))
        if len(scored) >= topk * 3:
            break
    scored.sort(key=lambda x: -x["lm"])
    # best with the indicator's own code
    own = [x for x in scored if x["code"] in codes]
    # Latin (German/French) table: every bank order on the plain / singly repaired body
    import latin
    lat = None
    for L in lengths_for(body, ind):
        exp, fill = sb.expected_groups(L)
        d = len(body) - exp
        bodies = [("", body)] if d == 0 else (list(variants(body, exp)) if abs(d) == 1 else [])
        for lab, b in bodies:
            if len(swet.stream(b)) - fill != L:
                continue
            for code, olab, o in sb.ALL_ORDERS:
                if len(o) * 2 > L:
                    continue
                t = latin.decode(b, o, fill)
                sc, lang = latin.score(t)
                if lat is None or sc > lat["score"]:
                    lat = dict(score=round(sc, 4), lang=lang, order_label=olab, code=code, edit=lab,
                               length=L, fill=fill, text=t)
    return dict(id=Path(path).stem, nbody=len(body), indicators={k: ind[k] for k in "acebx" if k in ind},
                codes=codes, best=scored[:topk], best_own_code=own[:1], latin=lat)


def run_bank(ids):
    paths = [TR / f"{i}.txt" for i in ids] if ids else sorted(TR.glob("*.txt"))
    with Pool(int(os.environ.get("PROCS", 16))) as pool:
        res = pool.map(bank_one, [str(p) for p in paths])
    out = {}
    f = RES / "bank.json"
    if f.exists():
        out = json.loads(f.read_text(encoding="utf-8"))
    for r in res:
        out[r["id"]] = r
        b = r.get("best", [{}])[0] if r.get("best") else {}
        print(f"{r['id']:>7} n={r.get('nbody')} codes={r.get('codes')} best lm={b.get('lm')} "
              f"{b.get('order_label')} edit={b.get('edit')} L={b.get('length')} | {b.get('text', '')[:80]}")
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def bank_control(args):
    path, seed = args
    r = bank_one(path, shuffle=seed, topk=1)
    return r["best"][0]["lm"] if r.get("best") else None


def run_controls(n):
    paths = sorted(TR.glob("*.txt"))
    rng = random.Random(1)
    jobs = [(str(rng.choice(paths)), 1000 + k) for k in range(n)]
    with Pool(int(os.environ.get("PROCS", 16))) as pool:
        res = pool.map(bank_control, jobs)
    vals = sorted(x for x in res if x is not None)
    out = dict(n=len(vals), max=vals[-1], q95=vals[int(0.95 * len(vals)) - 1], median=vals[len(vals) // 2],
               values=vals, jobs=jobs)
    (RES / "bank_controls.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print({k: out[k] for k in ("n", "max", "q95", "median")})


def refine_alignment(path, r):
    """If the body is not the indicated size, the search padded/trimmed at the end. Try every
    insertion/deletion place with the top orders, then re-anneal from the best."""
    p = sb.parse(path)
    body = list(p["body"])
    L = r["lengths"][0]
    exp, fill = sb.expected_groups(L)
    if len(body) == exp or abs(len(body) - exp) > 2:
        return r
    best = None
    for res in r["results"][:3]:
        o = res["order"]
        for lab, b in variants(body, exp):
            if lab.startswith("D") and "I" in lab:
                continue
            seq = seqarr(b, fill)
            if len(seq) != L:
                continue
            sc = s2.pscore([s2.Msg(seq)], o)
            if best is None or sc > best[0]:
                best = (sc, lab, seq, o)
    if best is None:
        return r
    sc, lab, seq, o = best
    jobs = [([seq], len(o), 31 * k + 7, 60000, o) for k in range(8)]
    with Pool(8) as pool:
        out = pool.map(s2.anneal, jobs)
    out.sort(key=lambda x: -x[0])
    bs, w, _, o2 = out[0]
    lm = sb.lm()
    t = s2.text_of(s2.Msg(seq), o2)
    r["refined"] = dict(edit=lab, pair_score=round(bs, 4), lm=[round(lm.score(t)[0], 4)], width=w, order=o2, texts=[t])
    if r["refined"]["lm"][0] > r["results"][0]["lm"][0]:
        r["results"].insert(0, dict(r["refined"]))
    return r


def run_fresh(ids, shuffle=None):
    (RES / "fresh").mkdir(parents=True, exist_ok=True)
    ws = s2.widths(os.environ.get("WIDTHS", "14-32"))
    for i in ids:
        path = TR / f"{i}.txt"
        r = s2.solve([str(path)], ws, int(os.environ.get("ITERS", 150000)),
                     int(os.environ.get("RESTARTS", 4)), int(os.environ.get("PROCS", 16)), shuffle)
        if shuffle is None:
            r = refine_alignment(path, r)
        tag = f"{i}" if shuffle is None else f"{i}.ctl{shuffle}"
        (RES / "fresh" / f"{tag}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        b = r["results"][0]
        print(f"{tag:>10} w={b['width']} pair={b['pair_score']} lm={b['lm']} | {b['texts'][0][:90]}", flush=True)


def run_variants():
    """Phase 1 on the de-duplicated working copies in swet_open/variants (swet_dedup.py)."""
    paths = sorted((OPEN / "variants").glob("*.txt"))
    with Pool(int(os.environ.get("PROCS", 16))) as pool:
        res = pool.map(bank_one, [str(p) for p in paths])
    out = {}
    for p, r in zip(paths, res):
        r["variant"] = "repeats removed (swet_dedup.py)"
        out[p.stem] = r
        b = r["best"][0] if r.get("best") else {}
        lat = r.get("latin") or {}
        print(f"{p.stem:>7} best lm={b.get('lm')} {b.get('order_label')} edit={b.get('edit')} "
              f"latin={lat.get('score')} | {b.get('text', '')[:80]}")
    (RES / "bank_variants.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    RES.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1]
    if mode == "bank":
        run_bank(sys.argv[2:])
    elif mode == "variants":
        run_variants()
    elif mode == "controls":
        run_controls(int(sys.argv[2]))
    elif mode == "fresh":
        run_fresh(sys.argv[2:])
    elif mode == "freshctl":
        seed = int(sys.argv[2])
        run_fresh(sys.argv[3:], shuffle=seed)
