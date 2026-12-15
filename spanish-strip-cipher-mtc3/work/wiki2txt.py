"""Normalize a Spanish Wikipedia parquet shard (HF wikimedia/wikipedia 20231101.es) to A-Z words, one article per line.
Usage: venv/bin/python wiki2txt.py IN.parquet OUT.txt"""
import re, sys, unicodedata
import pyarrow.parquet as pq
def norm(t):
    t = unicodedata.normalize("NFD", t.upper().replace("Ñ", "N"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^A-Z]+", " ", t)
    return re.sub(r" +", " ", t).strip()
tab = pq.read_table(sys.argv[1], columns=["text"])
with open(sys.argv[2], "w") as out:
    for t in tab.column("text").to_pylist():
        out.write(norm(t) + "\n")
