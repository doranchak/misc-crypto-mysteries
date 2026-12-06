"""Test family B: variable-length verbose cipher (Jarl's hypothesis).

If each plaintext letter is written as a multi-letter codeword (any lengths, any
spelling, homophones allowed), the ciphertext is a concatenation of a SMALL set of
codewords.  A minimum-description-length (MDL) dictionary learner should then find
that codebook: few types, nearly every letter covered by a multi-letter codeword,
and a description length far below the letter-by-letter cost.

The learner: start from single letters; greedily add the substring (len 2..8, seen
>= 2 times) that most reduces
    DL = sum_tokens -log2 p(token)  +  sum_{codewords} (len*log2(A) + log2(A) + 2)
with p re-estimated from a Viterbi tiling; stop when nothing helps.  Text is
letters only, visible gaps/hyphens/brackets/digits are treated as hard breaks
(a codeword never crosses them) in the "gaps" variant and ignored in "free".

Compared with: planted verbose ciphers (English, 26 codewords of length 2-5,
1-2 homophones per letter, alphabet weighted like McCormick's), English with
interior vowels dropped, and two nulls (McCormick's letters shuffled; an order-2
Markov chain trained on McCormick).

usage: python3 -I mdl_codebook.py   -> results/mdl_codebook.json
"""
import json, math, random, re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import all_text, letters

SP = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/fca91c72-6a85-4011-ae8b-950d6002c0f8/scratchpad"
rng = random.Random(340)

def segments(text, gaps=True):
    if gaps:
        return [s for s in re.split(r"[^A-Z]+", text.upper()) if s]
    return [letters(text)]

def viterbi(seg, logp, maxlen):
    n = len(seg)
    best = [0.0] + [math.inf] * n
    back = [0] * (n + 1)
    for i in range(1, n + 1):
        for L in range(1, min(maxlen, i) + 1):
            t = seg[i - L:i]
            c = logp.get(t)
            if c is None:
                continue
            v = best[i - L] + c
            if v < best[i]:
                best[i], back[i] = v, L
    toks, i = [], n
    while i > 0:
        toks.append(seg[i - back[i]:i]); i -= back[i]
    return toks[::-1]

def tokenize(segs, vocab):
    """two rounds of hard EM starting from uniform-ish costs"""
    logp = {v: 1.0 for v in vocab}
    for _ in range(3):
        toks = [t for s in segs for t in viterbi(s, logp, 8)]
        cnt = collections.Counter(toks)
        N = len(toks)
        logp = {v: -math.log2((cnt.get(v, 0) + 0.1) / (N + 0.1 * len(vocab))) for v in vocab}
    return toks, cnt

def dl(segs, vocab, alph):
    toks, cnt = tokenize(segs, vocab)
    N = len(toks)
    data = -sum(c * math.log2(c / N) for c in cnt.values())
    lA = math.log2(alph)
    model = sum(len(v) * lA + lA + 2 for v in vocab if len(v) > 1 and cnt.get(v, 0) > 0)
    model += len(cnt) * 1.0                       # cost of naming which types are used
    return data + model, toks, cnt

def learn(segs, alph=None, max_add=150, cand_top=120):
    singles = sorted(set("".join(segs)))
    alph = alph or len(singles)
    vocab = set(singles)
    cur, toks, cnt = dl(segs, vocab, alph)
    start = cur
    for _ in range(max_add):
        # candidates: substrings 2..8 seen >= 2 times, ranked by occurrences*(len-1)
        sub = collections.Counter()
        for s in segs:
            for L in range(2, 9):
                for i in range(len(s) - L + 1):
                    sub[s[i:i + L]] += 1
        cands = [w for w, c in sub.items() if c >= 2 and w not in vocab]
        cands.sort(key=lambda w: -sub[w] * (len(w) - 1))
        best = (cur, None)
        for w in cands[:cand_top]:
            d, _, _ = dl(segs, vocab | {w}, alph)
            if d < best[0] - 1e-9:
                best = (d, w)
        if best[1] is None:
            break
        vocab.add(best[1])
        cur, toks, cnt = dl(segs, vocab, alph)
    total_letters = sum(len(s) for s in segs)
    single_letters = sum(c for t, c in cnt.items() if len(t) == 1)
    multi = {t: c for t, c in cnt.items() if len(t) > 1}
    return {
        "letters": total_letters,
        "dl_start_bits": round(start, 1), "dl_final_bits": round(cur, 1),
        "bits_per_letter": round(cur / total_letters, 3),
        "compression": round(cur / start, 3),
        "tokens": len(toks), "types_used": len(cnt),
        "codewords": len(multi),
        "letters_left_as_singles": single_letters,
        "share_singles": round(single_letters / total_letters, 3),
        "top_codewords": sorted(multi.items(), key=lambda kv: -kv[1] * len(kv[0]))[:30],
    }

