"""Hidden-channel tests on the te0mne letter.

Extracts every common "hidden message" channel (acrostics, capitals, k-th
letters, word lengths, digits, ...), tries all 26 Caesar shifts plus Atbash on
each, and scores the result by dictionary-word coverage against a shuffle
baseline of the same letters.  Writes results/channels.json and prints a
score summary only.

usage: python3.11 -I channels.py <transcription.txt> <count_1w.txt> <out.json>
(count_1w.txt = https://norvig.com/ngrams/count_1w.txt)
"""
import sys, re, json, random, math, string

txt_path, words_path, out_path = sys.argv[1:4]
raw = open(txt_path, encoding='utf-8').read()
lines = [l for l in raw.split('\n') if l.strip()]
header = lines[:3]
body_lines = lines[3:]

# dictionary: top 40k words, len>=3 (plus a, i)
W = {}
for i, l in enumerate(open(words_path)):
    w, c = l.split('\t')
    if i >= 40000:
        break
    if len(w) >= 3 or w in ('a', 'i'):
        W[w] = math.log(int(c))
MAXL = max(len(w) for w in W)


def coverage(s):
    """max fraction of letters covered by dictionary words of length >= 4
    (DP over the string; uncovered letters cost 1)"""
    s = s.lower()
    n = len(s)
    if n == 0:
        return 0.0
    best = [0] * (n + 1)
    for i in range(1, n + 1):
        best[i] = best[i - 1]
        for L in range(4, min(MAXL, i) + 1):
            if s[i - L:i] in W:
                best[i] = max(best[i], best[i - L] + L)
    return best[n] / n


def letters(s):
    return re.sub('[^A-Za-z]', '', s)


words_all = re.findall(r"[A-Za-z0-9'\-\.]+", raw)
words = [letters(w) for w in re.findall(r"[A-Za-z']+", raw)]
words = [w for w in words if w]
body_text = '\n'.join(body_lines)
body_words = [w for w in (letters(x) for x in re.findall(r"[A-Za-z']+", body_text)) if w]
body_letters = letters(body_text)
all_letters = letters(raw)
sentences = [s.strip().replace('A#M#', 'A.M.') for s in re.split(r'(?<=[.])\s*(?=[A-Z"\u201c])', body_text.replace('\n', ' ').replace('A.M.', 'A#M#')) if s.strip()]

ch = {}
ch['line initials (all 20 lines)'] = ''.join(letters(l)[:1] or '' for l in lines)
ch['line finals (all lines)'] = ''.join(letters(l)[-1:] for l in lines)
ch['line initials (body)'] = ''.join(letters(l)[:1] for l in body_lines)
ch['word initials (all)'] = ''.join(w[0] for w in words)
ch['word initials (body)'] = ''.join(w[0] for w in body_words)
ch['word finals (body)'] = ''.join(w[-1] for w in body_words)
ch['word 2nd letters (body)'] = ''.join(w[1] for w in body_words if len(w) > 1)
ch['sentence initials'] = ''.join(letters(s)[:1] for s in sentences)
ch['capital letters'] = ''.join(c for c in raw if c.isupper())
ch['lower-case letters only'] = ''.join(c for c in raw if c.islower())
ch['word lengths A1Z26 (body)'] = ''.join(string.ascii_uppercase[len(w) - 1] for w in body_words if len(w) <= 26)
ch['letters per line A1Z26'] = ''.join(string.ascii_uppercase[(len(letters(l)) - 1) % 26] for l in lines)
ch['words per line A1Z26'] = ''.join(string.ascii_uppercase[(len(re.findall(r"[A-Za-z0-9]+", l)) - 1) % 26] for l in lines)
digits = re.sub(r'\D', '', raw)
ch['digits as A1Z26 pairs'] = ''.join(string.ascii_uppercase[(int(digits[i:i + 2]) - 1) % 26] for i in range(0, len(digits) - 1, 2) if int(digits[i:i + 2]) > 0)
ch['digits as single A1Z26'] = ''.join(string.ascii_uppercase[int(d) - 1] for d in digits if d != '0')
# digits used as letter indices into successive body words
idx = []
for d, w in zip(digits, body_words):
    k = int(d)
    if 1 <= k <= len(w):
        idx.append(w[k - 1])
ch['digits as letter index into successive words'] = ''.join(idx)
for k in range(2, 13):
    for off in range(k):
        ch[f'every {k}th body letter, offset {off}'] = body_letters[off::k]
for k in range(2, 8):
    for off in range(k):
        ch[f'initials of every {k}th body word, offset {off}'] = ''.join(w[0] for w in body_words[off::k])

rng = random.Random(1)


def caesar(s, k):
    return ''.join(chr((ord(c) - 65 + k) % 26 + 65) for c in s.upper())


def atbash(s):
    return ''.join(chr(155 - ord(c)) for c in s.upper())


res = []
for name, s in ch.items():
    s = letters(s).upper()
    if len(s) < 6:
        continue
    variants = {'plain': s, 'reversed': s[::-1], 'atbash': atbash(s)}
    for k in range(1, 26):
        variants[f'caesar+{k}'] = caesar(s, k)
    best = max(((coverage(v), vn) for vn, v in variants.items()))
    # baseline: best-over-28-variants score for shuffles of the same letters
    base = []
    for _ in range(60):
        t = list(s)
        rng.shuffle(t)
        t = ''.join(t)
        vv = [t, atbash(t)] + [caesar(t, k) for k in range(1, 26)]
        base.append(max(coverage(v) for v in vv))
    base.sort()
    pct = sum(b < best[0] for b in base) / len(base)
    res.append(dict(channel=name, length=len(s), text=s, best_cov=round(best[0], 3),
                    best_variant=best[1], shuffle_median=round(base[len(base) // 2], 3),
                    shuffle_max=round(base[-1], 3), pct_above_shuffles=round(pct, 3)))

# plaintext statistics
from collections import Counter
cnt = Counter(all_letters.upper())
N = sum(cnt.values())
ic = sum(v * (v - 1) for v in cnt.values()) / (N * (N - 1))
stats = dict(letters=N, letters_body=len(body_letters), words=len(words), body_words=len(body_words),
             lines=len(lines), sentences=len(sentences), ic=round(ic, 4), coverage_of_full_text=round(coverage(all_letters), 3),
             freq=dict(sorted(cnt.items(), key=lambda kv: -kv[1])))
json.dump(dict(stats=stats, sentences=sentences, channels=res), open(out_path, 'w'), indent=1)

print('stats', {k: v for k, v in stats.items() if k != 'freq'})
res.sort(key=lambda r: -(r['best_cov'] - r['shuffle_max']))
print('channels tested:', len(res))
print('top by (best coverage - shuffle max):')
for r in res[:12]:
    print(f"  {r['channel'][:48]:48s} n={r['length']:3d} cov={r['best_cov']:.2f} ({r['best_variant']}) shuf_med={r['shuffle_median']:.2f} shuf_max={r['shuffle_max']:.2f}")
