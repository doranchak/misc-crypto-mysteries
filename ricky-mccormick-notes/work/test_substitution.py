"""Test family A: letter-level substitution and fixed-length verbose ciphers.

Every test runs the same SA homophonic solver (hsolve.c, AZdecrypt 5-gram scoring)
on McCormick's letters, on planted controls of the same size (must solve), and on
shuffled nulls (no language).  Output: results/substitution.json

usage: python3 -I test_substitution.py
"""
import json, random, re, subprocess, sys, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import all_text, letters

SP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/fca91c72-6a85-4011-ae8b-950d6002c0f8/scratchpad"
HS, G5 = SP + "/hsolve", SP + "/g5.bin"
ITERS, RESTARTS = 400000, 8
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
rng = random.Random(1999)

prose = re.sub(r"[^A-Z ]", "", re.sub(r"\s+", " ", open(SP + "/prose.txt", errors="ignore").read().upper()))
FW = {"THE", "OF", "AND", "TO", "A", "IN", "IS", "WAS", "THAT", "FOR", "IT", "WITH", "AS", "HE", "I"}
WORDS = prose.split()

def prose_window(n):
    while True:
        i = rng.randrange(len(WORDS) - 400)
        ws, k = [], i
        while sum(len(w) for w in ws) < n:
            ws.append(WORDS[k]); k += 1
        if sum(w in FW for w in ws) >= 0.25 * len(ws):
            return ws

def solve(units, seed=1):
    ids = {}
    seq = [ids.setdefault(u, len(ids)) for u in units]
    r = subprocess.run([HS, G5, str(ITERS), str(RESTARTS), str(seed)], input=" ".join(map(str, seq)),
                       capture_output=True, text=True, check=True)
    lines = r.stdout.split("\n")
    return float(lines[0]), lines[1], len(ids)

def score_plain(s):
    """score a known plaintext with the same function (solver run with identity key is not needed:
    pass letters as symbols, it can only find >= true score)"""
    return solve(list(s))[0]

def mono_encipher(s):
    perm = list(A); rng.shuffle(perm)
    return [perm[A.index(c)] for c in s]

def acc(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)

MC = letters(all_text())
res = {"n_letters": len(MC)}
out = []

def row(name, kind, units, truth=None, note=""):
    sc, pt, k = solve(units)
    d = {"test": name, "kind": kind, "symbols": len(units), "types": k, "score": round(sc, 2), "note": note}
    if truth is not None:
        d["accuracy"] = round(acc(pt, truth), 3)
    out.append(d)
    print(json.dumps(d), flush=True)
    return d

# --- references ------------------------------------------------------------
for i in range(2):
    p = "".join(prose_window(len(MC)))[:len(MC)]
    row(f"control: English prose, mono substitution #{i+1}", "control", mono_encipher(p), p)
for i in range(2):
    ws = prose_window(2 * len(MC))
    ab = "".join(w[0] + re.sub("[AEIOU]", "", w[1:]) for w in ws)[:len(MC)]
    row(f"control: English with interior vowels dropped, mono #{i+1}", "control", mono_encipher(ab), ab,
        "what abbreviated English looks like to the solver")

# --- McCormick, letter level -----------------------------------------------
row("McCormick letters (as written)", "test", list(MC))
row("McCormick letters reversed", "test", list(MC[::-1]), note="right-to-left reading (Arabic tip)")
row("McCormick, all E removed (E = spacer)", "test", list(MC.replace("E", "")))
for i in range(3):
    sh = list(MC); rng.shuffle(sh)
    row(f"null: McCormick letters shuffled #{i+1}", "null", sh)

# --- fixed-length verbose: each plaintext letter = k cipher letters -----------
def kgrams(s, k, off):
    s = s[off:]
    return [s[i:i + k] for i in range(0, len(s) - k + 1, k)]

pool = collections.Counter(MC)
def rand_codeword(k):
    return "".join(rng.choices(list(pool), weights=list(pool.values()), k=k))

for k in (2, 3):
    # planted verbose control: English letters -> 1..2 random k-gram codewords each
    p = "".join(prose_window(len(MC) // k + 5))[:len(MC) // k]
    book = {c: [rand_codeword(k) for _ in range(rng.choice((1, 2)))] for c in A}
    ct = "".join(rng.choice(book[c]) for c in p)
    row(f"control: verbose k={k} (English, 1-2 codewords per letter)", "control", kgrams(ct, k, 0), p)
    for off in range(k):
        row(f"McCormick as verbose k={k}, offset {off}", "test", kgrams(MC, k, off))
    sh = list(MC); rng.shuffle(sh)
    row(f"null: shuffled McCormick as k={k}", "null", kgrams("".join(sh), k, 0))

os.makedirs("results", exist_ok=True)
json.dump(out, open("results/substitution.json", "w"), indent=1)