# ---------------- controls ----------------
prose = re.sub(r"[^A-Z ]", "", re.sub(r"\s+", " ", open(SP + "/prose.txt", errors="ignore").read().upper()))
WORDS = prose.split()
FW = {"THE", "OF", "AND", "TO", "A", "IN", "IS", "WAS", "THAT", "FOR", "IT", "WITH", "AS", "HE", "I"}

def prose_words(nletters):
    while True:
        i = rng.randrange(len(WORDS) - 600)
        ws, k = [], i
        while sum(len(w) for w in ws) < nletters:
            ws.append(WORDS[k]); k += 1
        if sum(w in FW for w in ws) >= 0.25 * len(ws):
            return ws

MC_TEXT = all_text()
MC = letters(MC_TEXT)
POOL = collections.Counter(MC)

def prefix_free_book(nwords, lmin=2, lmax=5):
    book = []
    while len(book) < nwords:
        L = rng.randint(lmin, lmax)
        w = "".join(rng.choices(list(POOL), weights=list(POOL.values()), k=L))
        if any(w.startswith(b) or b.startswith(w) for b in book):
            continue
        book.append(w)
    return book

def verbose_control(target_len, gaps):
    A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    nh = {c: rng.choice((1, 2)) for c in A}
    book = prefix_free_book(sum(nh.values()))
    it = iter(book)
    code = {c: [next(it) for _ in range(nh[c])] for c in A}
    ws = prose_words(target_len // 3 + 20)
    words = ["".join(rng.choice(code[c]) for c in w) for w in ws]
    out, n = [], 0
    for w in words:
        if n >= target_len:
            break
        out.append(w); n += len(w)
    return " ".join(out) if gaps else "".join(out)

def abbrev_control(target_len):
    ws = prose_words(target_len * 2)
    out, n = [], 0
    for w in ws:
        a = w[0] + re.sub("[AEIOU]", "", w[1:])
        if n >= target_len:
            break
        out.append(a); n += len(a)
    return " ".join(out)

def markov2(text, n):
    t = letters(text)
    nxt = collections.defaultdict(list)
    for i in range(len(t) - 2):
        nxt[t[i:i + 2]].append(t[i + 2])
    s = t[:2]
    while len(s) < n:
        opts = nxt.get(s[-2:])
        s += rng.choice(opts) if opts else rng.choice(t)
    return s

if __name__ == "__main__":
    results = []
    def run(name, kind, text, gaps):
        r = learn(segments(text, gaps))
        r.update({"test": name, "kind": kind, "gaps": gaps})
        results.append(r)
        print(json.dumps({k: r[k] for k in ("test", "gaps", "letters", "bits_per_letter", "compression",
                                            "tokens", "codewords", "share_singles")}), flush=True)
    for gaps in (False, True):
        run("McCormick", "test", MC_TEXT, gaps)
        for i in range(2):
            run(f"control: verbose cipher #{i+1}", "control", verbose_control(len(MC), gaps), gaps)
        run("control: English, interior vowels dropped", "control", abbrev_control(len(MC)), gaps)
        sh = list(MC); rng.shuffle(sh)
        run("null: McCormick letters shuffled", "null", "".join(sh), False)
        run("null: order-2 Markov chain of McCormick", "null", markov2(MC_TEXT, len(MC)), False)
    os.makedirs("results", exist_ok=True)
    json.dump(results, open("results/mdl_codebook.json", "w"), indent=1)
