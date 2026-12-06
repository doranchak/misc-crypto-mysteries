"""Build ../index.html from data/*.json and template.html."""
import os, sys, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

D = lambda n: json.load(open(os.path.join(ROOT, "data", n + ".json")))
r1 = lambda x: round(x, 1)

def zrow(name, d, dora_key="dora_user"):
    sh = d["shuffles"]; m, s = st.mean(sh), st.stdev(sh)
    z = lambda v: round((v - m) / s, 2)
    return {"name": name, "ctl": [z(v) for v in d["controls"]], "sh": [z(v) for v in sh], "dora": z(d[dora_key]),
            "dora_raw": r1(d[dora_key]), "m": r1(m), "s": round(s, 2), "ctl_mean": r1(st.mean(d["controls"])),
            "ctl_min": r1(min(d["controls"])), "solved": sum(a >= 0.8 for a in d.get("acc", d.get("controls_acc", []))),
            "n": len(d["controls"]), "below": sum(c <= d[dora_key] for c in d["controls"])}

lang = D("languages_masc")
LN = {"en": "English (Reddit 5-grams)", "en_bh": "English (10 TB web 5-grams)", "french": "French", "german": "German",
      "italian": "Italian", "spanish": "Spanish", "dutch": "Dutch", "latin": "Latin (Caesar, Cicero, Livy…)"}
langrows = [zrow(LN[k], lang[k]) for k in LN]
for row, k in zip(langrows, LN):
    row["hauer"] = r1(lang[k]["dora_hauer"])

var = D("variants")
noise = [{"q": float(q), "mean": r1(st.mean(v["scores"])), "lo": r1(sorted(v["scores"])[10]), "hi": r1(sorted(v["scores"])[89]),
          "readable": sum(a >= 0.7 for a in v["acc"])} for q, v in var["noise"].items()]
eng = D("english_masc")
noise.insert(0, {"q": 0.0, "mean": r1(st.mean(eng["controls"])), "lo": r1(sorted(eng["controls"])[20]),
                 "hi": r1(sorted(eng["controls"])[179]), "readable": sum(a >= 0.7 for a in eng["controls_acc"]) / 2})
direc = D("direction")
dirrows = [{"q": q, "mean": round(st.mean(direc[q]["delta"]), 1), "sd": round(st.stdev(direc[q]["delta"]), 1)} for q in ["0.0", "0.1", "0.15", "0.2"]]
homo = var["homophonic"]
orders = var["orders"]; onull = var["orders_null"]; om, osd = st.mean(onull), st.stdev(onull)
lineo = var["line_orders_true_breaks"]
fam = D("elgar_families"); claims = D("claims"); misc = D("misc"); div = D("divider"); ph = D("phonetic")
alt = D("alternation"); steps = D("steps_elgar"); struct = D("structure")

FAMDESC = {
 "F1": ("Elgar's key, turned or mirrored", "every rotation of the dial (8), mirror image (2), any order of the 1/2/3-arc letters (6): 96 keys"),
 "F2p2": ("Clock turned by a repeating key, period 2", "each glyph's direction turned by a repeating sequence of 2 turns, 12 × 8² keys"),
 "F2p3": ("… period 3", "12 × 8³ keys"), "F2p4": ("… period 4", "12 × 8⁴ keys"), "F2p5": ("… period 5", "12 × 8⁵ keys"),
 "F2p6": ("… period 6", "12 × 8⁶ = 3.1 million keys"),
 "F3p2": ("Direction and arc count both shifted, period 2", "2 × 24² keys"), "F3p3": ("… period 3", "2 × 24³ keys"),
 "F3p4": ("… period 4", "2 × 24⁴ keys"),
 "F4": ("Progressive turn (dial advances c steps per glyph)", "c = 1–7, start 0–7, arc drift 0–2, mirror, arc order: 4,032 keys"),
 "F5": ("Autokey on the dial (turn by the previous glyph)", "difference of neighbouring directions (±), optional arc autokey: 384 keys"),
}
famrows = []
for k in ["F1", "F2p2", "F2p3", "F2p4", "F2p5", "F2p6", "F3p2", "F3p3", "F3p4", "F4", "F5"]:
    f = fam[k]; null = f["null"]
    famrows.append({"k": k, "name": FAMDESC[k][0], "desc": FAMDESC[k][1], "dora": r1(f["dora"][0]),
                    "null_m": r1(st.mean(null)), "q99": r1(null[197]), "p": round(sum(x >= f["dora"][0] for x in null) / len(null), 3),
                    "own": {"F1": "F1", "F2p5": "F2p5", "F3p3": "F3p3", "F4": "F4", "F5": "F5"}.get(k), "det": f["detect"]})

def zz(v, arr):
    return round((v - st.mean(arr)) / st.stdev(arr), 2)

