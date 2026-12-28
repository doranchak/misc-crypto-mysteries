#!/usr/bin/env python3
"""Schluesselrad (German WW2 agent cipher wheel) key generation + cipher.

Reproduces the "Chilean circuit" key procedure described by Mowry (NSA) and the
History of Coast Guard Unit 387, and verifies it against every example in those
documents.  Writes results/verification.json and results/verification.txt.
Run:  /opt/homebrew/bin/python3.11 work/schluesselrad.py
"""
import json, os, string
from collections import defaultdict

STD = string.ascii_uppercase
KRYHA = "ESPFITVONALDCHRBGJKMQUWXYZ"   # CG Unit 387 report Fig. 42 (p.268); = Schluesselrad inner disk (p.207)

# ---------------------------------------------------------------- key generation
def transposition_ranks(keyword):
    """Number a keyword 'as for a transposition key': alphabetical rank, ties left-to-right."""
    kw = [c for c in keyword.upper() if c.isalpha()]
    order = sorted(range(len(kw)), key=lambda i: (kw[i], i))
    ranks = [0] * len(kw)
    for r, i in enumerate(order, 1):
        ranks[i] = r
    return kw, ranks

def keyword_digits(keyword):
    """Ranks with the first digit of two-digit numbers dropped (i.e. rank mod 10)."""
    kw, ranks = transposition_ranks(keyword)
    return [r % 10 for r in ranks]

def chile_key(keyword, groups, time_group):
    """keyword digits + 2-digit group count + 4-digit time group."""
    return keyword_digits(keyword) + [int(c) for c in f"{int(groups):02d}"] + [int(c) for c in f"{int(time_group):04d}"]

def chain_add(seed_digits, n):
    """JOLLE/Argentina rule: append the full sum of each adjacent digit pair (pointer walks the growing string)."""
    d = list(seed_digits); i = 0
    while len(d) < n:
        d += [int(c) for c in str(d[i] + d[i + 1])]
        i += 1
    return d[:n]

def jolle_key(time_hhmm, secret=135, n=125):
    seed = [int(c) for c in str(int(time_hhmm) * secret)]
    fwd = chain_add(seed, n)
    return fwd + fwd[::-1]

def stream(key, n):
    return [key[i % len(key)] for i in range(n)]

# ---------------------------------------------------------------- the wheel
def crypt(text, keystream, upper=STD, lower=KRYHA, start=("U", "U"), decrypt=False):
    """Each key digit d advances the lower disk d cells (0 = no move); then
    plain letter on upper disk <-> letter opposite it on lower disk."""
    n = len(upper)
    off = lower.index(start[1]) - upper.index(start[0])
    S = 0; out = []; trace = []
    for ch, d in zip(text, keystream):
        S += d
        if decrypt:
            p = upper[(lower.index(ch) - off - S) % n]; out.append(p)
        else:
            c = lower[(upper.index(ch) + off + S) % n]; out.append(c)
        trace.append(S)
    return "".join(out), trace

# ---------------------------------------------------------------- verification data
CG_KEY_PRINTED = "1607485291312144016074852" "9131214401607416074852913" "121440160"
CG_PLAIN       = "FUERWILLEMXHIERALLESWOHLX" "WIEGEHTSMITIHNENXGRUESSEX" "ALBERTOXX"
# cipher text as read from the scan (p.209); see report for the glyph notes
CG_CIPHER_READ = "OPCVBAJMUIKFVFQOKMKVJHRAD" "MVTNNCPTZWHPNKLZAZRZRIHEW" "EHIDPIEBB"

