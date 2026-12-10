"""Build index.html (from work/template.html + work/results.json) and wordlist.js.

Run after analyze.py:   python3 -I work/build_report.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analyze as A  # noqa: E402  (word list only)

R = json.load(open(os.path.join(HERE, "results.json")))
o, sh, en, un = R["observed"], R["shuffle_null"], R["english"], R["uniform"]

def f2(v):
    return "%.2f" % v

def pct(v):
    return "%.0f" % (100 * v)

def fp(p):
    return "< 0.001" if p < 0.001 else "%.3f" % p

digits = dict(R["digits"])
digmap = ", ".join("%s&nbsp;=&nbsp;<i>%s</i>" % (d, R["digit_bases"][d]) for d in sorted(digits))
caps = "".join(c for c in R["message"] if c.isupper())
best = min(R["battery"], key=lambda r: r["control_p"])
simz = max(abs(v) for v in R["simulator"]["z_observed"].values())

vals = {
    "__MD__": f2(o["mean_dist"]),
    "__MDEN__": f2(en["mean_dist"]),
    "__MDSH__": f2(sh["mean_dist"]["mean"]),
    "__MDSHSD__": f2(sh["mean_dist"]["sd"]),
    "__MDP__": fp(sh["mean_dist"]["p"]),
    "__MDUNI__": f2(un["mean_dist"]),
    "__MDENZ__": f2(R["english_null_mean_dist"]["z"]),
    "__DBL__": str(o["doubles"]),
    "__DBLSH__": "%.1f" % sh["doubles"]["mean"],
    "__DBLEN__": "%.1f" % R["english_null_doubles"]["mean"],
    "__CEN__": f2(o["centrality"]),
    "__CENEN__": f2(en["centrality"]),
    "__CENZ__": f2(R["centrality_null_english"]["z"]),
    "__ROW2__": pct(o["row_share"][2]),
    "__ROW2EN__": pct(en["row_share"][2]),
    "__NDIG__": str(sum(digits.values())),
    "__SW__": str(R["digit_letter_switches"]),
    "__WORDS__": ", ".join(o["words"]),
    "__WORDSEQ__": R["word_sequence"],
    "__NPAIRS__": str(o["pairs"]),
    "__NSH__": "{:,}".format(sh["n"]),
    "__ALT__": pct(o["alternation"]),
    "__ALTSH__": pct(sh["alternation"]["mean"]),
    "__ALTEN__": pct(en["alternation"]),
    "__DIGMAP__": digmap,
    "__CAPS__": caps,
    "__NBAT__": str(len(R["battery_tokens"])),
    "__BATTOK__": " ".join(R["battery_tokens"]),
    "__BATP__": "%.2f" % best["control_p"],
    "__IC__": "%.3f" % R["ic_keys"],
    "__SIMZ__": "%.1f" % simz,
}

html = open(os.path.join(HERE, "template.html")).read()
for k, v in vals.items():
    html = html.replace(k, v)
data = {k: R[k] for k in ("message", "observed", "shuffle_null", "english", "english_null_mean_dist",
                          "english_null_doubles", "uniform", "centrality_null_english",
                          "centrality_null_uniform", "key_heat_junk", "digits", "battery",
                          "battery_tokens", "ic_keys")}
data["simulator"] = {k: R["simulator"][k] for k in ("params", "mean", "sd", "z_observed")}
html = html.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
import re
left = re.findall(r"__[A-Z0-9]+__", html)
assert not left, left
open(os.path.join(ROOT, "index.html"), "w").write(html)

# word list for the analyzer: common words (top 20k by frequency that are in web2)
words = sorted(A.COMMON, key=lambda w: A.FREQ.get(w, 10**9))
open(os.path.join(ROOT, "wordlist.js"), "w").write(
    "// %d common English words: web2 dictionary words among the 20,000 most frequent (Norvig count_1w)\n"
    "window.WORDS = %s;\n" % (len(words), json.dumps(words, separators=(",", ":"))))
print("index.html", len(html), "bytes; wordlist.js", len(words), "words; max |z| vs simulator %.2f" % simz)
