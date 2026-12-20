"""Per-letter trace of the solution (window letters, substitution alphabet at each step) and the
list of all equivalent start/ring settings (left ring fixed at A) -> results/solution_trace.json,
results/equivalent_settings.txt"""
import json, sys
sys.path.insert(0, '.')
from enigma import Enigma, enigma, A
CT = "FMPMBGIDHALTDBFHTVPJSCMKLRVVABPZMOWNXLMOSPNZEQJLEUITMUNUT"
PRESET = "BQ CR DI EJ KW MT OS PX UZ GH"
KEY = dict(rotors=("II", "V", "VI"), reflector="B", start="YNW", rings="AAU", plugs=PRESET)
pt = enigma(CT, **KEY)
e = Enigma(**KEY)
steps = []
for i, c in enumerate(CT):
    e.step()
    win = "".join(A[p] for p in e.pos)
    alph = []
    for x in range(26):
        y = e.pb[x]
        for j in (2, 1, 0): y = e._through(y, e.fw[j], e.pos[j] - e.rings[j])
        y = e.refl[y]
        for j in (0, 1, 2): y = e._through(y, e.bw[j], e.pos[j] - e.rings[j])
        alph.append(A[e.pb[y]])
    alph = "".join(alph)
    assert alph[A.index(c)] == pt[i]
    steps.append({"i": i + 1, "window": win, "c": c, "p": pt[i], "alphabet": alph})
json.dump({"key": KEY, "plaintext": pt, "steps": steps}, open("../results/solution_trace.json", "w"), indent=1)
# equivalent settings (left ring = A; any other left ring works with the left start shifted by the same amount)
eq = []
for pm in range(26):
    for rm in range(26):
        for pr in range(26):
            for rr in range(26):
                st = "Y" + A[pm] + A[pr]; rg = "A" + A[rm] + A[rr]
                k = dict(KEY, start=st, rings=rg)
                if enigma(CT[:6], **k) != pt[:6]: continue
                if enigma(CT, **k) == pt: eq.append((st, rg))
for pl in "X":
    for pm in range(26):
        for rm in range(26):
            for pr, rr in (("W", "U"), ("J", "H")):
                st = pl + A[pm] + pr; rg = "A" + A[rm] + rr
                if enigma(CT, **dict(KEY, start=st, rings=rg)) == pt and (st, rg) not in eq: eq.append((st, rg))
with open("../results/equivalent_settings.txt", "w") as f:
    f.write("# start/rings (left ring A) that give exactly the same decryption with II-V-VI, UKW-B, cryptii preset plugboard\n")
    for st, rg in eq: f.write(f"start {st}  rings {rg}\n")
print(len(eq), "equivalent settings with left ring A; e.g.", eq[:4])
