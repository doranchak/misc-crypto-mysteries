"""Statistics and cipher battery for the r/codes q39xko spam-email letter block.

Run: /opt/homebrew/bin/python3.11 analyze.py   (writes results.json next to this file)

Every attack is run three ways:
  * on the email text,
  * on uniform random letters of the same length (null: what "best score" chance gives),
  * on English text enciphered with a random key (control: shows the attack works at this length).
"""
import json, math, os, re, sys, time
from collections import Counter
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from samples import SAMPLES, OURS, OTHER_VARIANTS

RNG = np.random.default_rng(20211007)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
t0 = time.time()

def log(*a):
    print(f"[{time.time()-t0:6.1f}s]", *a, flush=True)

def letters(s):
    return re.sub(r"[^A-Z]", "", s.upper())

def to_idx(s):
    return np.frombuffer(letters(s).encode(), dtype=np.uint8).astype(np.int64) - 65

def to_str(a):
    return "".join(A[int(x)] for x in a)

# ---------------------------------------------------------------- English model
from corpus import load_clean
corpus_words = load_clean()
corpus = to_idx(" ".join(corpus_words))
log("corpus letters", len(corpus), "words", len(corpus_words))

q = corpus[:-3] * 17576 + corpus[1:-2] * 676 + corpus[2:-1] * 26 + corpus[3:]
qc = np.bincount(q, minlength=26**4).astype(np.float64)
QLOG = np.log10((qc + 0.01) / (qc.sum() + 0.01 * 26**4))   # smoothed quadgram log10 probs
EN_FREQ = np.bincount(corpus, minlength=26) / len(corpus)

def qscore(x):
    """mean log10 quadgram probability of an index array (or rows of a 2-D array)."""
    x = np.asarray(x)
    if x.ndim == 1:
        return float(QLOG[x[:-3] * 17576 + x[1:-2] * 676 + x[2:-1] * 26 + x[3:]].mean())
    return QLOG[x[:, :-3] * 17576 + x[:, 1:-2] * 676 + x[:, 2:-1] * 26 + x[:, 3:]].mean(axis=1)

def english_window(n):
    i = int(RNG.integers(0, len(corpus) - n))
    return corpus[i:i + n].copy()

def rand_text(n):
    return RNG.integers(0, 26, n)

def ic(x):
    c = np.bincount(x, minlength=26)
    n = len(x)
    return float((c * (c - 1)).sum() / (n * (n - 1)))

C = to_idx(OURS)
N = len(C)
R = {}   # results

# ---------------------------------------------------------------- 1. samples & template
samp_rows = []
pool_letters = []
pool_wordlens = []
for s in SAMPLES:
    lines = s["text"].split("\n")
    words = s["text"].split()
    x = to_idx(s["text"])
    row = dict(id=s["id"], who=s["who"], where=s["where"], date=s["date"], url=s["url"],
               attachment=s["attachment"], pool=s["pool"], text=s["text"],
               n_letters=len(x), n_words=len(words), n_lines=len(lines),
               words_per_line=[len(l.split()) for l in lines],
               word_lengths=[len(w) for w in words], ic=round(ic(x), 4),
               missing="".join(ch for ch in A if ch not in letters(s["text"])))
    samp_rows.append(row)
    if s["pool"]:
        pool_letters.append(x)
        pool_wordlens += [len(w) for w in words]
R["samples"] = samp_rows
P = np.concatenate(pool_letters)
pc = np.bincount(P, minlength=26)
oc = np.bincount(C, minlength=26)
R["ours_counts"] = oc.tolist()
R["pool_counts"] = pc.tolist()
R["en_freq"] = EN_FREQ.round(5).tolist()
R["pool_n"] = int(len(P))
R["pool_samples"] = int(sum(s["pool"] for s in SAMPLES))

chi_u = stats.chisquare(pc)
chi_e = stats.chisquare(pc, EN_FREQ * len(P))
chi_u_ours = stats.chisquare(oc)
chi_e_ours = stats.chisquare(oc, EN_FREQ * N)
R["chi"] = dict(pool_uniform=[float(chi_u.statistic), float(chi_u.pvalue)],
                pool_english=[float(chi_e.statistic), float(chi_e.pvalue)],
                ours_uniform=[float(chi_u_ours.statistic), float(chi_u_ours.pvalue)],
                ours_english=[float(chi_e_ours.statistic), float(chi_e_ours.pvalue)])
