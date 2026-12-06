"""Parallel driver for the C solvers plus control-text helpers."""
import os, random, re, subprocess, tempfile, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, SCRATCH

LM = {k: os.path.join(SCRATCH, "lm", k + ".bin") for k in
      ["en", "en_bh", "french", "german", "italian", "spanish", "dutch", "latin"]}
CORP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/a9f2f8c8-5b8c-4f16-86b9-93b568bdf349/scratchpad/corp/gut"
NCPU = 16


def run_masc(cases, lm="en", restarts=60, iters=30000, t0=2.0, t1=0.05, inj=1, ent=0.0,
             seed=1, binary="masc", extra=()):
    """cases: list of (id, symbolstring). Returns dict id -> (score, plain, key)."""
    tmp = tempfile.mkdtemp(dir=os.path.join(SCRATCH))
    shards = [cases[i::NCPU] for i in range(NCPU)]
    procs = []
    for k, sh in enumerate(shards):
        if not sh:
            continue
        fin = os.path.join(tmp, f"in{k}.tsv"); fout = os.path.join(tmp, f"out{k}.tsv")
        with open(fin, "w") as f:
            for cid, s in sh:
                f.write(f"{cid}\t{s}\n")
        cmd = [os.path.join(HERE, binary), "-lm", LM[lm], "-in", fin, "-out", fout,
               "-restarts", str(restarts), "-iters", str(iters), "-t0", str(t0), "-t1", str(t1),
               "-inj", str(inj), "-ent", str(ent), "-seed", str(seed * 1000 + k)] + list(extra)
        procs.append((subprocess.Popen(cmd), fout))
    res = {}
    for p, fout in procs:
        p.wait()
        for line in open(fout):
            cid, sc, pt, key = line.rstrip("\n").split("\t")
            res[cid] = (float(sc), pt, key)
    return res


FUNC = set("THE OF AND TO A IN THAT IS WAS HE FOR IT WITH AS HIS ON BE AT BY I YOU HAD NOT ARE BUT FROM OR HAVE AN THEY WHICH ONE WERE HER ALL SHE THERE WOULD THEIR WE HIM BEEN HAS WHEN WHO WILL MY ME SO".split())


def gut_text(name):
    s = open(os.path.join(CORP, name), encoding="utf-8", errors="replace").read()
    a = s.find("*** START"); b = s.find("*** END")
    if a >= 0:
        s = s[s.find("\n", a) + 1:b if b > 0 else None]
    return s


def windows(text, n, length=87, seed=0, minfunc=0.2):
    """n random plaintext windows of `length` letters starting at a word start."""
    rnd = random.Random(seed)
    words = re.findall(r"[A-Za-z]+", text)
    words = [w.upper() for w in words]
    out = []
    tries = 0
    while len(out) < n and tries < n * 200:
        tries += 1
        i = rnd.randrange(len(words) - 60)
        buf, ws = "", []
        j = i
        while len(buf) < length:
            buf += words[j]; ws.append(words[j]); j += 1
        if sum(w in FUNC for w in ws) / len(ws) < minfunc:
            continue
        out.append(buf[:length])
    return out


EN_BOOKS = ["pg345.txt", "pg1260.txt", "pg1342.txt", "pg1661.txt", "pg174.txt", "pg1400.txt", "pg98.txt"]


def english_controls(n, seed=0, length=87):
    per = n // len(EN_BOOKS) + 1
    out = []
    for k, b in enumerate(EN_BOOKS):
        out += windows(gut_text(b), per, length, seed=seed * 100 + k)
    random.Random(seed).shuffle(out)
    return out[:n]


def merge24(p):
    """Elgar-style 24-letter alphabet: J->I, V->U."""
    return p.replace("J", "I").replace("V", "U")


SYMCH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"


def encipher(p, seed, merge=True):
    """Random injective substitution into symbol chars (after the 24-letter merge)."""
    if merge:
        p = merge24(p)
    letters = sorted(set(p))
    rnd = random.Random(seed)
    syms = list(SYMCH[:26]); rnd.shuffle(syms)
    key = {l: syms[i] for i, l in enumerate(letters)}
    return "".join(key[c] for c in p)


def accuracy(truth, plain):
    t = merge24(truth); q = merge24(plain)
    return sum(a == b for a, b in zip(t, q)) / len(t)


def shuffles(s, n, seed=0):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        l = list(s); rnd.shuffle(l); out.append("".join(l))
    return out
