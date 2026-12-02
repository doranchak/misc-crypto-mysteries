"""Assemble ../index.html from the templates, results.json, decoder_tests.json and the reading.

Run: /opt/homebrew/bin/python3.11 analyze.py && /opt/homebrew/bin/python3.11 decoder.py && /opt/homebrew/bin/python3.11 build_report.py
"""
import json, os, html
from string import Template
from text import SENTENCES, TABLE
from reading import R, SENT_GLOSS
import decoder

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, "results.json")))
dt = json.load(open(os.path.join(HERE, "decoder_tests.json")))
pct = lambda x: f"{100*x:.1f}".rstrip("0").rstrip(".")
e = html.escape

order = [(20, "read"), (17, "read"), (22, "read"), (11, "read"), (24, "read"), (3, "partial"), (12, "partial"), (9, "partial")]
rd = []
for n, kind in order:
    src = SENTENCES[n-1]
    rd.append(f'<div class="rd {kind}"><div class="src">{n}. {e(src)}</div><div class="eng">{e(SENT_GLOSS[n][1])}</div></div>')

cls = res["class_tokens"]; let = res["class_letters"]
vig = res["vig_table"]; best = max(r["score"] for r in vig if r["target"] == "whole text")
km = max(r["hits"] for r in res["keyless"])
sub = res["sub_solver"]
ctrl = [c["letters_right"] for c in sub["controls"]]
tablerows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in TABLE)
nkeys = len({r for r in ["cell " + c for row in TABLE for c in row if c]}) + len(TABLE) + 2 + 4
V, kid = decoder.vocab()
vals = dict(
    readings="".join(rd), nW=cls["W"], nP=cls["P"], nU=cls["U"], nS=cls["S"], ntok=res["n_tokens"], nlet=res["n_letters"],
    nsent=res["n_sentences"], pctS=round(100*let["S"]/res["n_letters"]),
    xS=pct(res["x_share"]["S"]), xE=pct(res["x_share"]["eng"]), xPW=pct(res["x_share"]["PW"]),
    kvxS=pct(res["kvx_share"]["S"]), kvxE=pct(res["kvx_share"]["eng"]), kvxPW=pct(res["kvx_share"]["PW"]), kvxT=pct(res["kvx_share"]["table"]),
    oS=pct(res["freq_S"]["O"]), phS=pct(res["phoenix_share"]["S"]), phE=pct(res["phoenix_share"]["eng"]),
    phx=" ".join(res["structure"]["phoenix_like"]), tablerows=tablerows,
    nkeys=nkeys, nvig=res["vig_table_n"], vigBest=f"{best:.2f}", vigId=f"{res['score_identity']['whole text']:.2f}",
    vigNull=f"{res['vig_null']['whole text']['max']:.2f}", kmax=km, n3=res["n_S3"], kid=len(res["S3_hits_identity"]),
    ctrl=f"{100*min(ctrl):.0f}–{100*max(ctrl):.0f}%", subReal=f"{sub['real_score']:.2f}",
    subNull=f"{min(sub['null_scores']):.2f} to {max(sub['null_scores']):.2f}", subText=e(sub["real_text"][:90]),
    iocS=f"{res['ioc']['S']:.3f}", iocE=f"{res['ioc']['eng']:.3f}",
    ndt=len(dt), dt1=sum(1 for v in dt.values() if v["rank"] == 1), dt3=sum(1 for v in dt.values() if v["rank"] and v["rank"] <= 3),
)
data = dict(
    sentences=[[[t[0], t[1], t[2] if len(t) > 2 else "", t[3] if len(t) > 3 else None] for t in r] for r in R],
    sentGloss={str(k): v for k, v in SENT_GLOSS.items()},
    freq={"S": res["freq_S"], "PW": res["freq_PW"], "eng": res["freq_eng"]},
    vocab=V, kid=sorted(kid), pairs={a + b: c for (a, b), c in decoder.PAIRS.items()},
)
css = open(os.path.join(HERE, "tpl_style.css")).read()
js = open(os.path.join(HERE, "tpl_app.js")).read()
b1 = Template(open(os.path.join(HERE, "tpl_body1.html")).read()).substitute(vals)
b2 = Template(open(os.path.join(HERE, "tpl_body2.html")).read()).substitute(vals)
page = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>“Vigenère cypher? Channeled message?”: a child’s early writing, not a cipher</title>\n"
        f"<style>\n{css}</style>\n</head>\n<body>\n{b1}\n{b2}\n"
        f"<script>window.DATA = {json.dumps(data, separators=(',', ':'))};</script>\n<script>\n{js}</script>\n</body>\n</html>\n")
open(os.path.join(HERE, "..", "index.html"), "w").write(page)
print("wrote index.html", len(page), "bytes; keys", nkeys, "distinct in results", len({r['key'] for r in vig}))