def recover_alphabet(key, plain, cipher):
    """Known-plaintext recovery of the inner-disk sequence without assuming Kryha."""
    S = 0; cells = defaultdict(set)
    for d, p, c in zip(key, plain, cipher):
        S += d
        cells[(STD.index(p) + S) % 26].add(c)
    return cells

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    resdir = os.path.join(here, "..", "results"); os.makedirs(resdir, exist_ok=True)
    R = {}; L = []
    kw, ranks = transposition_ranks("ANTOFOGASTA")
    digs = keyword_digits("ANTOFOGASTA")
    R["antofogasta_ranks"] = ranks; R["antofogasta_digits"] = digs
    L.append("ANTOFOGASTA ranks : " + " ".join(map(str, ranks)))
    L.append("digits (mod 10)   : " + "".join(map(str, digs)))
    mowry = "".join(map(str, chile_key("ANTOFOGASTA", 12, 1440)))
    cg = "".join(map(str, chile_key("ANTOFOGASTA", 15, 1440)))
    R["mowry_expected"] = "16074852913121440"; R["mowry_ours"] = mowry
    R["cg_expected"] = "16074852913151440"; R["cg_ours"] = cg
    L.append(f"Mowry key  (12 groups, time 1440): {mowry}  doc 16074852913121440  {'OK' if mowry=='16074852913121440' else 'MISMATCH'}")
    L.append(f"CG key     (15 groups, time 1440): {cg}  doc 16074852913151440  {'OK' if cg=='16074852913151440' else 'MISMATCH'}")

    key = [int(c) for c in CG_KEY_PRINTED]
    # 1) alphabet recovery from the worked example alone
    cells = recover_alphabet(key, CG_PLAIN, CG_CIPHER_READ)
    rec = "".join(("".join(sorted(cells[i])) if len(cells[i]) == 1 else ("?" if not cells[i] else "[" + "".join(sorted(cells[i])) + "]")) for i in range(26))
    L.append("Inner-disk sequence recovered from the worked example (cell = std index + cumulative key): " + rec)
    off = KRYHA.index("U") - STD.index("U")
    kry_rot = "".join(KRYHA[(i + off) % 26] for i in range(26))
    L.append("Kryha plain component in the same frame (U opposite U at start):                       " + kry_rot)
    agree = sum(1 for i in range(26) if cells[i] == {kry_rot[i]})
    R["recovered_cells"] = rec; R["kryha_frame"] = kry_rot; R["cells_agree"] = agree
    # 2) encipher/decipher the worked example
    enc, S = crypt(CG_PLAIN, key)
    dec, _ = crypt(CG_CIPHER_READ, key, decrypt=True)
    diff = [i for i in range(len(enc)) if enc[i] != CG_CIPHER_READ[i]]
    R["enc_ours"] = enc; R["cipher_read"] = CG_CIPHER_READ; R["dec_ours"] = dec
    R["mismatch_positions"] = diff; R["cumulative"] = S
    L.append("printed key : " + CG_KEY_PRINTED)
    L.append("plain       : " + CG_PLAIN)
    L.append("our cipher  : " + enc)
    L.append("doc cipher  : " + CG_CIPHER_READ)
    L.append("mismatch at : " + ", ".join(f"#{i+1} ({CG_PLAIN[i]}: ours {enc[i]}, doc {CG_CIPHER_READ[i]})" for i in diff))
    L.append(f"=> {len(enc)-len(diff)}/{len(enc)} letters reproduced")
    # alternative: plain repetition of the 17-digit key
    rep = stream([int(c) for c in R["mowry_expected"]], len(CG_PLAIN))
    enc2, _ = crypt(CG_PLAIN, rep)
    m2 = sum(a == b for a, b in zip(enc2, CG_CIPHER_READ))
    R["plain_repetition_matches"] = m2
    L.append(f"(if the key were simply repeated 17-digit-cyclic instead of as printed: {m2}/59 match -> the encipherer used the printed key line)")
    # period
    s17 = sum(int(c) for c in R["mowry_expected"])
    from math import gcd
    R["period_12"] = 17 * 26 // gcd(s17, 26)
    s17b = sum(int(c) for c in R["cg_expected"])
    R["period_15"] = 17 * 26 // gcd(s17b, 26)
    L.append(f"digit sum 12-group key = {s17} -> alphabet period {R['period_12']} letters; 15-group key sum {s17b} -> period {R['period_15']}")
    # 3) JOLLE (Argentina) chain addition example, CG p.210
    seed = 1610 * 135
    ca = "".join(map(str, chain_add([int(c) for c in str(seed)], 20)))
    R["jolle_seed"] = seed; R["jolle_first20"] = ca
    L.append(f"JOLLE: 1610 x 135 = {seed}; chain addition -> {ca}  (doc: 217350 38108531191813) {'OK' if ca=='21735038108531191813' else 'MISMATCH'}")
    R["jolle_17"] = 327861649782331 * 135
    L.append(f"JOLLE fallback: 327861649782331 x 135 = {R['jolle_17']} ({len(str(R['jolle_17']))} digits)")
    UP, LO = "FESTGMAURINDHOLBCKPQVWXYZ", "HEUTMSDIGLOCKWRNFZABPQVXY"
    ok = sorted(UP) == sorted(LO) == sorted(STD.replace("J", ""))
    R["jolle_alphabets_ok"] = ok
    L.append(f"JOLLE alphabets (upper {UP}, lower {LO}) are both A-Z minus J: {ok}")
    demo, _ = crypt("ALLESWOHL", stream(jolle_key(1610), 9), upper=UP, lower=LO, start=("L", "F"))
    R["jolle_demo"] = demo
    L.append(f"JOLLE demo (time 1610): ALLESWOHL -> {demo} (no original example exists to check against)")
    with open(os.path.join(resdir, "verification.json"), "w") as f: json.dump(R, f, indent=1)
    with open(os.path.join(resdir, "verification.txt"), "w") as f: f.write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
