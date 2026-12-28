"""Containment matching + anagram check for r/ciphers 1pcperh (Primer rompecabezas)."""
import itertools, json, sys
OUT = sys.argv[1]
# key row, left to right: (letter, glyph id, description)
KEY = [("P","C","C-shaped curve"), ("A","E3","three horizontal bars"), ("A","BS","short bar over a rising diagonal"),
       ("P","SQ","square"), ("Y","I","single vertical bar"), ("A","JS","hook over a 7 (two right angles)")]
# which key glyphs can be found among each symbol's strokes.
# strict = the glyph appears with the same shape and orientation as in the key row
# loose  = also accept partial or re-used strokes (two bars + a dash as three bars, a V-arm as the diagonal, etc.)
STRICT = {1:{"C"}, 2:{"E3"}, 3:{"C","BS"}, 4:{"I"}, 5:{"SQ","I"}, 6:{"JS","I"}}
LOOSE  = {1:{"C","E3","I"}, 2:{"E3","BS"}, 3:{"C","BS"}, 4:{"I","BS"}, 5:{"SQ","I"}, 6:{"JS","I","E3","BS"}}
gl = [g for _,g,_ in KEY]; letter = {g:l for l,g,_ in KEY}
def matchings(cont):
    res = []
    for perm in itertools.permutations(gl):
        if all(perm[i] in cont[i+1] for i in range(6)):
            res.append(perm)
    return res
out = {}
for name, cont in (("strict", STRICT), ("loose", LOOSE)):
    m = matchings(cont)
    words = sorted({"".join(letter[g] for g in p) for p in m})
    out[name] = {"n_matchings": len(m), "readings": words}
    print(name, "matchings:", len(m), "readings:", words)
# all distinct orders of the six letters, checked against the local English list
arr = sorted({"".join(p) for p in itertools.permutations("PAPAYA")})
try:
    eng = {w.strip().upper() for w in open("/usr/share/dict/words")}
except OSError:
    eng = set()
hits = [a for a in arr if a in eng]
out["anagrams"] = {"n_orders": len(arr), "english_web2_hits": hits, "all_orders": arr}
print("distinct orders:", len(arr), "web2 hits:", hits)
json.dump(out, open(OUT, "w"), indent=1)
