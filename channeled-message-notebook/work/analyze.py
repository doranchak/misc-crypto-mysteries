"""Statistics and cipher checks for the notebook text. Writes results.json.

Run with /opt/homebrew/bin/python3.11 analyze.py  (about a minute).
"""
import json, math, os, random, re, string
from collections import Counter
from text import TEXT, TABLE, SENTENCES
from reading import R

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "..", "..", "random-email-i-received", "work", "en_corpus.txt")
WORDS = os.path.join(HERE, "..", "..", "random-email-i-received", "work", "words_top50k.txt")
A = string.ascii_uppercase
random.seed(1)

# ---------- English models ----------
raw = open(CORPUS).read().upper()
words = [w for w in re.findall(r"[A-Z]+", raw) if len(w) <= 20 and not re.search(r"(.)\1{3,}", w)]
corp = " ".join(words)
eng_freq = Counter(c for c in corp if c != " ")
tot = sum(eng_freq.values())
ENG = {c: eng_freq[c] / tot for c in A}
# word-aware quadgrams (space = word boundary), Jelinek-Mercer smoothing of 1-4 grams
ALPH = A + " "
ng = [Counter() for _ in range(5)]
s = " " + corp + " "
for n in range(1, 5):
    for i in range(len(s) - n + 1):
        ng[n][s[i:i+n]] += 1
LAM = [0.1, 0.2, 0.3, 0.4]
def p_cond(ctx, ch):
    p = ng[1][ch] / len(s) if ng[1][ch] else 1e-6
    for k, lam in zip(range(1, 4), LAM[1:]):
        c = ctx[-k:]
        den = ng[k][c]
        if den:
            p = (1 - lam) * p + lam * ng[k+1][c + ch] / den
    return p
QCACHE = {}
def lp(ctx, ch):
    key = ctx[-3:] + ch
    v = QCACHE.get(key)
    if v is None:
        v = QCACHE[key] = math.log(p_cond(ctx[-3:].rjust(3), ch))
    return v
def score(txt):
    t = " " + txt + " "
    return sum(lp(t[max(0, i-3):i], t[i]) for i in range(1, len(t))) / (len(t) - 1)

wl = [w.strip().upper() for w in open(WORDS) if w.strip().isalpha()]
DICT = set(w for w in wl[:20000] if len(w) >= 3) | {"A", "I"}

# ---------- token classes ----------
toks = [t for r in R for t in r]
cls_tok = Counter(t[1] for t in toks)
cls_let = Counter()
for t in toks: cls_let[t[1]] += len(t[0])
S_tokens = [t[0] for t in toks if t[1] == "S"]
PW_tokens = [t[0] for t in toks if t[1] in "PW"]
S_letters = "".join(S_tokens)
PW_letters = "".join(PW_tokens)
all_letters = "".join(c for c in TEXT if c.isalpha())

def freq(letters):
    c = Counter(letters); n = len(letters)
    return {ch: c[ch] / n for ch in A}
def ioc(letters):
    c = Counter(letters); n = len(letters)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
fS, fPW, fAll = freq(S_letters), freq(PW_letters), freq(all_letters)
PHX = set("PHOENIX")
def share(letters, st): return sum(1 for c in letters if c in st) / len(letters)

table_letters = "".join(c for row in TABLE for c in "".join(row))
res = {
  "n_letters": len(all_letters), "n_tokens": len(toks), "n_sentences": len(SENTENCES),
  "class_tokens": cls_tok, "class_letters": cls_let,
  "freq_S": fS, "freq_PW": fPW, "freq_all": fAll, "freq_eng": ENG,
  "freq_table": freq(table_letters), "n_table_letters": len(table_letters),
  "ioc": {"S": ioc(S_letters), "PW": ioc(PW_letters), "all": ioc(all_letters), "table": ioc(table_letters),
          "eng": sum(v*v for v in ENG.values()), "uniform": 1/26},
  "phoenix_share": {"S": share(S_letters, PHX), "PW": share(PW_letters, PHX), "eng": sum(ENG[c] for c in PHX),
                     "table": share(table_letters, PHX)},
  "x_share": {"S": fS["X"], "PW": fPW["X"], "eng": ENG["X"]},
  "kvx_share": {"S": sum(fS[c] for c in "KVX"), "PW": sum(fPW[c] for c in "KVX"), "eng": sum(ENG[c] for c in "KVX"),
                "table": share(table_letters, set("KVX"))},
  "vowel_share": {"S": share(S_letters, set("AEIOU")), "PW": share(PW_letters, set("AEIOU")), "eng": sum(ENG[c] for c in "AEIOU")},
}