log("chi", R["chi"])

wl = Counter(pool_wordlens)
R["pool_wordlen_counts"] = {k: wl[k] for k in sorted(wl)}
wl_chi = stats.chisquare([wl[5], wl[6], wl[7]])
R["wordlen_uniform_chi"] = [float(wl_chi.statistic), float(wl_chi.pvalue)]
en_len = Counter(len(w) for w in corpus_words)
tot = sum(en_len.values())
f57 = sum(en_len[k] for k in (5, 6, 7)) / tot
R["english_len_dist"] = {k: en_len[k] / tot for k in range(1, 16)}
R["english_frac_5to7"] = f57
R["p_all17_5to7_english"] = f57 ** 17
R["p_pool_5to7_english"] = f57 ** len(pool_wordlens)
R["pool_words"] = len(pool_wordlens)
log("word lengths", dict(wl), "english frac 5-7", round(f57, 3))


# ---------------------------------------------------------------- 1b. generator fingerprint: no M, no 9
allsrc = [dict(group="template", who=s["who"], text=s["text"]) for s in SAMPLES] + \
         [dict(group="variant", who=s["who"], text=s["text"]) for s in OTHER_VARIANTS]
letc = Counter(ch for s in allsrc for ch in s["text"] if "A" <= ch <= "Z")
digc = Counter(ch for s in allsrc for ch in s["text"] if ch.isdigit())
nL, nD = sum(letc.values()), sum(digc.values())
R["fingerprint"] = dict(
    letters_total=nL, digits_total=nD, M=letc["M"], nine=digc["9"],
    p_no_M=(25 / 26) ** nL, p_no_9=0.9 ** nD,
    letter_counts=[letc[ch] for ch in A], digit_counts=[digc[str(d)] for d in range(10)],
    sources=[dict(group=s["group"], who=s["who"], letters=sum(1 for ch in s["text"] if "A" <= ch <= "Z"),
                  digits=sum(1 for ch in s["text"] if ch.isdigit()), M=s["text"].count("M"), nine=s["text"].count("9"))
             for s in allsrc],
    ours_lr=(26 / 25) ** N, ours_p_no_M=(25 / 26) ** N)
pc25 = np.delete(pc, A.index("M"))
c25 = stats.chisquare(pc25)
R["chi"]["pool_uniform25"] = [float(c25.statistic), float(c25.pvalue)]
dg = np.array([digc[str(d)] for d in range(9)])
c9 = stats.chisquare(dg)
R["fingerprint"]["digits_0to8_chi"] = [float(c9.statistic), float(c9.pvalue)]
log("fingerprint", {k: v for k, v in R["fingerprint"].items() if k not in ("sources",)}, "chi25", R["chi"]["pool_uniform25"])

# ---------------------------------------------------------------- 2. IC null distributions
def ic_dist(gen, n, reps=20000):
    return np.array([ic(gen(n)) for _ in range(reps)])

ic_en = ic_dist(english_window, N)
ic_rand = ic_dist(rand_text, N)
R["ic"] = dict(ours=ic(C), en_mean=float(ic_en.mean()), en_sd=float(ic_en.std()),
               en_p_le=float((ic_en <= ic(C)).mean()),
               rand_mean=float(ic_rand.mean()), rand_sd=float(ic_rand.std()),
               rand_p_ge=float((ic_rand >= ic(C)).mean()),
               en_hist=np.histogram(ic_en, bins=40, range=(0.02, 0.10))[0].tolist(),
               rand_hist=np.histogram(ic_rand, bins=40, range=(0.02, 0.10))[0].tolist(),
               pool=ic(P), pool_n=int(len(P)))
ic_pool_rand = ic_dist(rand_text, len(P), 5000)
R["ic"]["uniform25"] = 1 / 25
R["ic"]["pool_rand_mean"] = float(ic_pool_rand.mean())
R["ic"]["pool_rand_sd"] = float(ic_pool_rand.std())
R["ic"]["pool_rand_p_ge"] = float((ic_pool_rand >= ic(P)).mean())
log("IC", round(ic(C), 4), "en", round(ic_en.mean(), 4), "rand", round(ic_rand.mean(), 4), "pool", round(ic(P), 4))

