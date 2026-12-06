"""Test family C/D: is it abbreviated (vowel-dropped) English, plain or substituted?

C1  skeleton match rate: split the text into units (visible gaps, and after each E,
    since 85% of E's end a unit); drop the final E (variant: final SE). How many unit
    roots are exactly the consonant skeleton of a common English word?  Compared
    with random roots of the same lengths drawn from the same letters (2000 nulls).
C2  consonant profile: McCormick's consonant shares vs. the consonant shares of
    vowel-dropped English (Spearman rank correlation, and the biggest misfits).
C3  substituted skeletons: simulated annealing over a letter permutation that
    maximises how many unit roots become likely English skeletons.  Planted control:
    vowel-dropped English prose (E-terminated units, like McCormick) put through a
    random substitution; nulls: McCormick's letters shuffled between units.
D   acrostic / initials: unit-initial letters vs. English word-initial shares.

usage: python3 -I test_skeleton.py   -> results/skeleton.json
"""
import json, math, random, re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import all_text, letters

HERE = os.path.dirname(os.path.abspath(__file__))
SP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/fca91c72-6a85-4011-ae8b-950d6002c0f8/scratchpad"
rng = random.Random(1958)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# ---- dictionary ----
WF = []
for line in open(os.path.join(HERE, "data/words60k.txt")):
    w, c = line.split()
    if w.isalpha():
        WF.append((w.upper(), int(c)))
TOP = WF[:20000]

def skel_all(w):      # all vowels removed (Y kept)
    return re.sub("[AEIOU]", "", w)
def skel_init(w):     # initial vowel kept, interior vowels dropped
    return w[0] + re.sub("[AEIOU]", "", w[1:])

SK = collections.Counter()
for w, c in TOP:
    for s in {skel_all(w), skel_init(w)}:
        if s:
            SK[s] += c
SKTOT = sum(SK.values())

# ---- units ----
def units(text, strip="E"):
    out = []
    for chunk in re.split(r"[^A-Z]+", text.upper()):
        if not chunk:
            continue
        parts = re.findall(r"[^E]*E|[^E]+$", chunk)
        for p in parts:
            if strip == "SE" and p.endswith("SE"):
                r = p[:-2]
            elif p.endswith("E"):
                r = p[:-1]
            else:
                r = p
            if r:
                out.append(r)
    return out

MC_TEXT = all_text()
res = {}

# ---- C1 ----
def match_rate(roots, minlen):
    rs = [r for r in roots if len(r) >= minlen]
    return sum(r in SK for r in rs) / max(1, len(rs)), len(rs)

def null_roots(roots):
    pool = "".join(roots)
    lens = [len(r) for r in roots]
    out, pl = [], list(pool)
    rng.shuffle(pl)
    k = 0
    for L in lens:
        out.append("".join(pl[k:k + L])); k += L
    return out

C1 = []
for strip in ("E", "SE"):
    roots = units(MC_TEXT, strip)
    for minlen in (2, 3, 4):
        obs, nr = match_rate(roots, minlen)
        nulls = [match_rate(null_roots(roots), minlen)[0] for _ in range(2000)]
        mu = sum(nulls) / len(nulls); sd = (sum((x - mu) ** 2 for x in nulls) / len(nulls)) ** 0.5
        p = sum(x >= obs for x in nulls) / len(nulls)
        matched = sorted({r for r in roots if len(r) >= minlen and r in SK})
        C1.append({"strip": strip, "minlen": minlen, "roots": nr, "observed": round(obs, 3),
                   "null_mean": round(mu, 3), "null_sd": round(sd, 3), "z": round((obs - mu) / sd, 2) if sd else None,
                   "p_null_ge": p, "matched_roots": matched})
        print("C1", strip, minlen, nr, round(obs, 3), round(mu, 3), round((obs - mu) / sd, 2) if sd else None, p, flush=True)
res["C1_skeleton_match"] = C1

# ---- C2 ----
prose = re.sub(r"[^A-Z ]", "", re.sub(r"\s+", " ", open(SP + "/prose.txt", errors="ignore").read().upper()))
subs = re.sub(r"[^A-Z ]", "", re.sub(r"\s+", " ", open(SP + "/subs.txt", errors="ignore").read()[:3000000].upper()))
def cons_profile(s):
    c = collections.Counter(x for x in s if x in A and x not in "AEIOU")
    n = sum(c.values())
    return {k: c[k] / n for k in A if k not in "AEIOU"}
mc_c = cons_profile(letters(MC_TEXT))
en_c = cons_profile(" ".join(skel_all(w) for w in subs.split()))
keys = sorted(mc_c)
def ranks(d):
    order = sorted(keys, key=lambda k: -d[k])
    return {k: i for i, k in enumerate(order)}
r1, r2 = ranks(mc_c), ranks(en_c)
nk = len(keys)
rho = 1 - 6 * sum((r1[k] - r2[k]) ** 2 for k in keys) / (nk * (nk * nk - 1))
misfit = sorted(keys, key=lambda k: -abs(mc_c[k] - en_c[k]))[:8]
res["C2_consonants"] = {"spearman_rho": round(rho, 3),
                        "mc": {k: round(mc_c[k], 4) for k in keys}, "english_skeleton": {k: round(en_c[k], 4) for k in keys},
                        "biggest_misfits": [(k, round(mc_c[k], 3), round(en_c[k], 3)) for k in misfit]}