# letters never used anywhere
res["unused_letters"] = [c for c in A if c not in all_letters]

# ---------- sorted-profile test: could the strings be a monoalphabetic substitution of English? ----------
def sorted_profile(letters):
    c = Counter(letters); n = len(letters)
    return sorted([c[ch] / n for ch in A], reverse=True)
engsorted = sorted(ENG.values(), reverse=True)
def l1(p, q): return sum(abs(a - b) for a, b in zip(p, q))
obsS = l1(sorted_profile(S_letters), engsorted)
# null: substitution ciphers of real English samples of the same length (word lengths matched)
eng_samples = []
cw = corp.split()
for _ in range(2000):
    i = random.randrange(len(cw) - 200)
    chunk = "".join(cw[i:i+120])[:len(S_letters)]
    eng_samples.append(l1(sorted_profile(chunk), engsorted))
eng_samples.sort()
res["sorted_profile"] = {"S_L1": obsS, "eng_L1_median": eng_samples[1000], "eng_L1_p99": eng_samples[1980],
                         "eng_L1_max": eng_samples[-1], "frac_eng_ge_obs": sum(x >= obsS for x in eng_samples) / 2000,
                         "S_top6": [ (ch, round(v,4)) for ch, v in sorted(fS.items(), key=lambda kv: -kv[1])[:8]]}

# ---------- dictionary coverage of the strings under simple keyless transforms ----------
def words_hit(tokens):
    return sum(1 for w in tokens if len(w) >= 3 and w in DICT)
def caesar(w, k): return "".join(A[(A.index(c) + k) % 26] for c in w)
def atbash(w): return "".join(A[25 - A.index(c)] for c in w)
S3 = [w for w in S_tokens if len(w) >= 3]
keyless = []
for k in range(26):
    keyless.append({"name": f"Caesar +{k}", "hits": words_hit([caesar(w, k) for w in S3]),
                    "score": score(" ".join(caesar(w, k) for w in S_tokens))})
keyless.append({"name": "Atbash", "hits": words_hit([atbash(w) for w in S3]), "score": score(" ".join(atbash(w) for w in S_tokens))})
keyless.append({"name": "each string reversed", "hits": words_hit([w[::-1] for w in S3]), "score": score(" ".join(w[::-1] for w in S_tokens))})
res["keyless"] = keyless
res["n_S3"] = len(S3)
res["S3_hits_identity"] = [w for w in S3 if w in DICT]

# ---------- Vigenère / Beaufort with the table as key ----------
cells = [c for row in TABLE for c in row if c]
keys = {}
for c in cells: keys[f"cell {c}"] = c
for i, row in enumerate(TABLE): keys[f"row {i+1}"] = "".join(row)
keys["table, rows"] = "".join("".join(r) for r in TABLE)
cols = ["".join(TABLE[r][c] for r in range(len(TABLE))) for c in range(4)]
keys["table, columns"] = "".join(cols)
for i, c in enumerate(cols): keys[f"column {i+1}"] = c
def vig(txt, key, mode):
    out = []; j = 0
    for ch in txt:
        if ch == " ": out.append(" "); continue
        k = A.index(key[j % len(key)]); x = A.index(ch)
        out.append(A[(x - k) % 26] if mode == "vig" else A[(k - x) % 26] if mode == "beau" else A[(x + k) % 26])
        j += 1
    return "".join(out)
whole = " ".join(s for s in SENTENCES)          # whole text, word breaks kept
strings_only = " ".join(S_tokens)
vrows = []
for name, key in keys.items():
    for mode in ("vig", "beau", "vartab"):
        for target, txt in (("whole text", whole), ("strings only", strings_only)):
            out = vig(txt, key, mode)
            toks_o = out.split()
            vrows.append({"key": name, "keytext": key, "mode": mode, "target": target,
                          "score": score(out), "hits": words_hit([w for w in toks_o if len(w) >= 3]),
                          "sample": out[:70]})