# doubled letters (inside words), random expectation
def doubles(text):
    return sum(1 for w in text.split() for a, b in zip(w, w[1:]) if a == b)
pairs_in_words = sum(len(w) - 1 for s in SAMPLES if s["pool"] for w in s["text"].split())
R["doubles"] = dict(ours=doubles(OURS), ours_pairs=sum(len(w) - 1 for w in OURS.split()),
                    pool=sum(doubles(s["text"]) for s in SAMPLES if s["pool"]), pool_pairs=pairs_in_words)

# ---------------------------------------------------------------- 3. keyboard-typing test
# (hand-mashed text alternates hands far more than chance; a software generator does not)
LEFT = set("QWERTASDFGZXCVB")
def alternation(text):
    ws = text.split()
    return sum(1 for w in ws for a, b in zip(w, w[1:]) if (a in LEFT) != (b in LEFT)), sum(len(w) - 1 for w in ws)
alt, altn = alternation(OURS)
sh = []
lt = list(letters(OURS))
for _ in range(20000):
    RNG.shuffle(lt)
    s = "".join(lt)
    # re-cut at the same word lengths
    out, i = [], 0
    for w in OURS.split():
        out.append(s[i:i + len(w)]); i += len(w)
    sh.append(alternation(" ".join(out))[0])
sh = np.array(sh)
R["alternation"] = dict(ours=alt, pairs=altn, shuffle_mean=float(sh.mean()), shuffle_sd=float(sh.std()),
                        p_ge=float((sh >= alt).mean()))
log("alternation", R["alternation"])

# ---------------------------------------------------------------- 4. extractions (shown, not scored)
ws = OURS.split()
R["extractions"] = {
    "first letters of words": "".join(w[0] for w in ws),
    "last letters of words": "".join(w[-1] for w in ws),
    "reversed": letters(OURS)[::-1],
    "every 2nd letter": letters(OURS)[::2],
    "every 3rd letter": letters(OURS)[::3],
    "ROT13": letters(OURS).translate(str.maketrans(A, A[13:] + A[:13])),
    "Atbash": letters(OURS).translate(str.maketrans(A, A[::-1])),
}

# ---------------------------------------------------------------- 5. Caesar / affine / Atbash
def affine_all(x):
    best = []
    for a in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]:
        ainv = pow(a, -1, 26)
        for b in range(26):
            best.append(((ainv * (x - b)) % 26, a, b))
    sc = qscore(np.array([p for p, _, _ in best]))
    i = int(np.argmax(sc))
    return float(sc[i]), best[i][1], best[i][2], to_str(best[i][0])

def null_and_control(fn, enc, reps_null=200, reps_ctl=100, n=N):
    """fn(x)-> (score, ...);  enc(plain)-> cipher.  Returns null scores, control scores, control 'solved' flags."""
    nulls = np.array([fn(rand_text(n))[0] for _ in range(reps_null)])
    ctl = []
    for _ in range(reps_ctl):
        p = english_window(n)
        ctl.append(fn(enc(p))[0])
    return nulls, np.array(ctl)

def summarize(name, ours_score, nulls, ctl, extra=None):
    d = dict(name=name, ours=float(ours_score),
             null_mean=float(nulls.mean()), null_sd=float(nulls.std()), null_max=float(nulls.max()),
             null_p_ge=float((nulls >= ours_score).mean()),
             ctl_mean=float(ctl.mean()), ctl_min=float(ctl.min()), ctl_sd=float(ctl.std()))
    if extra:
        d.update(extra)
    log(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if k != "best"})
    return d

ATTACKS = []
s, a_, b_, txt = affine_all(C)
nulls, ctl = null_and_control(affine_all, lambda p: (int(RNG.choice([1,3,5,7,9,11,15,17,19,21,23,25])) * p + int(RNG.integers(26))) % 26)
ATTACKS.append(summarize("Caesar, Atbash and all 312 affine keys", s, nulls, ctl,
                         dict(best=f"a={a_}, b={b_}: {txt}", keys=312)))
