"""Kid-spelling decoder: rank English words that a child's invented spelling could stand for.

Weighted edit distance between the child's token and each vocabulary word. Cheap operations are the
ones beginning writers make: leaving out vowels and soft consonants, swapping vowels, reversing b/d,
writing K for C/CK/Q, G for J, D for T, one letter for a digraph (SH->H, TH->T, CH->C).
The same table is used by the page's in-browser decoder (build_report.py writes it into the page).
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
VOWELS = set("AEIOUY")
SOFT = set("LRNMHWY")
PAIRS = {("B","D"):.3,("P","Q"):.3,("V","W"):.4,("G","J"):.3,("K","C"):.2,("K","Q"):.2,("D","T"):.3,
         ("F","V"):.4,("S","Z"):.3,("S","C"):.4,("R","B"):.6,("N","M"):.5,("I","Y"):.3,("E","Y"):.3,("L","J"):.6,("U","W"):.5,("O","W"):.6}
def sub_cost(a, b):
    if a == b: return 0.0
    if a in VOWELS and b in VOWELS: return 0.4
    return PAIRS.get((a, b), PAIRS.get((b, a), 1.2))
def del_cost(e):        # letter of the English word that the child left out
    return 0.45 if e in VOWELS else 0.6 if e in SOFT else 0.9
def ins_cost(k):        # extra letter the child wrote
    return 0.6 if k == "E" else 1.0

def variants(w):
    """Sound-spelling variants of an English word (digraphs collapsed, doubles merged, silent e off)."""
    out = {w}
    for a, b in (("CK","K"),("QU","KW"),("PH","F"),("WH","W"),("SH","H"),("TH","T"),("TH","F"),("CH","C"),
                 ("GH",""),("TION","SHN"),("OO","O"),("EE","E"),("EA","E"),("AY","A"),("OW","O")):
        for v in list(out):
            if a in v: out.add(v.replace(a, b))
    for v in list(out):
        d = "".join(c for i, c in enumerate(v) if i == 0 or c != v[i-1])
        out.add(d)
        if len(v) > 3 and v.endswith("E"): out.add(v[:-1])
    return out

def dist(k, e):
    n, m = len(k), len(e)
    D = [[0.0]*(m+1) for _ in range(n+1)]
    for i in range(1, n+1): D[i][0] = D[i-1][0] + ins_cost(k[i-1])
    for j in range(1, m+1): D[0][j] = D[0][j-1] + del_cost(e[j-1])
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i][j] = min(D[i-1][j-1] + sub_cost(k[i-1], e[j-1]),
                          D[i-1][j] + ins_cost(k[i-1]),
                          D[i][j-1] + del_cost(e[j-1]))
    return D[n][m]

TWO = set("AM AN AS AT BE BY DO GO HE HI IF IN IS IT ME MY NO OF OH OK ON OR SO TO UP US WE".split())
SKIP = set("ETC ENT UND ORG INT DB VS VT ASS FUCK SEX ORGY PORN SHIT".split())
def vocab(n_common=6000):
    wl = []
    for line in open(os.path.join(HERE, "..", "..", "random-email-i-received", "work", "words_top50k.txt")):
        w = line.strip().upper()
        if not w.isalpha() or w in SKIP: continue
        if len(w) == 1 and w not in ("A", "I"): continue
        if len(w) == 2 and w not in TWO: continue
        wl.append(w)
        if len(wl) >= n_common: break
    kid = open(os.path.join(HERE, "kidwords.txt")).read().upper().split()
    seen = set(); out = []
    for w in kid + wl:
        if w not in seen: seen.add(w); out.append(w)
    return out, set(kid)

def rank(token, V, kid, top=5):
    token = token.upper()
    scored = []
    for r, w in enumerate(V):
        if abs(len(w) - len(token)) > max(4, len(token)): continue
        if w[0] != token[0] and sub_cost(token[0], w[0]) > 0.6 and not (w[:2] in ("TH","WH","QU","SH","CH","PH")): 
            # first letters usually agree in invented spelling; allow a penalty instead of exclusion
            pen = 0.8
        else:
            pen = 0.0
        d = min(dist(token, v) for v in variants(w)) + pen
        d += 0.0 if w in kid else 0.15        # small prior for early-childhood words
        scored.append((round(d, 2), w))
    scored.sort()
    return scored[:top]

if __name__ == "__main__":
    import sys
    V, kid = vocab()
    tests = {"BOK":"DUCK","KOAK":"QUACK","GOS":"GOES","FEH":"FISH","ES":"IS","SONM":"SWIM","WODR":"WATER",
             "BEY":"BABY","BBE":"BABY","END":"AND","KEP":"KEEP","MIY":"MY","FET":"FEET","EID":"AND",
             "ORGKS":"OBJECTS","MI":"ME","DRROKS":"DIRECTIONS","FOC":"FOLLOW","HWS":"HANDS","LIYN":"LION",
             "BENSE":"BEANS","LEFS":"LEAVES","WS":"WAS","VT":"WITH","WT":"WITH","WIT":"WITH","ETS":"ITS","HA":"HAS"}
    res = {}
    for t, want in (sys.argv[1:] and [(a, "") for a in sys.argv[1:]] or tests.items()):
        r = rank(t, V, kid, 8)
        pos = next((i+1 for i, (d, w) in enumerate(r) if w == want), None)
        res[t] = {"want": want, "rank": pos, "top": r[:5]}
        print(f"{t:8s} want {want:11s} rank {pos}  " + ", ".join(f"{w}:{d}" for d, w in r[:5]))
    if not sys.argv[1:]:
        json.dump(res, open(os.path.join(HERE, "decoder_tests.json"), "w"), indent=1)
        r1 = sum(1 for v in res.values() if v["rank"] == 1); r3 = sum(1 for v in res.values() if v["rank"] and v["rank"] <= 3)
        print(f"top-1 {r1}/{len(res)}, top-3 {r3}/{len(res)}")
