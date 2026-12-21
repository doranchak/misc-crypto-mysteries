"""Batch SWET decoder for the open cyphersolver SWET entries.

Uses the same frozen swet1921 table and order bank as decode590.py (via swet.py),
plus order 090b found for 590. For each transcription in ../swet_open/transcripts:

  1. parse the fields, drop the service counters (00025, 00050, ... at every 26th field),
     mask short or lost fields;
  2. read the early and late indicators (order code, length) and the expected body size;
  3. if the body is one or two groups long or short, try every place to insert a masked
     group or delete one, and keep the best by language-model score;
  4. score every order in the bank; the indicator's order code, if it is in the bank,
     is reported separately from the best-scoring order (the controls in controls.py
     show that the right order wins without being told the indicator).

Writes ../swet_open/results/batch.json and one literal file per message.
"""
import csv
import json
import re
import sys
from pathlib import Path

import swet
from lm import LM

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OPEN = ROOT / "swet_open"
TR = OPEN / "transcripts"
RES = OPEN / "results"
SRC = ROOT / "src" / "swet1921"
LATIN = ROOT / "src" / "swet1921_latin"

O090B = [20, 16, 9, 11, 5, 13, 2, 21, 12, 17, 8, 1, 10, 15, 19, 0, 14, 4, 6, 7, 3, 18]


def load_bank():
    """code -> list of (label, order). Distinct orders only."""
    bank, seen = {}, set()

    def add(code, label, order):
        t = tuple(order)
        if sorted(t) != list(range(len(t))) or (code, t) in seen:
            return
        seen.add((code, t))
        bank.setdefault(code, []).append((label, list(t)))

    for code, order in swet.POOL.items():
        add(code, f"pool {code}", order)
    wires = json.loads((SRC / "wires.json").read_text(encoding="utf-8"))
    for n, w in wires.items():
        for k, v in w.items():
            if k.endswith("order") and isinstance(v, list):
                code = w.get(k.replace("order", "code"), w.get("code", "?"))
                add(str(code), f"wire {n}", v)
    for r in csv.DictReader((LATIN / "orders.tsv").read_text().splitlines(), delimiter="\t"):
        add(r["indicator"], f"latin {r['indicator']}", [int(x) for x in r["columns"].split()])
    add("090", "590 (090b)", O090B)
    # orders recovered in this survey (swet_open/new_orders.tsv: code, label, order)
    f = OPEN / "new_orders.tsv"
    if f.exists():
        for r in csv.DictReader(f.read_text().splitlines(), delimiter="\t"):
            add(r["code"], r["label"], [int(x) for x in r["order"].split()])
    return bank


BANK = load_bank()
ALL_ORDERS = [(code, lab, o) for code, lst in BANK.items() for lab, o in lst]
_lm = None


def lm():
    global _lm
    if _lm is None:
        _lm = LM()
    return _lm


COUNTER = re.compile(r"^00(\d{3})$")