R["english_qscore"] = dict(mean=float(np.mean([qscore(english_window(N)) for _ in range(500)])))
R["random_qscore"] = dict(mean=float(np.mean([qscore(rand_text(N)) for _ in range(500)])))
log("qscore english", R["english_qscore"], "random", R["random_qscore"])

# ---------------------------------------------------------------- 6. periodic polyalphabetic, hill-climbed keys
def dec_cols(x, p, variant):
    """returns function (col j, shift k) -> plaintext indices of positions j, j+p, ..."""
    def f(j, ks):
        c = x[j::p][None, :]
        ks = np.asarray(ks)[:, None]
        if variant == "vig":   return (c - ks) % 26
        if variant == "beau":  return (ks - c) % 26
        if variant == "var":   return (c + ks) % 26
    return f

def plain_autokey_cols(x, p):
    # plaintext autokey with primer length p: P[i] = C[i] - K[i], K = primer + plaintext
    def f(j, ks):
        c = x[j::p]
        out = np.zeros((len(ks), len(c)), dtype=np.int64)
        prev = np.asarray(ks)
        for t in range(len(c)):
            out[:, t] = (c[t] - prev) % 26
            prev = out[:, t]
        return out
    return f

def climb(x, p, colfn, sweeps=6):
    """coordinate-ascent on the key with quadgram score; start from best chi-square shift per column."""
    n = len(x)
    key = np.zeros(p, dtype=np.int64)
    plain = np.zeros(n, dtype=np.int64)
    ks = np.arange(26)
    for j in range(p):
        cand = colfn(j, ks)                                   # 26 x len(col)
        cnt = np.stack([np.bincount(r, minlength=26) for r in cand])
        chi = ((cnt - EN_FREQ * cand.shape[1]) ** 2 / (EN_FREQ * cand.shape[1])).sum(1)
        key[j] = int(np.argmin(chi))
        plain[j::p] = cand[key[j]]
    best = qscore(plain)
    for _ in range(sweeps):
        improved = False
        for j in range(p):
            cand = colfn(j, ks)
            trial = np.repeat(plain[None, :], 26, axis=0)
            trial[:, j::p] = cand
            sc = qscore(trial)
            k = int(np.argmax(sc))
            if sc[k] > best + 1e-12:
                best, key[j] = float(sc[k]), k
                plain = trial[k].copy()
                improved = True
        if not improved:
            break
    return best, key, plain

def multi_start(x, p, colfn, starts=3):
    best = climb(x, p, colfn)
    for _ in range(starts - 1):
        # random restart: random key then climb from it
        n = len(x)
        key = RNG.integers(0, 26, p)
        plain = np.zeros(n, dtype=np.int64)
        for j in range(p):
            plain[j::p] = colfn(j, [key[j]])[0]
        cur = qscore(plain)
        ks = np.arange(26)
        for _ in range(6):
            imp = False
            for j in range(p):
                trial = np.repeat(plain[None, :], 26, axis=0)
                trial[:, j::p] = colfn(j, ks)
                sc = qscore(trial)
                k = int(np.argmax(sc))
                if sc[k] > cur + 1e-12:
                    cur, key[j], plain, imp = float(sc[k]), k, trial[k].copy(), True
            if not imp:
                break
        if cur > best[0]:
            best = (cur, key.copy(), plain.copy())
    return best

def enc_periodic(p_txt, key, variant):
    k = np.resize(key, len(p_txt))
    if variant == "vig":  return (p_txt + k) % 26
    if variant == "beau": return (k - p_txt) % 26
    if variant == "var":  return (p_txt - k) % 26

def enc_plain_autokey(p_txt, primer):
    k = np.concatenate([primer, p_txt])[:len(p_txt)]
    return (p_txt + k) % 26

