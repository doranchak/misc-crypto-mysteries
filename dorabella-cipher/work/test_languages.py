"""MASC solver battery across languages: controls / Dorabella / shuffles."""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
import langdata

def controls(lang, n):
    if lang in ("en", "en_bh"):
        return english_controls(n, seed=31)
    if lang == "latin":
        txt = langdata.latin_text("test")
    else:
        txt = langdata.wiki_text({"french": "fr", "german": "de", "italian": "it", "spanish": "es", "dutch": "nl"}[lang])
    return windows(txt, n, 87, seed=17, minfunc=0)

D_user = codes_to_string(USER_CODES); D_hauer = codes_to_string(HAUER)
SH = shuffles(D_user, 200, seed=99)
out = {}
for lang in ["en", "en_bh", "french", "german", "italian", "spanish", "dutch", "latin"]:
    ctl = controls(lang, 100)
    cases = [(f"ctl{i}", encipher(p, 7000 + i)) for i, p in enumerate(ctl)]
    cases += [("dora_user", D_user), ("dora_hauer", D_hauer)] + [(f"shuf{i}", s) for i, s in enumerate(SH)]
    r = run_masc(cases, lang, restarts=100, iters=30000, t0=2.0, t1=0.05)
    cs = [r[f"ctl{i}"][0] for i in range(len(ctl))]
    acc = [accuracy(ctl[i], r[f"ctl{i}"][1]) for i in range(len(ctl))]
    sh = [r[f"shuf{i}"][0] for i in range(len(SH))]
    m, s = st.mean(sh), st.stdev(sh)
    d = {"controls": cs, "acc": acc, "shuffles": sh, "dora_user": r["dora_user"][0], "dora_hauer": r["dora_hauer"][0]}
    out[lang] = d
    with open(os.path.join(SCRATCH, f"best_{lang}.txt"), "w") as f:
        for k in ("dora_user", "dora_hauer"): f.write(f"{k}\t{r[k][0]}\t{r[k][1]}\n")
    print(f"{lang:8s} controls solved {sum(a>=0.8 for a in acc):3d}/{len(acc)} ctl mean {st.mean(cs):6.1f} min {min(cs):6.1f} | "
          f"shuffles {m:6.1f}±{s:4.1f} max {max(sh):6.1f} | dora {d['dora_user']:6.1f} (z={(d['dora_user']-m)/s:4.2f}) hauer {d['dora_hauer']:6.1f} | "
          f"controls below dora: {sum(c <= d['dora_user'] for c in cs)}")
json.dump(out, open(os.path.join(ROOT, "data", "languages_masc.json"), "w"))