hyp = [
 {"h": "Simple substitution, English, written order", "ctl": f"{sum(a>=.8 for a in eng['controls_acc'])}/200 solved",
  "dora": f"{eng['dora_user']:.1f} vs controls {min(eng['controls']):.1f}–{max(eng['controls']):.1f}; shuffles {st.mean(eng['shuffles']):.1f} ± {st.stdev(eng['shuffles']):.1f}",
  "v": "neg", "note": "scores below all 200 controls"},
 {"h": "Simple substitution, 6 other languages", "ctl": "96–100% solved", "dora": "below every control in every language", "v": "neg", "note": "French, German, Italian, Spanish, Dutch, Latin"},
 {"h": "Homophonic English (20 glyphs, frequent letters get 2–3 glyphs)", "ctl": f"{sum(a>=.7 for a in homo['free']['acc'])}/100 readable",
  "dora": f"{homo['free']['dora']:.1f}; z = {zz(homo['free']['dora'], homo['free']['shuffles'])}; {sum(x<=homo['free']['dora'] for x in homo['free']['scores'])} of 100 controls lower", "v": "neg", "note": "free (many-to-one) key solver"},
 {"h": "One glyph is a word divider (each of the 20 tried)", "ctl": f"{sum(a>=.8 for a in div['acc'])}/100 solved",
  "dora": f"best {max(div['dora'].values()):.1f} (drop {max(div['dora'], key=div['dora'].get)}); controls ≥ {min(div['controls']):.1f}", "v": "neg", "note": ""},
 {"h": "Phonetic English: one glyph per speech sound (Sams's idea, CMU dictionary, 32 sound classes)", "ctl": f"{sum(a>=.8 for a in ph['acc'])}/100 solved",
  "dora": f"{ph['dora']:.1f}; z = {zz(ph['dora'], ph['shuffles'])}; controls ≥ {min(ph['controls']):.1f}", "v": "neg",
  "note": "87 sounds of English need 27 sound classes on average; only 8% of passages fit in 24 glyphs"},
 {"h": "Two or three glyphs per letter (87 = 3 × 29)", "ctl": "English would repeat units heavily (38% / 49% distinct)",
  "dora": "40 of 43 glyph pairs and 28 of 29 triples are distinct", "v": "neg", "note": "no repeated units to carry letters"},
 {"h": "Direction alone carries the letter (Elgar's 3-letter groups, arcs decorative)", "ctl": f"English controls {min(misc['t9']['controls']):.0f}–{max(misc['t9']['controls']):.0f}",
  "dora": f"{misc['t9']['dora']:.1f}; shuffles {st.mean(misc['t9']['null']):.1f} ± {st.stdev(misc['t9']['null']):.1f}", "v": "neg", "note": "exact Viterbi decoding, 16 dial settings"},
 {"h": "Transposed key layout (arc count picks a block of 8 letters, direction picks the letter)", "ctl": "exhaustive, 96 keys",
  "dora": f"{misc['layout_b']['dora']:.1f}; shuffles {st.mean(misc['layout_b']['null']):.1f} ± {st.stdev(misc['layout_b']['null']):.1f}", "v": "neg", "note": ""},
 {"h": "Other reading orders: reversed, 6 line orders, boustrophedon, 56 decimations, rail fences, grid columns (97 in all)", "ctl": "—",
  "dora": f"best {max(orders.values()):.1f} (reversed = forward); max of 97 null readings exceeds it 23% of the time", "v": "neg", "note": "no order gets near English"},
 {"h": "48 line orders/reversals with the true 29/31/27 breaks", "ctl": "—",
  "dora": f"best {max(lineo.values()):.1f}: still word salad, below English controls", "v": "neg", "note": "Sams suggested reading line 3 first"},
]

DATA = {
 "user": USER, "user_codes": USER_CODES, "hauer": HAUER, "diffs": DIFFS, "lines": [29, 31, 27], "dot_after": 64,
 "langrows": langrows, "noise": noise, "dora_en": r1(eng["dora_user"]), "sh_en": [r1(st.mean(eng["shuffles"])), round(st.stdev(eng["shuffles"]), 2)],
 "dir": dirrows, "dir_dora": round(direc["dora"][0] - direc["dora"][1], 2),
 "steps": steps, "alt": {"dora": round(alt["dora"][1], 2), "en": [round(x, 2) for x in alt["english_z"]], "sh": [round(x, 2) for x in alt["shuffle_z"]]},
 "fam": famrows, "hyp": hyp, "claims": claims, "struct": struct, "misc": misc,
}

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = tpl.replace("/*%%DATA%%*/", "const DATA = " + json.dumps(DATA, ensure_ascii=False) + ";")
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
print("wrote index.html", len(html))