def parse(path):
    """Return dict(opener, body, meta, notes). Lines 'L..:' carry fields; '#' comments;
    'meta: key=value' lines carry metadata. Tokens: 5 digits with ? for unknown digits;
    '......' or '-----' = lost field; other lengths are masked in full."""
    meta, toks = {}, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("meta:"):
            k, _, v = line[5:].strip().partition("=")
            meta[k.strip()] = v.strip()
            continue
        line = line.split("#", 1)[0]
        if ":" in line and re.match(r"^\s*L\d+", line):
            line = line.split(":", 1)[1]
        toks += line.split()
    phys = []
    for t in toks:
        t = t.strip(".,;")
        if not t:
            phys.append("?????")
            continue
        t = t.replace("x", "?").replace("X", "?")
        if re.fullmatch(r"[.\-_]+", t):
            phys.append("?????")
        elif re.fullmatch(r"[0-9?]{5}", t):
            phys.append(t)
        elif re.fullmatch(r"[0-9?]+", t):
            phys.append("?????")  # short or long field: masked in full
        # anything else (words, signatures) is ignored
    if not phys:
        return None
    opener, fields = phys[0], phys[1:]
    # 1. clear counters: 00vvv, v a multiple of 25, in increasing order, near the expected place
    cidx = {}
    last_v = 0
    for i, f in enumerate(fields):
        m = COUNTER.match(f)
        if m:
            v = int(m.group(1))
            if v % 25 == 0 and last_v < v <= 600 and abs(i - (v + v // 25 - 1)) <= 30:
                cidx[i] = v
                last_v = v
    # 2. garbled counters: where one counter value is skipped between two clear ones, a token
    #    about 26 fields after the earlier one that looks like a counter (00... or ...25/50/75/00)
    found = sorted(cidx.items())
    for (i1, v1), (i2, v2) in zip(found, found[1:]):
        for k in range(1, (v2 - v1) // 25):
            want = v1 + 25 * k
            exp_i = i1 + 26 * k
            best = None
            for j in range(max(i1 + 1, exp_i - 3), min(i2, exp_i + 4)):
                f = fields[j]
                if j in cidx:
                    continue
                if f.startswith("00") or f.endswith(f"{want % 100:02d}") and f[:3].count("0") >= 1:
                    if best is None or abs(j - exp_i) < abs(best - exp_i):
                        best = j
            if best is not None:
                cidx[best] = want
    # 3. split into blocks at the counters; pad short blocks with masked groups at their end
    body, counters, pads = [], [], []
    prev_v = 0
    block = []
    for i, f in enumerate(fields):
        if i in cidx:
            v = cidx[i]
            want = (v - 1) if prev_v == 0 else (v - prev_v)   # opener counts in the first 25
            if len(block) < want and want - len(block) <= 25:
                pads.append((v, want - len(block)))
                block += ["?????"] * (want - len(block))
            body += block
            block = []
            counters.append((i + 2, f))
            prev_v = v
            continue
        block.append(f)
    body += block
    raw = [f for i, f in enumerate(fields) if i not in cidx]
    if pads and len(body) >= 14:
        # keep the padding only if it brings the body closer to an indicated length
        import swet as _sw

        def dist(b):
            ind = _sw.indicators(b)
            Ls = [int(x) for x in (ind["c"], ind["e"], ind["b"]) if x.isdigit() and 100 <= int(x) <= 998]
            return min([abs(len(b) - expected_groups(L)[0]) for L in Ls] or [99])
        if dist(raw) < dist(body):
            body, pads = raw, []
    return dict(opener=opener, body=body, meta=meta, counters=counters, pads=pads, nphys=len(phys))


def num(s):
    return int(s) if s.isdigit() else None


def expected_groups(length):
    fill = (5 - length % 5) % 5
    return (length + fill + 10) // 5 + 2, fill


def decode(body, order, fill):
    pairs = swet.decode(body, order, fill)
    return "".join(p[1] for p in pairs), pairs


def score_text(text):
    s, n = lm().score(text)
    return s, n


def best_fit(body, fill, orders):
    out = []
    for code, lab, o in orders:
        payload = len(swet.stream(body)) - fill
        if payload < len(o) * 2:
            continue
        try:
            text, _ = decode(body, o, fill)
        except AssertionError:
            continue
        s, n = score_text(text)
        out.append((s, code, lab, o))
    out.sort(key=lambda x: -x[0])
    return out


def repair(body, length, fill, orders, max_delta=2):
    """If the body is off by up to max_delta groups, insert masked groups or delete groups
    (greedy, one at a time) to reach the expected size; choose by best order score."""
    exp, _ = expected_groups(length)
    delta = len(body) - exp
    edits = []
    cur = list(body)
    if delta == 0 or abs(delta) > max_delta:
        return cur, edits, delta
    for _ in range(abs(delta)):
        best = None
        n = len(cur)
        cands = []
        if delta < 0:
            for i in range(10, n - 1):  # insert before body index i (not in the indicators)
                cands.append(("I", i, cur[:i] + ["?????"] + cur[i:]))
        else:
            for i in range(10, n - 3):
                cands.append(("D", i, cur[:i] + cur[i + 1:]))
        for op, i, b in cands:
            if len(b) - exp != (delta + (1 if delta < 0 else -1)) and abs(len(b) - exp) >= abs(len(cur) - exp):
                continue
            r = best_fit(b, fill, orders)
            if r and (best is None or r[0][0] > best[0]):
                best = (r[0][0], op, i, b)
        if best is None:
            break
        _, op, i, cur = best
        edits.append(f"{op}{i + 1}")
    return cur, edits, delta


def analyse(path):
    p = parse(path)
    if p is None:
        return None
    body = p["body"]
    rec = dict(id=Path(path).stem, meta=p["meta"], opener=p["opener"], nbody=len(body),
               counters=p["counters"], unknown_digits=sum(f.count("?") for f in body))
    if len(body) < 14:
        rec["status"] = "too short"
        return rec
    ind = swet.indicators(body)
    rec["indicators"] = ind
    lens = [x for x in (num(ind["c"]), num(ind["e"])) if x]
    codes = [x for x in (ind["a"], ind["b"]) if "?" not in x]
    length = None
    if lens:
        # prefer the length that matches the body size
        length = min(lens, key=lambda L: abs(expected_groups(L)[0] - len(body)))
    if length is None or not (100 <= length <= 999):
        # fall back to the body size
        length = (len(body) - 2) * 5 - 10
        rec["length_from_body"] = True
    exp, fill = expected_groups(length)
    rec.update(length=length, fill=fill, expected_groups=exp, delta=len(body) - exp)
    # fill check: last group should end with `fill` zeros
    rec["fill_ok"] = fill == 0 or body[-1].endswith("0" * fill)
    # restrict to orders whose code matches, plus all orders for the ranking
    code_orders = [x for x in ALL_ORDERS if x[0] in codes]
    rec["codes"] = codes
    rec["code_in_bank"] = bool(code_orders)
    b2, edits, delta = repair(body, length, fill, ALL_ORDERS)
    rec["edits"] = edits
    stream_len = len(swet.stream(b2))
    if stream_len - fill != length:
        # cannot align: decode with the stream as is, fill from the body
        fill = max(0, min(4, stream_len - length)) if stream_len >= length else 0
    rec["payload"] = stream_len - fill
    ranked = best_fit(b2, fill, ALL_ORDERS)
    rec["ranking"] = [(round(s, 4), c, lab) for s, c, lab, _ in ranked[:6]]
    if ranked:
        s, c, lab, o = ranked[0]
        text, pairs = decode(b2, o, fill)
        rec.update(best_score=round(s, 4), best_code=c, best_label=lab, best_order=o, text=text)
    if code_orders:
        r2 = best_fit(b2, fill, code_orders)
        if r2:
            s, c, lab, o = r2[0]
            text, _ = decode(b2, o, fill)
            rec.update(code_score=round(s, 4), code_label=lab, code_order=o, code_text=text)
    return rec


def verdict(rec):
    s = rec.get("code_score", rec.get("best_score"))
    if s is None:
        return "no decode"
    if s > -2.6:
        return "reads"
    if s > -3.0:
        return "partial"
    return "no"


def main(argv):
    RES.mkdir(parents=True, exist_ok=True)
    files = sorted(TR.glob("*.txt")) if len(argv) < 2 else [Path(a) for a in argv[1:]]
    allrec = {}
    if (RES / "batch.json").exists() and len(argv) >= 2:
        allrec = json.loads((RES / "batch.json").read_text(encoding="utf-8"))
    for f in files:
        rec = analyse(f)
        if rec is None:
            continue
        rec["verdict"] = verdict(rec)
        allrec[rec["id"]] = rec
        txt = rec.get("code_text") or rec.get("text") or ""
        (RES / f"{rec['id']}.literal.txt").write_text(txt + "\n", encoding="utf-8")
        ind = rec.get("indicators", {})
        print(f"{rec['id']:>6} n={rec['nbody']:3d} exp={rec.get('expected_groups')} d={rec.get('delta')} "
              f"ind={ind.get('a')}/{ind.get('c')}|{ind.get('e')}/{ind.get('b')} fill={rec.get('fill')}"
              f"{'' if rec.get('fill_ok') else '!'} edits={rec.get('edits')} "
              f"code={rec.get('code_score')} best={rec.get('best_score')} {rec.get('best_label')} "
              f"-> {rec['verdict']}")
        print("        ", (txt[:110]))
    (RES / "batch.json").write_text(json.dumps(allrec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv)
