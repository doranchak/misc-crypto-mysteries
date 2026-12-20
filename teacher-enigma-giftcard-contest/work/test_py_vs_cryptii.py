"""Cross-check work/enigma.py against the real cryptii Enigma (node cryptii_ref.mjs) on random M3/M4 settings."""
import json, random, subprocess, sys
sys.path.insert(0, '.')
from enigma import enigma, A
REPO = sys.argv[1]
random.seed(11)
names = ["I","II","III","IV","V","VI","VII","VIII"]
cases, mine = [], []
for t in range(200):
    rot = [random.choice(names) for _ in range(3)]
    pos = [random.randrange(26) for _ in range(3)]; rg = [random.randrange(26) for _ in range(3)]
    L = random.sample(A, 26); plugs = " ".join(L[2*i]+L[2*i+1] for i in range(random.randrange(11)))
    text = "".join(random.choice(A) for _ in range(70))
    if t % 2:
        f = random.choice(["Beta","Gamma"]); fp = random.randrange(26); refl = random.choice(["B-thin","C-thin"])
        s = {"model":"M4","reflector":"UKW-"+refl,"rotor1":f.lower(),"position1":fp+1,"ring1":1,"plugboard":plugs.lower()}
        for i in range(3): s[f"rotor{i+2}"]=rot[i]; s[f"position{i+2}"]=pos[i]+1; s[f"ring{i+2}"]=rg[i]+1
        mine.append(enigma(text, rotors=rot, reflector=refl, rings="".join(A[x] for x in rg), start="".join(A[x] for x in pos), plugs=plugs, fourth=f, fourth_pos=A[fp]))
    else:
        refl = random.choice(["B","C"])
        s = {"model":"M3","reflector":"UKW-"+refl,"plugboard":plugs.lower()}
        for i in range(3): s[f"rotor{i+1}"]=rot[i]; s[f"position{i+1}"]=pos[i]+1; s[f"ring{i+1}"]=rg[i]+1
        mine.append(enigma(text, rotors=rot, reflector=refl, rings="".join(A[x] for x in rg), start="".join(A[x] for x in pos), plugs=plugs))
    cases.append(json.dumps({"settings": s, "text": text.lower()}))
open("/tmp/claude-501/py_vs_cryptii.jsonl" if False else "py_vs_cryptii_cases.jsonl","w").write("\n".join(cases)+"\n")
out = subprocess.run(["node","cryptii_ref.mjs",REPO,"--batch","py_vs_cryptii_cases.jsonl"],capture_output=True,text=True,check=True).stdout.split("\n")
ok = sum(o.replace(" ","").upper()==m for o,m in zip(out,mine))
print("enigma.py vs cryptii: ok", ok, "of", len(mine))
