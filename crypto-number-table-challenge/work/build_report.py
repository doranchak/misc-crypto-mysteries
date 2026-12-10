"""Build ../index.html from template.html plus the transcription and the results files.
usage: python build_report.py
"""
import sys, os, json, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import (TABLE, CIPHER, CIPHER_LINES, NARGA, VARIED_ROW_LABELS, VARIED_COL_LABELS, decrypt)

R = os.path.join(HERE, "..", "results")
blind = json.load(open(os.path.join(R, "blind_result.json")))
narga = json.load(open(os.path.join(R, "narga_key_recovery.json")))
controls = json.load(open(os.path.join(R, "blind_controls.json")))
cmeta = json.load(open(os.path.join(R, "controls", "controls.json")))
rk, ck = blind["rowkey"], blind["colkey"]
assert len(narga) == 1 and (narga[0]["rowkey"], narga[0]["colkey"]) == (rk, ck)
cells = decrypt(CIPHER, rk, ck)
plain = "".join(cells)

SPACED = ("START AT THE RESTAURANT NEAR A81 NORTH OF SPRINGFIELD ON ROAD AT 31 FOLLOW THE FOOTPATH "
          "SOUTH THROUGH THE FORREST AFTER ABOUT 1 KILOMETER TAKE A RIGHT AND WALK ALONG THE WALL "
          "AFTER 2OO METERS YOU WILL REACH A PLAYGROUND IN THE CENTER OF WEHICH IS A SMALL HAT IN "
          "THE REAR WALL OF THE HAT BEHIND THE BENCH YOU WILL FIND A BOX CONTAINING FURTHER "
          "INSTRUCTIONS")
assert SPACED.replace(" ", "") == plain

# token index -> does a word end exactly where this cell ends?
ends, pos = set(), 0
for w in SPACED.split():
    pos += len(w); ends.add(pos)
word_end, slip_tokens, pos = [], [], 0
for k, c in enumerate(cells):
    pos += len(c); word_end.append(pos in ends)
# slips: WE in WEHICH, and the two O cells of 2OO
p_we = SPACED.replace(" ", "").index("WEHICH")
p_2oo = SPACED.replace(" ", "").index("2OO")
pos = 0
for k, c in enumerate(cells):
    if pos == p_we and c == "WE":
        slip_tokens.append(k)
    if pos in (p_2oo + 1, p_2oo + 2) and c == "O":
        slip_tokens.append(k)
    pos += len(c)
assert len(slip_tokens) == 3, slip_tokens

# convergence: first move with all 20 labels right, per restart
step = 500
firsts = [next((p[0] for p in v if p[2] + p[3] == 20), None) for v in blind["trace"].values()]
assert None not in firsts
trace_max = max(p[0] for v in blind["trace"].values() for p in v)

# free-placement summary
free_rows = [l.split() for l in open(os.path.join(R, "free_placement.txt")) if l.strip() and not l.startswith("#")]
toks = [int(r[-2]) for r in free_rows]
free = {"runs": len(free_rows), "best": max(float(r[0]) for r in free_rows), "truth": blind["score"],
        "maxTok": max(toks), "medTok": int(statistics.median(toks))}

short = json.load(open(os.path.join(R, "short_runs.json")))

data = {
    "table": TABLE, "cipher": CIPHER, "lines": CIPHER_LINES, "rowkey": rk, "colkey": ck,
    "exRow": VARIED_ROW_LABELS, "exCol": VARIED_COL_LABELS,
    "cells": cells, "plain": plain, "spaced": SPACED, "slips": ["FORREST", "2OO", "WEHICH", "HAT"],
    "slipTokens": slip_tokens, "wordEnd": word_end,
    "narga": {"solutions": len(narga), "rowkey": narga[0]["rowkey"], "colkey": narga[0]["colkey"]},
    "blind": blind, "controls": controls, "controlsMeta": cmeta, "free": free,
    "traceMax": trace_max, "traceStep": step,
    "firstFull": {"min": min(firsts), "max": max(firsts), "median": int(statistics.median(firsts))},
    "short": short,
}
html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = html.replace("/*__DATA__*/", json.dumps(data, separators=(",", ":")))
open(os.path.join(HERE, "..", "index.html"), "w", encoding="utf-8").write(html)
print("wrote index.html", len(html), "bytes; slips at tokens", slip_tokens)