print("C2 rho", round(rho, 3), [(k, round(mc_c[k], 3), round(en_c[k], 3)) for k in misfit], flush=True)

# ---- C3: substitution + skeleton dictionary ----
UNK = math.log10(1e-9)
def root_score(r):
    c = SK.get(r)
    return math.log10(c / SKTOT) if c else UNK * (0.5 + 0.25 * len(r))

def sa_skeleton(roots, iters=60000, restarts=6):
    """key: permutation applied to every letter of every root."""
    best_all = (-1e18, None)
    syms = sorted(set("".join(roots)))
    cnt = collections.Counter(roots)
    uroots = list(cnt)
    for _ in range(restarts):
        key = {s: c for s, c in zip(syms, rng.sample(A, len(syms)))}
        def total(k):
            return sum(cnt[u] * root_score("".join(k[x] for x in u)) for u in uroots)
        cur = total(key); best = (cur, dict(key))
        for it in range(iters):
            T = 3.0 * (0.02 / 3.0) ** (it / iters)
            a = rng.choice(syms)
            if rng.random() < 0.5:
                b = rng.choice(syms)
                key[a], key[b] = key[b], key[a]
                undo = ("swap", a, b)
            else:
                old = key[a]
                newc = rng.choice(A)
                holder = [s for s in syms if key[s] == newc]
                if holder:
                    key[holder[0]] = old
                key[a] = newc
                undo = ("set", a, old, holder[0] if holder else None, newc)
            sc = total(key)
            if sc >= cur or rng.random() < math.exp((sc - cur) / T):
                cur = sc
                if cur > best[0]:
                    best = (cur, dict(key))
            else:
                if undo[0] == "swap":
                    key[undo[1]], key[undo[2]] = key[undo[2]], key[undo[1]]
                else:
                    _, a, old, h, newc = undo
                    key[a] = old
                    if h:
                        key[h] = newc
        if best[0] > best_all[0]:
            best_all = best
    sc, key = best_all
    dec = ["".join(key[x] for x in r) for r in roots]
    hit = sum(d in SK for d in dec) / len(dec)
    return sc / len(roots), hit, key, dec

WORDS = prose.split()
FW = {"THE", "OF", "AND", "TO", "A", "IN", "IS", "WAS", "THAT", "FOR", "IT", "WITH", "AS", "HE", "I"}
def control_roots(nroots):
    while True:
        i = rng.randrange(len(WORDS) - 400)
        ws = WORDS[i:i + nroots * 2]
        if sum(w in FW for w in ws) >= 0.25 * len(ws):
            rs = [skel_init(w) for w in ws]
            rs = [r for r in rs if r][:nroots]
            perm = dict(zip(A, rng.sample(A, 26)))
            return ["".join(perm[x] for x in r) for r in rs], rs, perm

roots = units(MC_TEXT, "E")
C3 = []
sc, hit, key, dec = sa_skeleton(roots)
C3.append({"test": "McCormick unit roots (final E dropped)", "kind": "test", "n": len(roots), "score_per_root": round(sc, 3), "dict_hit_rate": round(hit, 3)})
print("C3 MC", round(sc, 3), round(hit, 3), flush=True)
roots_se = units(MC_TEXT, "SE")
sc, hit, key, dec = sa_skeleton(roots_se)
C3.append({"test": "McCormick unit roots (final SE dropped)", "kind": "test", "n": len(roots_se), "score_per_root": round(sc, 3), "dict_hit_rate": round(hit, 3)})
print("C3 MC-SE", round(sc, 3), round(hit, 3), flush=True)
for i in range(2):
    ct, truth, perm = control_roots(len(roots))
    sc, hit, key, dec = sa_skeleton(ct)
    acc = sum(a == b for a, b in zip(dec, truth)) / len(truth)
    C3.append({"test": f"control: vowel-dropped English + substitution #{i+1}", "kind": "control", "n": len(ct),
               "score_per_root": round(sc, 3), "dict_hit_rate": round(hit, 3), "root_accuracy": round(acc, 3)})
    print("C3 control", round(sc, 3), round(hit, 3), round(acc, 3), flush=True)
for i in range(3):
    sc, hit, key, dec = sa_skeleton(null_roots(roots))
    C3.append({"test": f"null: McCormick letters reshuffled between roots #{i+1}", "kind": "null", "n": len(roots),
               "score_per_root": round(sc, 3), "dict_hit_rate": round(hit, 3)})
    print("C3 null", round(sc, 3), round(hit, 3), flush=True)
res["C3_substituted_skeletons"] = C3

# ---- D: initials ----
ini_en = collections.Counter(w[0] for w in subs.split() if w)
ne = sum(ini_en.values())
uni = units(MC_TEXT, "E")
ini_mc = collections.Counter(u[0] for u in uni)
nm = sum(ini_mc.values())
chi = sum((ini_mc[k] - nm * ini_en[k] / ne) ** 2 / (nm * ini_en[k] / ne) for k in A if ini_en[k])
res["D_initials"] = {"units": nm, "chi2_vs_english_initials_25df": round(chi, 1),
                     "mc_top": ini_mc.most_common(10),
                     "english_top": [(k, round(v / ne, 3)) for k, v in ini_en.most_common(10)]}
print("D chi2", round(chi, 1), ini_mc.most_common(10), flush=True)

os.makedirs("results", exist_ok=True)
json.dump(res, open("results/skeleton.json", "w"), indent=1)
