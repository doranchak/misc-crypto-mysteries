"""Sams's phonetic hypothesis as a testable model: plaintext = English sounds
(CMU dictionary, 32 sound classes), one glyph per sound class."""
import sys, os, re, json, random, statistics as st
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
K = 32
ALPH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ012345"
CLS = {"P": 0, "B": 1, "T": 2, "D": 3, "K": 4, "G": 5, "F": 6, "V": 7, "TH": 8, "DH": 8, "S": 9, "Z": 10,
       "SH": 11, "ZH": 11, "CH": 12, "JH": 12, "M": 13, "N": 14, "NG": 15, "L": 16, "R": 17, "W": 18, "Y": 19, "HH": 20,
       "AA": 21, "AO": 21, "AW": 21, "AE": 22, "AH": 23, "ER": 24, "AY": 25, "OY": 25, "EH": 26, "EY": 27, "IH": 28,
       "IY": 29, "OW": 30, "UH": 31, "UW": 31}
NAMES = ["p", "b", "t", "d", "k", "g", "f", "v", "th", "s", "z", "sh", "ch", "m", "n", "ng", "l", "r", "w", "y", "h",
         "ah", "a", "u", "er", "ai", "e", "ei", "i", "ee", "oh", "oo"]
cmu = {}
for line in open(os.path.join(SCRATCH, "cmu", "cmudict.dict"), encoding="utf-8"):
    w, *ph = line.split("#")[0].split()
    if "(" in w: continue
    cmu[w.upper()] = [CLS[re.sub(r"\d", "", p)] for p in ph]

def phonemes(text):
    out = []
    for w in re.findall(r"[A-Za-z']+", text):
        p = cmu.get(w.upper())
        if p: out.extend(p)
    return out

TRAIN = ["pg1260.txt", "pg1342.txt", "pg1661.txt", "pg174.txt", "pg1400.txt", "pg98.txt", "pg768.txt", "pg84.txt", "pg158.txt", "pg120.txt", "pg2701.txt", "pg76.txt"]
def build():
    seq = []
    for b in TRAIN: seq += phonemes(gut_text(b))
    a = np.array(seq, dtype=np.int64); print("training phonemes", len(a))
    def counts(n):
        idx = np.zeros(len(a) - n + 1, dtype=np.int64)
        for k in range(n): idx = idx * K + a[k:len(a) - n + 1 + k]
        return np.bincount(idx, minlength=K ** n).astype(np.float32)
    c = [None] + [counts(n) for n in range(1, 6)]
    p = (c[1] + 0.5) / (c[1].sum() + K / 2)
    for n in range(2, 6):
        cn = c[n].reshape(-1, K); ctx = c[n - 1].reshape(-1, 1)
        ml = (cn / np.maximum(ctx, 1)).reshape(-1)
        prev = np.tile(p.reshape(-1, K), (K, 1)).reshape(-1)
        p = np.where(np.repeat(c[n - 1] > 0, K), 0.6 * ml + 0.4 * prev, prev).astype(np.float32)
    b = np.clip(np.round(240 + 20 * np.log(p)), 0, 255).astype(np.uint8)
    b.tofile(os.path.join(SCRATCH, "lm", "phon32.bin"))
    LM["phon32"] = os.path.join(SCRATCH, "lm", "phon32.bin")

if __name__ == "__main__":
    if not os.path.exists(os.path.join(SCRATCH, "lm", "phon32.bin")): build()
    LM["phon32"] = os.path.join(SCRATCH, "lm", "phon32.bin")
    held = phonemes(gut_text("pg345.txt")) + phonemes(gut_text("pg11.txt"))
    rnd = random.Random(4); ctl = []; distinct = []
    while len(ctl) < 100:
        i = rnd.randrange(len(held) - 87); w = held[i:i + 87]; distinct.append(len(set(w)))
        if len(set(w)) <= 24: ctl.append(w)
    print(f"87-sound windows: distinct classes mean {st.mean(distinct):.1f}; share with <=24 classes {100/len(distinct):.2f}")
    def enc(w, seed):
        r = random.Random(seed); sy = list(SYMCH[:K]); r.shuffle(sy); return "".join(sy[x] for x in w)
    D = codes_to_string(USER_CODES)
    cases = [(f"c{i}", enc(w, 50 + i)) for i, w in enumerate(ctl)] + [("dora", D), ("hauer", codes_to_string(HAUER))]
    cases += [(f"s{i}", s) for i, s in enumerate(shuffles(D, 200, seed=6))]
    r = run_masc(cases, "phon32", restarts=100, iters=40000, binary="masck", extra=("-K", "32"))
    acc = [sum(ALPH[a] == b for a, b in zip(ctl[i], r[f"c{i}"][1])) / 87 for i in range(len(ctl))]
    cs = [r[f"c{i}"][0] for i in range(len(ctl))]; sh = [r[f"s{i}"][0] for i in range(200)]; m, s = st.mean(sh), st.stdev(sh)
    print(f"phonetic controls: readable(>=70% sounds) {sum(a>=.7 for a in acc)}/100, solved(>=80%) {sum(a>=.8 for a in acc)}/100, score mean {st.mean(cs):.1f} min {min(cs):.1f}")
    print(f"shuffles {m:.1f}±{s:.1f} max {max(sh):.1f}; Dorabella {r['dora'][0]:.1f} z={(r['dora'][0]-m)/s:.2f}; Hauer {r['hauer'][0]:.1f}; controls <= dora: {sum(c <= r['dora'][0] for c in cs)}")
    best = " ".join(NAMES[ALPH.index(ch)] for ch in r["dora"][1])
    open(os.path.join(SCRATCH, "best_phonetic.txt"), "w").write(best + "\n")
    json.dump({"controls": cs, "acc": acc, "shuffles": sh, "dora": r["dora"][0], "hauer": r["hauer"][0]}, open(os.path.join(ROOT, "data", "phonetic.json"), "w"))
