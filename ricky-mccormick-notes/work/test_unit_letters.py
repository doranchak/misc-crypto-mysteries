"""Test family E: one plaintext letter per written unit (null / acrostic style
"verbose" cipher).  The text is cut into units (visible gaps, and after each E);
one letter is taken from each unit (first, second, last-before-E, last) and the
resulting sequence is solved as a substitution cipher with hsolve (AZdecrypt
5-grams).  Also: one symbol per distinct unit (each unit word = one letter, a
homophonic code).

Controls: an English text of the same unit count planted as the first letters of
McCormick-like units and put through a random substitution (must solve).
Nulls: the same letters in shuffled unit order.

usage: python3 -I test_unit_letters.py  -> results/unit_letters.json
"""
import json, os, random, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import all_text

SP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/fca91c72-6a85-4011-ae8b-950d6002c0f8/scratchpad"
HS, G5 = SP + "/hsolve", SP + "/g5.bin"
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
rng = random.Random(625)

def units(text):
    out = []
    for chunk in re.split(r"[^A-Z]+", text.upper()):
        out += [u for u in re.findall(r"[^E]*E|[^E]+$", chunk) if u]
    return out

def solve(seq, seed=3):
    ids = {}
    s = [ids.setdefault(x, len(ids)) for x in seq]
    r = subprocess.run([HS, G5, "300000", "10", str(seed)], input=" ".join(map(str, s)),
                       capture_output=True, text=True, check=True).stdout.split("\n")
    return float(r[0]), r[1], len(ids)

U = units(all_text())
picks = {
    "first letter": lambda u: u[0],
    "second letter": lambda u: u[1] if len(u) > 1 else None,
    "last letter before final E": lambda u: (u[-2] if u.endswith("E") and len(u) > 1 else (u[-1] if not u.endswith("E") else None)),
    "last letter": lambda u: u[-1],
}
prose = re.sub(r"[^A-Z]", "", open(SP + "/prose.txt", errors="ignore").read().upper())
out = []
def row(name, kind, seq, truth=None):
    sc, pt, k = solve(seq)
    d = {"test": name, "kind": kind, "n": len(seq), "types": k, "score": round(sc, 2)}
    if truth:
        d["accuracy"] = round(sum(a == b for a, b in zip(pt, truth)) / len(truth), 3)
    out.append(d); print(json.dumps(d), flush=True)

for name, f in picks.items():
    seq = [x for x in (f(u) for u in U) if x]
    row(f"McCormick units: {name}", "test", seq)
    sh = seq[:]; rng.shuffle(sh)
    row(f"null: {name}, units shuffled", "null", sh)
# control: same number of units, planted English as first letters under substitution
n = len(U)
i = rng.randrange(len(prose) - 5000) ; truth = prose[i:i + n]
perm = dict(zip(A, rng.sample(A, 26)))
row("control: English planted as unit initials + substitution", "control", [perm[c] for c in truth], truth)
# each distinct unit = one symbol (word-level homophonic code)
row("McCormick: each distinct unit = one symbol", "test", U)
sh = U[:]; rng.shuffle(sh)
row("null: distinct units, order shuffled", "null", sh)
os.makedirs("results", exist_ok=True)
json.dump(out, open("results/unit_letters.json", "w"), indent=1)