PERIODS = list(range(1, 21))
VARIANTS = [("vig", "Vigenère"), ("beau", "Beaufort"), ("var", "Variant Beaufort"), ("pak", "Plaintext autokey")]
NULL_REPS, CTL_REPS = 200, 50
period_scan = {}
for v, vname in VARIANTS:
    rows = []
    for p in PERIODS:
        mk = (lambda x, p=p, v=v: plain_autokey_cols(x, p) if v == "pak" else dec_cols(x, p, v))
        s, key, plain = multi_start(C, p, mk(C))
        nulls = np.array([multi_start(y, p, mk(y))[0] for y in (rand_text(N) for _ in range(NULL_REPS))])
        ctl, solved = [], 0
        for _ in range(CTL_REPS):
            pt = english_window(N)
            kk = RNG.integers(0, 26, p)
            ct = enc_plain_autokey(pt, kk) if v == "pak" else enc_periodic(pt, kk, v)
            cs, ck, cp = multi_start(ct, p, mk(ct))
            ctl.append(cs)
            solved += int((cp == pt).mean() >= 0.8)
        ctl = np.array(ctl)
        rows.append(dict(p=p, ours=s, key=to_str(key), plain=to_str(plain),
                         null_mean=float(nulls.mean()), null_sd=float(nulls.std()),
                         null_max=float(nulls.max()), null_p_ge=float((nulls >= s).mean()),
                         ctl_mean=float(ctl.mean()), ctl_min=float(ctl.min()), ctl_solved=solved / CTL_REPS))
        log(vname, p, round(s, 3), "null", round(nulls.mean(), 3), "+-", round(nulls.std(), 3),
            "p>=", round(rows[-1]["null_p_ge"], 2), "ctl", round(ctl.mean(), 3), "solved", solved, "/", CTL_REPS)
    period_scan[v] = dict(name=vname, rows=rows)
R["period_scan"] = period_scan
R["period_scan_reps"] = dict(null=NULL_REPS, control=CTL_REPS)

# ciphertext autokey: P[i] = C[i] - C[i-L] for i >= L (no key needed past the primer)
cak = []
for L in range(1, 21):
    pt = (C[L:] - C[:-L]) % 26
    pt2 = (C[:-L] - C[L:]) % 26   # Beaufort-style sign
    s1, s2 = qscore(pt), qscore(pt2)
    nul = np.array([max(qscore((y[L:] - y[:-L]) % 26), qscore((y[:-L] - y[L:]) % 26)) for y in (rand_text(N) for _ in range(300))])
    cak.append(dict(L=L, ours=max(s1, s2), null_mean=float(nul.mean()), null_sd=float(nul.std()),
                    null_p_ge=float((nul >= max(s1, s2)).mean()), plain=to_str(pt if s1 >= s2 else pt2)))
R["ciphertext_autokey"] = cak
log("ciphertext autokey best p", min(r["null_p_ge"] for r in cak))

# ---------------------------------------------------------------- 7. dictionary keys
words = [w.strip().upper() for w in open(os.path.join(HERE, "words_top50k.txt"))]
words = [w for w in words if w.isalpha() and 3 <= len(w) <= 14]
THEMED = ["ELON", "MUSK", "ELONMUSK", "MUSKELON", "OPEN", "ELONMUSKOPEN", "OPENII", "II", "BITCOIN", "BTC",
          "TESLA", "SPACEX", "DOGE", "DOGECOIN", "CRYPTO", "CLUB", "ELONMUSKCLUB", "DONATE", "GIVEAWAY",
          "FREEBITCOIN", "MUTUALAID", "FLAGELLO", "FOLLE", "FLAGELLOFOLLE", "REDDIT", "CODES", "MARS", "SPAM",
          "SCAM", "VIGENERE", "KEY", "SECRET", "PASSWORD", "HTML", "HTM", "ATTACHMENT", "REGISTER", "SIGNUP",
          "PROJECT", "INFO", "PAGE", "BTCDONATVER", "DONATVER", "TWITTER", "NEURALINK", "STARLINK"]
keys = list(dict.fromkeys(THEMED + words))
R["dict_keys"] = len(keys)

