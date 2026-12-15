"""Build a letters-only Spanish corpus (A-Z, accents stripped, Ñ->N) from the HF manu/project_gutenberg 'es'
parquet. Writes one line per book (word-separated by single spaces) for control-plaintext sampling.
Usage: venv/bin/python make_es_corpus.py es0.parquet OUT.txt"""
import re, sys, unicodedata
import pyarrow.parquet as pq

def norm(t):
    t = unicodedata.normalize("NFD", t.upper().replace("Ñ", "N"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^A-Z]+", " ", t)
    return re.sub(r" +", " ", t).strip()

tab = pq.read_table(sys.argv[1])
n = 0
with open(sys.argv[2], "w") as out:
    for txt in tab.column("text").to_pylist():
        a = txt.find("*** START"); b = txt.find("*** END")
        if a >= 0: txt = txt[txt.find("\n", a) + 1:]
        if b > 0: txt = txt[:b]
        s = norm(txt)
        # crude language filter: Spanish function words must be common
        w = s.split()
        if len(w) < 2000: continue
        fw = sum(x in ("DE", "LA", "QUE", "EL", "EN", "Y", "LOS", "SE", "DEL", "LAS") for x in w) / len(w)
        if fw < 0.18: continue
        out.write(s + "\n"); n += 1
print("books kept", n)
