# Cipher 2 ("Wow!-signal" string): letters -> binary of their rank in an English frequency list,
# concatenated with no separators (Morse-like, not prefix-free), then run-length "folded" and written
# in the Wow! signal printout alphabet ('.'=1, 2-9, A=10, B=11, ...).
# This script: (1) unfolds the ciphertext, (2) re-encodes u/YefimShifrin's plaintext and checks it gives the
# ciphertext exactly, (3) decodes the ciphertext WITHOUT the plaintext using a word-unigram Viterbi
# (Norvig count_1w top-50k list), and scores that blind decode against the plaintext (counts only).
import os, re, math, json, sys
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = 'ETAOINSHRLDCUMWFGYPBVKJXQZ'            # rank 1..26 (X=24 never occurs in the text: inferred)
CODE = {ch: bin(i + 1)[2:] for i, ch in enumerate(ORDER)}
DIG = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'    # Wow! printout intensity alphabet

def unfold(wow):
    """Wow string -> bit string. Symbols are run lengths ('.'=1); runs alternate 1s,0s,1s,... starting with 1s."""
    out = []
    for k, ch in enumerate(wow.strip()):
        n = 1 if ch == '.' else DIG.index(ch)
        out.append(('1' if k % 2 == 0 else '0') * n)
    return ''.join(out)

def fold(bits):
    runs = [len(m.group(0)) for m in re.finditer(r'1+|0+', bits)]
    assert bits.startswith('1')
    return ''.join('.' if r == 1 else DIG[r] for r in runs)

def encode(text):
    letters = re.sub(r'[^A-Z]', '', text.upper())
    return fold(''.join(CODE[ch] for ch in letters))

def load_words(path, top=50000):
    words = {}
    tot = 0
    rows = []
    for line in open(path):
        w, n = line.split('\t'); w = w.strip().upper()
        if w.isalpha(): rows.append((w, int(n)))
        if len(rows) >= top: break
    tot = sum(n for _, n in rows)
    for w, n in rows:
        if len(w) == 1 and w not in ('A', 'I'): continue
        code = ''.join(CODE[c] for c in w)
        lp = math.log(n / tot)
        if code not in words or words[code][1] < lp: words[code] = (w, lp)
    return words

def viterbi(bits, words, oov_pen=14.0):
    """best segmentation of the bit stream into dictionary words (or single OOV letters, penalised)."""
    n = len(bits); INF = float('inf')
    best = [INF] * (n + 1); back = [None] * (n + 1); best[0] = 0.0
    maxlen = max(len(k) for k in words)
    letter_lp = {CODE[c]: (c, math.log(1 / 26)) for c in ORDER}
    for p in range(n):
        if best[p] == INF: continue
        for L in range(1, min(maxlen, n - p) + 1):
            seg = bits[p:p + L]
            if seg[0] != '1': break                  # every code starts with 1
            if seg in words:
                w, lp = words[seg]; cost = best[p] - lp
                if cost < best[p + L]: best[p + L] = cost; back[p + L] = (p, w)
            if L <= 5 and seg in letter_lp:
                c, lp = letter_lp[seg]; cost = best[p] - lp + oov_pen
                if cost < best[p + L]: best[p + L] = cost; back[p + L] = (p, c.lower())
    out = []; p = n
    while p > 0:
        q, w = back[p]; out.append(w); p = q
    return out[::-1]

if __name__ == '__main__':
    ct = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
    bits = unfold(ct)
    res = {'symbols': len(ct), 'bits': len(bits), 'refold_equals_ciphertext': fold(bits) == ct}
    pt_path = os.path.join(base, 'private/plaintext_yefim.txt')
    if os.path.exists(pt_path):
        pt = open(pt_path).read()
        letters = re.sub(r'[^A-Z]', '', pt.upper())
        res['plaintext_letters'] = len(letters)
        res['encode_yefimshifrin_equals_ciphertext'] = encode(pt) == ct
    words = load_words(os.path.join(base, 'work/count_1w_top50k.txt'))
    seg = viterbi(bits, words)
    dec = ''.join(seg).upper()
    open(os.path.join(base, 'private/c2_blind_decode.txt'), 'w').write(' '.join(seg) + '\n')
    res['blind_decode_letters'] = len(dec)
    if os.path.exists(pt_path):
        import difflib
        sm = difflib.SequenceMatcher(None, dec, letters, autojunk=False)
        res['blind_decode_matching_letters'] = sum(b.size for b in sm.get_matching_blocks())
        res['blind_decode_letter_accuracy'] = round(res['blind_decode_matching_letters'] / len(letters), 4)
        res['blind_decode_first_words'] = ' '.join(seg[:12])
    json.dump(res, open(os.path.join(base, 'results/c2_check.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