# null: random keys of matching lengths
null = {"whole text": [], "strings only": []}
for _ in range(300):
    L = random.choice([len(k) for k in keys.values()])
    key = "".join(random.choice(A) for _ in range(L))
    for target, txt in (("whole text", whole), ("strings only", strings_only)):
        null[target].append(score(vig(txt, key, random.choice(("vig", "beau", "vartab")))))
res["vig_table"] = sorted(vrows, key=lambda r: -r["score"])[:12]
res["vig_table_n"] = len(vrows)
res["vig_null"] = {t: {"max": max(v), "mean": sum(v)/len(v)} for t, v in null.items()}
res["score_identity"] = {"whole text": score(whole), "strings only": score(strings_only),
                         "readable sentences": score(" ".join(SENTENCES[i-1] for i in (17, 20, 22, 24)))}

# ---------- free substitution solver on the strings vs shuffled-letter nulls ----------
def solve_sub(tokens, iters=6000, restarts=4, rng=random):
    txt = " ".join(tokens)
    best_all = (-1e9, None)
    for _ in range(restarts):
        key = list(A); rng.shuffle(key)
        def dec(k): 
            m = dict(zip(A, k)); return "".join(m.get(c, c) for c in txt)
        cur = score(dec(key)); T0 = 0.12 * 0.15
        for it in range(iters):
            i, j = rng.sample(range(26), 2)
            key[i], key[j] = key[j], key[i]
            sc = score(dec(key))
            T = T0 * (1 - it / iters) + 1e-4
            if sc >= cur or rng.random() < math.exp((sc - cur) / T):
                cur = sc
            else:
                key[i], key[j] = key[j], key[i]
        if cur > best_all[0]: best_all = (cur, dec(key))
    return best_all
real = solve_sub(S_tokens)
nulls = []
for t in range(10):
    letters = list(S_letters); random.shuffle(letters); it = iter(letters)
    sh = ["".join(next(it) for _ in w) for w in S_tokens]
    nulls.append(solve_sub(sh)[0])
# planted controls: English prose cut to the strings' exact word lengths, randomly substituted
def prose_chunk(nletters):
    while True:
        i = random.randrange(len(cw) - 400)
        ch = cw[i:i+150]
        if sum(1 for a, b in zip(ch, ch[1:]) if a <= b) > 0.75 * len(ch):   # skip alphabetical word lists
            continue
        letters = "".join(ch)
        it = iter(letters)
        return ["".join(next(it) for _ in w) for w in S_tokens]
controls = []
for t in range(3):
    plain = prose_chunk(len(S_letters))
    perm = list(A); random.shuffle(perm); m = dict(zip(A, perm))
    ct = ["".join(m[c] for c in w) for w in plain]
    sc, out = solve_sub(ct)
    acc = sum(a == b for a, b in zip(out.replace(" ", ""), "".join(plain))) / len(S_letters)
    controls.append({"score": sc, "plain_score": score(" ".join(plain)), "letters_right": acc,
                     "plain": " ".join(plain)[:120], "solved": out[:120]})
res["sub_solver"] = {"real_score": real[0], "real_text": real[1][:160], "null_scores": nulls, "controls": controls}
# ---------- structure facts ----------
res["structure"] = {
  "mirror_5": SENTENCES[4], "repeat_8": SENTENCES[7],
  "phoenix_like": [w for w in S_tokens if len(set(w) & PHX) >= 4 and ("X" in w)],
}
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=lambda o: dict(o))
print(json.dumps({k: res[k] for k in ("class_tokens","class_letters","ioc","phoenix_share","x_share","kvx_share","vowel_share","unused_letters","sorted_profile","score_identity","vig_null","sub_solver","structure")}, indent=1, default=lambda o: dict(o)))
print("keyless best:", sorted(keyless, key=lambda r: -r["hits"])[:4])
print("identity S3 hits:", res["S3_hits_identity"])
for r in res["vig_table"][:6]: print(r)
