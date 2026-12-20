"""Validation of the crib search (enigma_crib.c) on planted 57-letter messages made with the REAL
cryptii code: random rotors (repeats allowed), random positions and rings, UKW-B or C, plugboard
either empty or the cryptii page preset.  The search is run on the planted left offset only
(1/26 of the full job) and must return the planted text as the top score.
usage: python3 validate_crib_search.py CRYPTII_REPO  -> results/validation.txt"""
import json, random, subprocess, sys
sys.path.insert(0, '.')
from enigma import enigma, A
REPO = sys.argv[1]
PRESET = "BQ CR DI EJ KW MT OS PX UZ GH"
PTS = ["THEMEETINGISMOVEDTOTUESDAYATNOONPLEASEBRINGYOURNOTEBOOKSX",
       "THEBOMBEWASBUILTATBLETCHLEYPARKTOBREAKTHEENIGMACODESDAILY",
       "THEQUICKBROWNFOXJUMPSOVERTHELAZYDOGWHILETHECATSLEEPSINSUN",
       "THEFIRSTPERSONTOSOLVETHISWINSATARGETGIFTCARDCONGRATSYAYXZ"]
random.seed(2026)
names = ["I","II","III","IV","V","VI","VII","VIII"]
lines, metas = [], []
for t, pt in enumerate(PTS):
    rot = [random.choice(names) for _ in range(3)]
    pos = [random.randrange(26) for _ in range(3)]; rg = [random.randrange(26) for _ in range(3)]
    refl = random.choice(["B", "C"]); plugs = PRESET if t % 2 == 0 else ""
    s = {"model": "M3", "reflector": "UKW-" + refl, "plugboard": plugs.lower()}
    for i in range(3): s[f"rotor{i+1}"] = rot[i]; s[f"position{i+1}"] = pos[i] + 1; s[f"ring{i+1}"] = rg[i] + 1
    lines.append(json.dumps({"settings": s, "text": pt[:57].lower()}))
    metas.append((pt[:57], rot, refl, plugs, A[(pos[0] - rg[0]) % 26], s))
open("validation_cases.jsonl", "w").write("\n".join(lines) + "\n")
cts = subprocess.run(["node", "cryptii_ref.mjs", REPO, "--batch", "validation_cases.jsonl"], capture_output=True, text=True, check=True).stdout.split("\n")
out = []
for (pt, rot, refl, plugs, left, s), ct in zip(metas, cts):
    ct = ct.replace(" ", "").upper()
    r = subprocess.run(["./enigma_crib", "data/quad.f32", ct, "THE", "12345678r", "ABC", plugs or "-", left],
                       capture_output=True, text=True, env={"TOP": "3", "PATH": "/usr/bin:/bin"})
    best = r.stdout.splitlines()[0].split()
    order = [names[int(x) - 1] for x in best[1].split("-")]
    m = enigma(ct, rotors=order, reflector=best[2], start=best[4], rings=best[6], plugs=plugs)
    ok = (m == pt)
    out.append(f"planted cryptii {s} -> top {' '.join(best)}  recovered={'YES' if ok else 'NO'}  ({r.stderr.strip()})")
open("../results/validation.txt", "w").write("\n".join(out) + "\n")
print("\n".join(o.split(' -> ')[1] for o in out))