def dict_attack(x, keylist, modes=("vig", "beau", "var", "pak")):
    best = (-99, None, None, None)
    n = len(x)
    # group keys by length to vectorize
    bylen = {}
    for k in keylist:
        bylen.setdefault(len(k), []).append(k)
    for L, ks in bylen.items():
        K = np.array([[ord(ch) - 65 for ch in k] for k in ks], dtype=np.int64)
        Kfull = np.tile(K, (1, n // L + 1))[:, :n]
        for m in modes:
            if m == "vig":  pt = (x[None, :] - Kfull) % 26
            elif m == "beau": pt = (Kfull - x[None, :]) % 26
            elif m == "var":  pt = (x[None, :] + Kfull) % 26
            else:
                pt = np.zeros((len(ks), n), dtype=np.int64)
                pt[:, :L] = (x[None, :L] - K) % 26
                for i in range(L, n):
                    pt[:, i] = (x[i] - pt[:, i - L]) % 26
            sc = qscore(pt)
            i = int(np.argmax(sc))
            if sc[i] > best[0]:
                best = (float(sc[i]), ks[i], m, to_str(pt[i]))
    return best

s, k, m, txt = dict_attack(C, keys)
nul = np.array([dict_attack(rand_text(N), keys)[0] for _ in range(12)])
ctl = []
ok = 0
for _ in range(12):
    pt = english_window(N)
    kk = RNG.choice(words[:20000])
    m_ = RNG.choice(["vig", "beau", "var", "pak"])
    kv = np.array([ord(ch) - 65 for ch in kk])
    ct = enc_plain_autokey(pt, kv) if m_ == "pak" else enc_periodic(pt, kv, m_)
    r_ = dict_attack(ct, keys)
    ctl.append(r_[0]); ok += int(r_[1] == kk)
ATTACKS.append(summarize(f"Dictionary keys ({len(keys):,} words incl. ELON, MUSK, BITCOIN…) × Vigenère/Beaufort/Variant/autokey",
                         s, nul, np.array(ctl), dict(best=f"key {k} ({m}): {txt}", ctl_solved=ok / 12, keys=len(keys) * 4)))

# Gronsfeld / numeric keys (the attachment carries the number 3070)
def gron_attack(x, maxd=5):
    best = (-99, None, None)
    n = len(x)
    for L in range(1, maxd + 1):
        K = np.array(np.meshgrid(*[np.arange(10)] * L, indexing="ij")).reshape(L, -1).T
        Kfull = np.tile(K, (1, n // L + 1))[:, :n]
        for sign in (1, -1):
            pt = (x[None, :] - sign * Kfull) % 26
            sc = qscore(pt)
            i = int(np.argmax(sc))
            if sc[i] > best[0]:
                best = (float(sc[i]), "".join(map(str, K[i])) + ("" if sign == 1 else " (subtract)"), to_str(pt[i]))
    return best
s, k, txt = gron_attack(C)
nul = np.array([gron_attack(rand_text(N))[0] for _ in range(12)])
ctl = []
for _ in range(12):
    pt = english_window(N)
    kk = RNG.integers(0, 10, int(RNG.integers(2, 6)))
    ctl.append(gron_attack(enc_periodic(pt, kk, "vig"))[0])
ATTACKS.append(summarize("Gronsfeld (numeric keys of 1–5 digits, incl. 3070), both directions", s, nul, np.array(ctl),
                         dict(best=f"key {k}: {txt}", keys=2 * sum(10 ** L for L in range(1, 6)))))
s3070 = qscore((C - np.resize([3, 0, 7, 0], N)) % 26)
R["key_3070"] = dict(score=s3070, plain=to_str((C - np.resize([3, 0, 7, 0], N)) % 26))

# ---------------------------------------------------------------- 8. Hill 2x2 (all invertible decryption matrices)
mats = np.array(np.meshgrid(*[np.arange(26)] * 4, indexing="ij")).reshape(4, -1).T
det = (mats[:, 0] * mats[:, 3] - mats[:, 1] * mats[:, 2]) % 26
inv = mats[(det % 2 == 1) & (det % 13 != 0)]
R["hill_matrices"] = int(len(inv))
def hill_attack(x):
    x = x[: len(x) // 2 * 2]
    a, b = x[0::2], x[1::2]
    best = (-99, None, None)
    for chunk in np.array_split(inv, 40):
        p1 = (chunk[:, 0:1] * a + chunk[:, 1:2] * b) % 26
        p2 = (chunk[:, 2:3] * a + chunk[:, 3:4] * b) % 26
        pt = np.empty((len(chunk), len(x)), dtype=np.int64)
        pt[:, 0::2], pt[:, 1::2] = p1, p2
        sc = qscore(pt)
        i = int(np.argmax(sc))
        if sc[i] > best[0]:
            best = (float(sc[i]), chunk[i].tolist(), to_str(pt[i]))
    return best
s, mtx, txt = hill_attack(C)
nul = np.array([hill_attack(rand_text(N))[0] for _ in range(10)])
ctl = []
for _ in range(10):
    pt = english_window(N)
    m4 = inv[int(RNG.integers(len(inv)))]
    # encrypt with the inverse of m4 so that m4 is the decryption matrix
    d = int((m4[0] * m4[3] - m4[1] * m4[2]) % 26); di = pow(d, -1, 26)
    e = np.array([m4[3], -m4[1], -m4[2], m4[0]]) * di % 26
    a, b = pt[0::2], pt[1::2]
    ct = np.empty_like(pt); ct[0::2] = (e[0] * a + e[1] * b) % 26; ct[1::2] = (e[2] * a + e[3] * b) % 26
    ctl.append(hill_attack(ct)[0])
ATTACKS.append(summarize(f"Hill cipher 2×2 (all {len(inv):,} invertible matrices)", s, nul, np.array(ctl),
                         dict(best=f"decrypt matrix {mtx}: {txt}", keys=int(len(inv)))))

# ---------------------------------------------------------------- 9. monoalphabetic substitution (quadgram hill-climb)
def mono_solve(x, restarts=12, iters=3000):
    best = (-99, None)
    for _ in range(restarts):
        key = RNG.permutation(26)          # plaintext letter for each cipher letter
        cur = qscore(key[x])
        for _ in range(iters):
            i, j = RNG.integers(0, 26, 2)
            if i == j:
                continue
            key[[i, j]] = key[[j, i]]
            sc = qscore(key[x])
            if sc >= cur:
                cur = sc
            else:
                key[[i, j]] = key[[j, i]]
        if cur > best[0]:
            best = (cur, key.copy())
    return best[0], to_str(best[1][x])
s, txt = mono_solve(C)
nul = np.array([mono_solve(rand_text(N), 6, 2500)[0] for _ in range(25)])
ctl = []
for _ in range(25):
    pt = english_window(N)
    perm = RNG.permutation(26)
    ctl.append(mono_solve(perm[pt], 6, 2500)[0])
ATTACKS.append(summarize("Simple substitution (any 26-letter key; quadgram hill-climb)", s, nul, np.array(ctl),
                         dict(best=txt, keys="26!")))

R["attacks"] = ATTACKS

# ---------------------------------------------------------------- 10. Playfair / 5x5 checks
def playfair_doubles(t):
    x = letters(t)
    return sum(1 for i in range(0, len(x) - 1, 2) if x[i] == x[i + 1])
R["playfair"] = dict(ours_doubles_aligned=playfair_doubles(OURS),
                     ours_has_J="J" in OURS,
                     pairs=[letters(OURS)[i:i + 2] for i in range(0, N - 1, 2) if letters(OURS)[i] == letters(OURS)[i + 1]])

# ---------------------------------------------------------------- 11. letters as 5-bit groups -> bytes
bits = "".join(format(int(v), "05b") for v in C)
by = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))
R["five_bit_bytes"] = dict(printable=sum(32 <= b < 127 for b in by), total=len(by), hex=by.hex())
num = 0
for v in C:
    num = num * 26 + int(v)
nb = num.to_bytes((num.bit_length() + 7) // 8, "big")
R["base26_bytes"] = dict(printable=sum(32 <= b < 127 for b in nb), total=len(nb), hex=nb.hex())

# ---------------------------------------------------------------- 12. cross-sample sharing
def ngrams(x, n):
    return Counter(tuple(x[i:i + n]) for i in range(len(x) - n + 1))
pool_texts = [to_idx(s["text"]) for s in SAMPLES if s["pool"]]
def shared_trigrams(texts):
    seen, rep = Counter(), 0
    for t in texts:
        for g in set(ngrams(t, 3)):
            seen[g] += 1
    return sum(v - 1 for v in seen.values() if v > 1)
obs = shared_trigrams(pool_texts)
nul = np.array([shared_trigrams([rand_text(len(t)) for t in pool_texts]) for _ in range(2000)])
R["shared_trigrams"] = dict(ours=obs, null_mean=float(nul.mean()), null_sd=float(nul.std()), p_ge=float((nul >= obs).mean()))
log("shared trigrams", R["shared_trigrams"])

json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1)
log("wrote results.json")
