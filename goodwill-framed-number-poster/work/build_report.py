"""Build index.html from work/template.html and results/*.json.
Run from anywhere: /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from data import ROWS, BODY, BODY_LINES


def J(name):
    return json.load(open(os.path.join(ROOT, "results", name)))


st, fm, cz, cb, ot = J("stats.json"), J("finger_model.json"), J("controls_z.json"), J("checkerboard_scan.json"), J("other_tests.json")
T = {}
esc = html.escape


def fmt_p(p, N):
    return f"&lt; {1 / N:.0e}".replace("e-0", "e-") if p == 0 else f"{p:.3g}"


# ---- digit table ----
dc = st["digit_counts"]; n = st["n_body"]
cells = "".join(f"<td class='n'>{dc[d]}</td>" for d in "1234567890")
pct = "".join(f"<td class='n'>{100 * dc[d] / n:.1f}%</td>" for d in "1234567890")
T["T_DIGITS"] = ("<table><tr><th>digit</th>" + "".join(f"<th class='n'>{d}</th>" for d in "1234567890") + "</tr>"
                 f"<tr><td>count</td>{cells}</tr><tr><td>share</td>{pct}</tr></table>")
nr = st["numpad_rows"]
T["N_HOME"] = str(nr["home 4-5-6"]); T["N_TOP"] = str(nr["top 7-8-9"]); T["N_BOTTOM"] = str(nr["bottom 1-2-3"])
T["N_HOME_PCT"] = f"{100 * nr['home 4-5-6'] / n:.0f}"
T["N_5_PCT"] = f"{100 * dc['5'] / n:.0f}"

# ---- step-class table (finger model) ----
label = {
    "3-key sweep inward (654,321,987)": ("Three-key sweep towards the index finger: 6-5-4, 3-2-1, 9-8-7", "trigram"),
    "3-key sweep outward (456,123,789)": ("Three-key sweep the other way: 4-5-6, 1-2-3, 7-8-9", "trigram"),
    "same row": ("Step to another key in the same keypad row (finger roll)", "step"),
    "same row, inward (towards index)": ("&nbsp;&nbsp;of which towards the index finger (6→5, 2→1 …)", "step"),
    "same row, outward": ("&nbsp;&nbsp;of which away from it (4→5, 2→3 …)", "step"),
    "same column, 1 row": ("Same finger, one row up or down (5→8, 4→1 …)", "step"),
    "same column, 2 rows": ("Same finger, two rows (7↔1, 8↔2, 9↔3)", "step"),
    "row and column change": ("Change of row and finger at once (5→9, 8→1, 2→7 …)", "step"),
    "repeat": ("Same key twice", "step"),
}
rows = []
for k, (lab, kind) in label.items():
    v = fm["classes"][k]
    rows.append(f"<tr><td>{lab}</td><td class='n'>{v['obs']}</td><td class='n'>{v['shuffle_mean']}</td>"
                f"<td class='n'><b>{v['ratio']}×</b></td><td class='n'>{v['z']:+}</td></tr>")
ld = st["layout_discriminators"]["numrow_only_steps(3-4,6-7)"]
rows.append(f"<tr><td>Number-row neighbours that are <i>not</i> keypad neighbours (3↔4, 6↔7)</td><td class='n'>{ld['obs']}</td>"
            f"<td class='n'>{ld['shuffle_mean']}</td><td class='n'><b>{ld['obs'] / ld['shuffle_mean']:.2f}×</b></td><td class='n'>p = {ld['p_le']:.4f}</td></tr>")
T["T_CLASSES"] = ("<table><tr><th>What the typist's hand did</th><th class='n'>poster</th><th class='n'>chance*</th>"
                  "<th class='n'>ratio</th><th class='n'>z</th></tr>" + "".join(rows) + "</table>")
chart = []
for k in ["3-key sweep inward (654,321,987)", "3-key sweep outward (456,123,789)", "same row", "same column, 1 row",
          "repeat", "row and column change", "same column, 2 rows"]:
    v = fm["classes"][k]
    chart.append({"k": {"3-key sweep inward (654,321,987)": "3-key sweep 6-5-4 / 3-2-1 / 9-8-7",
                        "3-key sweep outward (456,123,789)": "3-key sweep 4-5-6 / 1-2-3 / 7-8-9",
                        "same row": "same-row step (roll)", "same column, 1 row": "same finger, 1 row",
                        "repeat": "same key twice", "row and column change": "row + finger change",
                        "same column, 2 rows": "same finger, 2 rows (7↔1 …)"}[k],
                  "obs": v["obs"], "exp": v["shuffle_mean"], "r": v["ratio"], "z": v["z"]})
chart.append({"k": "3↔4, 6↔7 (number-row only)", "obs": ld["obs"], "exp": ld["shuffle_mean"],
              "r": round(ld["obs"] / ld["shuffle_mean"], 2), "z": None})

sn = st["shuffle_null_numpad_within"]
T["N_ORTH"] = str(sn["orth"]["obs"]); T["N_ORTH_EXP"] = str(sn["orth"]["mean"]); T["N_ORTH_Z"] = str(sn["orth"]["z"])
cw = st["codewarrior0_check"]
T["N_CW"] = f"{cw['orth+same']}/{cw['of']}"
T["N_PAIRS"] = str(st["pairs_within_lines"])
ls = st["leftward_share"]
T["N_LEFT"] = f"{100 * ls['obs']:.0f}"; T["N_LEFT_P"] = f"{ls['p_ge']:.3f}"
T["N_SWEEP_IN"] = str(fm["classes"]["3-key sweep inward (654,321,987)"]["obs"])
T["N_SWEEP_IN_EXP"] = str(fm["classes"]["3-key sweep inward (654,321,987)"]["shuffle_mean"])
T["N_SWEEP_OUT"] = str(fm["classes"]["3-key sweep outward (456,123,789)"]["obs"])
T["N_DWELL"] = str(fm["row_dwell"]["mean"]); T["N_DWELL_EXP"] = str(fm["row_dwell"]["shuffle_mean_of_means"])

# ---- repeats ----
lr = st["longest_repeat"]
T["T_REPEATS"] = ("<table><tr><th>repeated string</th><th class='n'>length</th><th>positions in the body (0-based)</th></tr>" +
                  "".join(f"<tr><td class='mono'>{r[0]}</td><td class='n'>{len(r[0])}</td><td>{', '.join(map(str, r[1]))}</td></tr>"
                          for r in st["repeats_ge6"]) + "</table>")
T["N_LR_SHUF"] = str(lr["shuffle_mean"]); T["N_LR_MK"] = str(lr["markov1_mean"]); T["N_LR_MKP"] = f"{100 * lr['markov1_p_ge']:.1f}"

# ---- cipher controls (z) ----
def fz(x):
    return "0.0" if abs(x) < 0.05 else f"{x:+.1f}"


rows = []
for name, v in cz.items():
    if not isinstance(v, dict):
        continue
    rows.append(f"<tr><td>{esc(name)}</td><td class='n'>{fz(v['mean_z'])}</td><td class='n'>{fz(v['max_z'])}</td>"
                f"<td class='n'>{fz(v['sweep_mean_z'])}</td><td class='n'>{fz(v['sweep_max_z'])}</td>"
                f"<td class='n'>{int(v['share_ge_poster'] * 400)} / 400</td></tr>")
rows.append(f"<tr class='hl'><td><b>the poster</b></td><td class='n'><b>{cz['poster_z']:+.1f}</b></td><td></td>"
            f"<td class='n'><b>{cz['poster_sweep_z']:+.1f}</b></td><td></td><td></td></tr>")
T["T_CTRLZ"] = ("<table><tr><th>English (Sherlock Holmes + Pride and Prejudice), 303 digits, enciphered by …</th>"
                "<th class='n'>edge-neighbour z, mean</th><th class='n'>max</th><th class='n'>inward-sweep z, mean</th><th class='n'>max</th>"
                "<th class='n'>reach the poster's z</th></tr>" + "".join(rows) + "</table>")
T["N_POSTER_Z"] = f"{cz['poster_z']:.1f}"; T["N_POSTER_SWZ"] = f"{cz['poster_sweep_z']:.1f}"

# ---- checkerboard scan ----
ctrls = cb["controls"]; post = sorted(cb["poster"], key=lambda r: -r["best"])
worst = min(r["best"] for r in ctrls); best = post[0]["best"]
T["N_CB_N"] = str(len(post)); T["N_CB_BEST"] = f"{best:,.0f}"; T["N_CB_WORST_CTRL"] = f"{worst:,.0f}"
T["N_CB_CTRL_ACC"] = f"{100 * min(r['acc_best'] for r in ctrls):.0f}"
T["N_CB_NCTRL"] = str(len(ctrls))
T["T_CB"] = ("<table><tr><th>poster, row digits</th><th>order</th><th class='n'>code units</th><th class='n'>distinct</th><th class='n'>best score</th></tr>" +
             "".join(f"<tr><td class='mono'>{r['R']}</td><td>{'suffix' if r['suffix'] else 'prefix'}</td><td class='n'>{r['units']}</td>"
                     f"<td class='n'>{r['symbols']}</td><td class='n'>{r['best']:,.0f}</td></tr>" for r in post[:8]) + "</table>")
T["T_CBCTRL"] = ("<table><tr><th>control, row digits</th><th>order</th><th class='n'>units</th><th class='n'>distinct</th><th class='n'>score</th><th class='n'>letters right</th></tr>" +
                 "".join(f"<tr><td class='mono'>{r['R']}</td><td>{'suffix' if r['suffix'] else 'prefix'}</td><td class='n'>{r['units']}</td>"
                         f"<td class='n'>{r['symbols']}</td><td class='n'>{r['best']:,.0f}</td><td class='n'>{100 * r['acc_best']:.0f}%</td></tr>"
                         for r in sorted(ctrls, key=lambda r: r['best'])[:8]) + "</table>")
hist_p = [r["best"] for r in post]; hist_c = [r["best"] for r in ctrls]

# ---- other tests ----
a = ot["A_a1z26"]; t9 = ot["B_t9"]; big = ot["C_big_integer"]; cs = ot["D_constants_first_200k_digits"]
ctrl_sc = [c["score_per_5gram"] for c in a["controls"]]
T["N_A1_CTRL"] = f"{min(ctrl_sc):.0f}–{max(ctrl_sc):.0f}"; T["N_A1_POSTER"] = f"{a['poster_score_per_5gram']:.0f}"
T["N_A1_SHUF"] = f"{min(a['shuffled_poster']):.0f}–{max(a['shuffled_poster']):.0f}"
T["N_T9"] = f"{t9['segments_that_are_one_word']} of {t9['segments']}"; T["N_T9_SH"] = str(t9["shuffle_mean_one_word"])
T["N_T9_P"] = f"{t9['p_coverable_ge']:.2f}"
mt = ot["B_multitap_letter_counts"]
T["N_MT"] = ", ".join(f"{k} {v}" for k, v in list(mt.items())[:6])
bigrows = []
for k in ("all 11 rows", "8 non-nine rows", "body (countdown column removed)"):
    v = big[k]
    bigrows.append(f"<tr><td>{k}</td><td class='n'>{v['digits']}</td><td>{'yes' if v['probable_prime'] else 'no'}"
                   f"{(' (divisible by ' + ', '.join(map(str, v['small_factors'])) + ')') if v['small_factors'] else ''}</td>"
                   f"<td class='n'>{100 * v['bytes_printable_share']:.0f}%</td><td class='n'>{v['base26_5gram_mean']}</td><td class='n'>{v['base27_5gram_mean']}</td></tr>")
T["T_BIG"] = ("<table><tr><th>number read as one integer</th><th class='n'>digits</th><th>prime?</th><th class='n'>bytes printable</th>"
              "<th class='n'>base-26 letters, 5-gram mean</th><th class='n'>base-27</th></tr>" + "".join(bigrows) +
              f"<tr><td colspan='6' class='small muted'>Reference 5-gram means: English text {big['english_5gram_mean_reference']}, random letters {big['random_letters_5gram_mean_reference']}. Random bytes are 37% printable.</td></tr></table>")
T["N_CONST"] = "; ".join(f"{k} {v['longest_shared_with_body']} (shuffled {v['longest_shared_with_shuffled_body']})" for k, v in cs.items())
pl = fm["pen_lift_groups"]
T["N_PEN_GROUPS"] = str(pl["count"]); T["N_PEN_LONG"] = f"{100 * pl['share_of_digits_in_groups_longer_than_10']:.0f}"
T["N_PEN_TOP"] = ", ".join(map(str, sorted(pl["lengths"], reverse=True)[:6]))

# ---- data for the page's scripts ----
data = {"rows": ROWS, "lines": BODY_LINES, "trans": st["bigram_matrix"], "chart": chart,
        "cbPoster": hist_p, "cbCtrl": hist_c, "counts": dc}
T["DATA"] = json.dumps(data, separators=(",", ":"))

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
for k in sorted(T, key=len, reverse=True):
    tpl = tpl.replace("%%" + k + "%%", T[k])
assert "%%" not in tpl, tpl[tpl.index("%%") - 80: tpl.index("%%") + 80]
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(tpl)
print("wrote index.html", len(tpl))
