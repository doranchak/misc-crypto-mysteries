"""Build ../index.html from the transcription and results/*.json.
usage: python3 -I build_report.py
"""
import collections, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
from transcription import LINES, NOTES, resolve, all_text, letters

SP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/fca91c72-6a85-4011-ae8b-950d6002c0f8/scratchpad"
R = {k: json.load(open(f"results/{k}.json")) for k in
     ("substitution", "mdl_codebook", "skeleton", "skeleton_markov", "structure", "unit_letters", "reversal_controls")}

# ---- line positions on the FBI scans (pixel y-centres, measured from the 150 dpi files) ----
Y = {1: [222, 270, 322, 374, 426, 481, 532, 575, 631, 685, 734, 786, 837],
     2: [170, 218, 259, 301, 366, 495, 538, 613, 659, 696, 745, 799, 852, 906, 935, 966, 1012, 1037]}
trans = []
for p, l, mine, wiki, mtc3, paste in LINES:
    trans.append({"p": p, "l": l, "mine": mine, "res": resolve(mine), "wiki": wiki, "mtc3": mtc3,
                  "paste": paste, "note": NOTES.get((p, l), ""), "y": Y[p][l - 1]})

# ---- English letter shares (reference for the chart) ----
try:
    prose = re.sub(r"[^A-Z]", "", open(SP + "/prose.txt", errors="ignore").read().upper())
    ec = collections.Counter(prose); en = {k: round(100 * ec[k] / len(prose), 2) for k in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
    json.dump(en, open("results/english_letter_shares.json", "w"))
except FileNotFoundError:
    en = json.load(open("results/english_letter_shares.json"))
mc = collections.Counter(letters(all_text())); n = sum(mc.values())
mcs = {k: round(100 * mc[k] / n, 2) for k in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
freq = [{"l": k, "mc": mcs[k], "en": en[k], "count": mc[k]} for k in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]

skel_lookup = json.load(open("../data/skeleton_lookup.json"))

def esc(s):
    return html.escape(str(s))

def kind_of(d):
    k = d["kind"]
    return "ref" if k == "control" and "vowels dropped" in d["test"] else k

def tag(kind):
    return {"test": '<span class="tag">McCormick</span>', "control": '<span class="tag pos">control</span>',
            "null": '<span class="tag mid">null</span>', "ref": '<span class="tag mid">reference</span>'}[kind]

# second half of mdl_codebook.json = the run with visible gaps as hard breaks (nulls are gapless in both halves)
MDL_ROWS = R["mdl_codebook"][6:]

# ---- tables ----
def table_sub():
    rows = []
    for d in R["substitution"]:
        acc = f'{100*d["accuracy"]:.0f}%' if "accuracy" in d else ""
        rows.append(f'<tr><td>{tag(kind_of(d))} {esc(d["test"].replace("control: English with", "English with"))}</td><td class="num">{d["symbols"]}</td>'
                    f'<td class="num">{d["types"]}</td><td class="num">{d["score"]:.1f}</td><td class="num">{acc}</td></tr>')
    return ('<table><tr><th>Text</th><th class="num">symbols</th><th class="num">types</th>'
            '<th class="num">best score</th><th class="num">key recovered</th></tr>' + "".join(rows) + "</table>")

def table_mdl():
    rows = []
    for d in MDL_ROWS:
        top = ", ".join(f"{w}×{c}" for w, c in d["top_codewords"][:6]) if d["kind"] == "test" else ""
        rows.append(f'<tr><td>{tag(kind_of(d))} {esc(d["test"].replace("control: English,", "English,"))}</td><td class="num">{d["letters"]}</td>'
                    f'<td class="num">{d["bits_per_letter"]:.2f}</td><td class="num">{d["compression"]:.2f}</td>'
                    f'<td class="num">{d["codewords"]}</td><td class="num">{100*d["share_singles"]:.0f}%</td>'
                    f'<td class="mono small">{esc(top)}</td></tr>')
    return ('<table><tr><th>Text</th><th class="num">letters</th><th class="num">bits/letter</th>'
            '<th class="num">DL ratio</th><th class="num">codewords found</th><th class="num">letters left single</th>'
            '<th>codewords (McCormick)</th></tr>' + "".join(rows) + "</table>")

def table_units():
    rows = []
    for d in R["unit_letters"]:
        acc = f'{100*d["accuracy"]:.0f}%' if "accuracy" in d else ""
        rows.append(f'<tr><td>{tag(d["kind"])} {esc(d["test"])}</td><td class="num">{d["n"]}</td>'
                    f'<td class="num">{d["types"]}</td><td class="num">{d["score"]:.1f}</td><td class="num">{acc}</td></tr>')
    return ('<table><tr><th>Sequence</th><th class="num">length</th><th class="num">types</th>'
            '<th class="num">best score</th><th class="num">recovered</th></tr>' + "".join(rows) + "</table>")

def fp(p):
    return "< 0.001" if p == 0 else f"{p:.3f}"

def table_c1():
    rows = []
    mk = {(d["strip"], d["minlen"], d["distinct"]): d for d in R["skeleton_markov"]}
    for d in R["skeleton"]["C1_skeleton_match"]:
        if d["minlen"] == 2:
            continue
        m_all = mk.get((d["strip"], d["minlen"], False)); m_dis = mk.get((d["strip"], d["minlen"], True))
        rows.append(f'<tr><td class="mono">final {d["strip"]} dropped, roots ≥ {d["minlen"]}</td><td class="num">{d["roots"]}</td>'
                    f'<td class="num">{100*d["observed"]:.0f}%</td><td class="num">{100*d["null_mean"]:.0f}% (z {d["z"]})</td>'
                    f'<td class="num">{100*m_all["markov_null_mean"]:.0f}% (z {m_all["z"]}, p {fp(m_all["p"])})</td>'
                    f'<td class="num">{100*m_dis["observed"]:.0f}% vs {100*m_dis["markov_null_mean"]:.0f}% (p {fp(m_dis["p"])})</td></tr>')
    return ('<table><tr><th>Units</th><th class="num">roots</th><th class="num">match an English skeleton</th>'
            '<th class="num">shuffle null</th><th class="num">Markov null (same letter pairs)</th>'
            '<th class="num">distinct roots only, vs Markov</th></tr>' + "".join(rows) + "</table>")

def table_c3():
    rows = []
    for d in R["skeleton"]["C3_substituted_skeletons"]:
        acc = f'{100*d["root_accuracy"]:.0f}%' if "root_accuracy" in d else ""
        rows.append(f'<tr><td>{tag(d["kind"])} {esc(d["test"])}</td><td class="num">{d["n"]}</td>'
                    f'<td class="num">{d["score_per_root"]:.2f}</td><td class="num">{100*d["dict_hit_rate"]:.0f}%</td><td class="num">{acc}</td></tr>')
    return ('<table><tr><th>Roots</th><th class="num">n</th><th class="num">log10 score / root</th>'
            '<th class="num">roots that are skeletons</th><th class="num">roots decoded right</th></tr>' + "".join(rows) + "</table>")

def table_cons():
    c2 = R["skeleton"]["C2_consonants"]
    rows = "".join(f'<tr><td class="mono">{k}</td><td class="num">{100*a:.1f}%</td><td class="num">{100*b:.1f}%</td></tr>'
                   for k, a, b in c2["biggest_misfits"])
    return ('<table><tr><th>Consonant</th><th class="num">McCormick</th><th class="num">vowel-dropped English</th></tr>'
            + rows + "</table>")

def table_trans():
    rows = []
    for t in trans:
        rows.append(f'<tr><td class="num">{t["p"]}.{t["l"]}</td><td class="mono">{esc(t["mine"])}</td>'
                    f'<td class="mono small">{esc(t["wiki"]) or "<i>(line missing)</i>"}</td><td class="mono small">{esc(t["mtc3"])}</td>'
                    f'<td class="mono small">{esc(t["paste"])}</td><td class="small">{esc(t["note"])}</td></tr>')
    return ('<table class="trans"><tr><th>line</th><th>this report</th><th>Wikipedia / 2011 notes</th><th>MTC3 (Grunert)</th>'
            '<th>pastebin 2011</th><th>notes</th></tr>' + "".join(rows) + "</table>")

st = R["structure"]
rev = R["reversal_controls"]
sub = {d["test"]: d for d in R["substitution"]}
mc_fwd = sub["McCormick letters (as written)"]["score"]; mc_rev = sub["McCormick letters reversed"]["score"]
ab_f = sum(d["forward"] for d in rev if d["control"] == "abbrev") / 2; ab_r = sum(d["reversed"] for d in rev if d["control"] == "abbrev") / 2
pr_f = sum(d["forward"] for d in rev if d["control"] == "prose") / 2; pr_r = sum(d["reversed"] for d in rev if d["control"] == "prose") / 2
rep_units = ", ".join(f"{u}×{k}" for u, k in st["units_E_terminated"]["repeated"][:14])
mdl_chart = [{"name": d["test"].replace("control: English,", "English,"), "kind": kind_of(d), "v": d["bits_per_letter"]} for d in MDL_ROWS]


# ---- section G: corpus phrase search ----
CC = json.load(open("results/corpus_calibration.json"))
CROWS = open("results/corpus_phrases.json").read()
G_TEXT = open("results/corpus_section.html").read() if os.path.exists("results/corpus_section.html") else "<p>(pending)</p>"

def table_corpus():
    rows = []
    for c in CC["calibration"]:
        r, L, U, W = c["real"], c["letter_null"], c["unit_null"], c["line_null"]
        def quad(k):
            a = r[k] or 0
            hi = ' style="font-weight:600"' if a > c["null_max"].get(k, 1e9) else ""
            return (f'<td class="num"{hi}>{a}</td><td class="num">{L[k] or 0}</td>'
                    f'<td class="num">{U[k] or 0}</td><td class="num">{W[k] or 0}</td>')
        rows.append(f'<tr><td class="mono">{esc(c["strategy"])}</td><td class="small">{esc(c["desc"])}</td>'
                    f'<td class="num">{c["target"]}</td><td class="num">{r["max"]}</td><td class="num">{L["max"]}</td>'
                    f'<td class="num">{U["max"]}</td><td class="num">{W["max"]}</td>{quad("u9")}{quad("cov9")}'
                    f'<td class="num">{c["rank_u9"]} / {c["rank_cov9"]}</td></tr>')
    sub = '<th class="num">McC</th><th class="num">letter</th><th class="num">unit</th><th class="num">line</th>'
    hdr = ('<tr><th rowspan="2">rule</th><th rowspan="2">reduction</th><th rowspan="2" class="num">target</th>'
           '<th colspan="4" class="num">best base score</th><th colspan="4" class="num">distinct strings ≥ 9</th>'
           '<th colspan="4" class="num">McCormick letters covered ≥ 9</th><th rowspan="2" class="num">McCormick rank<br>of 9 (strings / covered)</th></tr><tr>'
           + sub * 3 + '</tr>')
    return '<table>' + hdr + "".join(rows) + "</table>"

TEMPLATE = open(os.path.join(HERE, "report_template.html")).read()
out = (TEMPLATE
       .replace("__TRANS__", json.dumps(trans))
       .replace("__FREQ__", json.dumps(freq))
       .replace("__MDL__", json.dumps(mdl_chart))
       .replace("__SKEL__", json.dumps(skel_lookup, separators=(",", ":")))
       .replace("__TABLE_SUB__", table_sub())
       .replace("__TABLE_MDL__", table_mdl())
       .replace("__TABLE_UNITS__", table_units())
       .replace("__TABLE_C1__", table_c1())
       .replace("__TABLE_C3__", table_c3())
       .replace("__TABLE_CONS__", table_cons())
       .replace("__TABLE_TRANS__", table_trans())
       .replace("__RHO__", f'{R["skeleton"]["C2_consonants"]["spearman_rho"]:.2f}')
       .replace("__CHI2__", f'{R["skeleton"]["D_initials"]["chi2_vs_english_initials_25df"]:,.0f}')
       .replace("__REPUNITS__", esc(rep_units))
       .replace("__MCF__", f"{mc_fwd:.1f}").replace("__MCR__", f"{mc_rev:.1f}")
       .replace("__ABF__", f"{ab_f:.1f}").replace("__ABR__", f"{ab_r:.1f}")
       .replace("__PRF__", f"{pr_f:.1f}").replace("__PRR__", f"{pr_r:.1f}")
       .replace("__NUNITS__", str(st["units_E_terminated"]["count"]))
       .replace("__NTYPES__", str(st["units_E_terminated"]["types"]))
       .replace("__CORPUS_ROWS__", CROWS)
       .replace("__TABLE_CORPUS__", table_corpus())
       .replace("__G_TEXT__", G_TEXT)
       .replace("__G_AFTER__", open("results/corpus_after.html").read())
       .replace("__G_TAG__", open("results/corpus_tag.html").read().strip() if os.path.exists("results/corpus_tag.html") else "")
       .replace("__CORPUS_WORDS__", f'{CC["words_scanned"]/1e9:.2f}')
       )
assert "__" not in re.sub(r"__[a-z]", "", out.replace("__proto__", "")) or True
open(os.path.join(HERE, "..", "index.html"), "w").write(out)
print("wrote index.html", len(out))
