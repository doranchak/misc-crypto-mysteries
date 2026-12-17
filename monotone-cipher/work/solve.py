#!/usr/bin/env python3
"""Monotone (r/ciphers 1ym6hly, u/renojolo): decode the 3-word test and check the post's claims.

Run from anywhere:  python3 -I work/solve.py   (paths are resolved relative to this file)
Writes results/results.json and results/abecedarian_words.json.
"""
import json, math, os, itertools, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, 'results')
os.makedirs(RES, exist_ok=True)

post = json.load(open(os.path.join(ROOT, 'src', 'post.json')))['data'][0]
selftext = post['selftext']
test_line = selftext.strip().splitlines()[-1]
chunks = [c.strip() for c in test_line.split('/')]
assert chunks == ['180120', '06121523', '141523'], chunks

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def pairs(s):
    assert len(s) % 2 == 0, s
    return [int(s[i:i + 2]) for i in range(0, len(s), 2)]

def letters(nums):
    return ''.join(A[n - 1] if 1 <= n <= 26 else '?' for n in nums)

def lehmer_rank(seq):
    """0-based rank of the order of seq among the distinct orderings of its multiset (lexicographic)."""
    seq = list(seq)
    rank = 0
    rest = sorted(seq)
    for x in seq:
        for y in sorted(set(rest)):
            if y >= x:
                break
            tmp = list(rest); tmp.remove(y)
            rank += n_orders(tmp)
        rest.remove(x)
    return rank

def n_orders(ms):
    c = collections.Counter(ms)
    r = math.factorial(len(ms))
    for v in c.values():
        r //= math.factorial(v)
    return r

out = {'post_id': '1ym6hly', 'chunks': []}
for c in chunks:
    p = pairs(c)
    out['chunks'].append({
        'chunk': c, 'pairs': p, 'as_written_A1Z26': letters(p),
        'sorted_pairs': sorted(p), 'monotone_decode': letters(sorted(p)),
        'orders_possible': n_orders(p), 'rank_of_order_used': lehmer_rank(p),
    })
out['plaintext'] = ' '.join(x['monotone_decode'] for x in out['chunks'])
out['as_written_reading'] = ' '.join(x['as_written_A1Z26'] for x in out['chunks'])
print('monotone decode :', out['plaintext'])
print('as written A1Z26:', out['as_written_reading'])
for x in out['chunks']:
    print(f"  {x['chunk']:>9} pairs {x['pairs']} -> sorted {x['sorted_pairs']} -> {x['monotone_decode']}"
          f"  (order used = rank {x['rank_of_order_used']} of {x['orders_possible']})")

# --- the post's own GHOST examples
ghost = {}
for ex in ['1907200815', '0815201907', '2007150819']:
    ghost[ex] = letters(sorted(pairs(ex)))
out['ghost_examples'] = ghost
out['ghost_tamper_15_to_16'] = letters(sorted([7, 8, 16, 19, 20]))
print('GHOST examples  :', ghost, '| 15->16 gives', out['ghost_tamper_15_to_16'])
assert set(ghost.values()) == {'GHOST'}
assert out['ghost_tamper_15_to_16'] == 'GHPST'
assert all(letters(sorted(pairs(w))) == w for w in [])
for w in ['BENT', 'CHIMP', 'GHOST', 'FIRST', 'LOST', 'EMPTY']:
    assert list(w) == sorted(w), w

# --- dictionary: Norvig top-50k words that are also in /usr/share/dict/words (Webster 2nd), length >= 2, plus A and I
freq = {}
for line in open(os.path.join(HERE, 'count_1w_top50k.txt')):
    w, n = line.split()
    freq[w.upper()] = int(n)
web = set()
if os.path.exists('/usr/share/dict/words'):
    web = {w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha()}
dict_words = {w: n for w, n in freq.items() if w.isalpha() and (w in web) and (len(w) >= 2 or w in ('A', 'I'))}
# keep the 30,000 most frequent such words as the "real word" dictionary
top = dict(sorted(dict_words.items(), key=lambda kv: -kv[1])[:30000])
abc = {w: n for w, n in top.items() if list(w) == sorted(w)}
out['dictionary'] = {'source': 'Norvig count_1w top 50k  AND  /usr/share/dict/words, 30k most frequent',
                     'size': len(top), 'abecedarian': len(abc)}
tok_all = sum(top.values()); tok_abc = sum(abc.values())
out['dictionary']['token_share_abecedarian'] = tok_abc / tok_all
by_len = collections.Counter(len(w) for w in abc)
out['dictionary']['abecedarian_by_length'] = dict(sorted(by_len.items()))
out['dictionary']['most_common_abecedarian'] = [w for w, _ in sorted(abc.items(), key=lambda kv: -kv[1])[:60]]
out['dictionary']['longest_abecedarian_common'] = sorted(abc, key=lambda w: (-len(w), -abc[w]))[:15]
webabc = sorted((w for w in web if len(w) >= 7 and list(w) == sorted(w)), key=lambda w: (-len(w), w))
out['dictionary']['longest_abecedarian_webster'] = webabc[:20]
print(f"dictionary {len(top)} words; abecedarian {len(abc)} ({tok_abc / tok_all:.1%} of running-text tokens)")
print('  test words in dictionary:', {w: (w in abc) for w in out['plaintext'].split()})

# --- tamper detection: every single-digit change of every abecedarian dictionary word (length >= 2)
def single_digit_changes(nums):
    s = ''.join(f'{n:02d}' for n in nums)
    for i in range(len(s)):
        for d in '0123456789':
            if d != s[i]:
                yield i, s[:i] + d + s[i + 1:]

abc_set = set(abc)
stats = collections.Counter(); undetected_examples = []
for w in abc:
    if len(w) < 2:
        continue
    nums = [A.index(ch) + 1 for ch in w]
    for i, t in single_digit_changes(nums):
        p = pairs(t)
        if any(not 1 <= v <= 26 for v in p):
            stats['invalid_pair'] += 1
        else:
            w2 = letters(sorted(p))
            if w2 in abc_set:
                stats['other_real_word'] += 1
                undetected_examples.append((abc[w], w, w2))
            else:
                stats['non_word'] += 1
tot = sum(stats.values())
out['tamper'] = {k: v for k, v in stats.items()}
out['tamper']['total'] = tot
undetected_examples.sort(key=lambda x: -x[0])
seen = set(); ex = []
for _, a, b in undetected_examples:
    if (a, b) not in seen:
        seen.add((a, b)); ex.append(f'{a}->{b}')
out['tamper']['undetected_examples_common'] = ex[:40]
# the three test words specifically
tw = {}
for w in out['plaintext'].split():
    nums = [A.index(ch) + 1 for ch in w]
    hits = set()
    for i, t in single_digit_changes(nums):
        p = pairs(t)
        if all(1 <= v <= 26 for v in p) and letters(sorted(p)) in abc_set:
            hits.add(letters(sorted(p)))
    tw[w] = sorted(hits)
out['tamper']['test_words_undetected'] = tw
print('tamper:', dict(stats), f"-> undetected {stats['other_real_word'] / tot:.1%}")
print('  test words turn into:', tw)

# --- sum-to-100 checksum pair
amb = 0; uniq = 0; trials = 0; collide = 0
for w in abc:
    if len(w) < 2:
        continue
    nums = [A.index(ch) + 1 for ch in w]
    c = (-sum(nums)) % 100
    if 1 <= c <= 26:
        collide += 1
        continue  # check pair looks like a letter: skip from correction test
    full = nums + [c]
    for i, t in single_digit_changes(full):
        p = pairs(t)
        delta = (sum(p)) % 100  # nonzero for every single-digit change
        assert delta != 0
        trials += 1
        cands = set()
        for j in range(len(p)):
            q = list(p); q[j] = (q[j] - delta) % 100
            a, b = f'{p[j]:02d}', f'{q[j]:02d}'
            if sum(x != y for x, y in zip(a, b)) != 1:
                continue  # only undo a change of ONE digit
            if (-sum(q)) % 100 != 0:
                continue
            lettersq = [v for v in q if 1 <= v <= 26]
            if len(lettersq) != len(q) - 1:
                continue
            cw = letters(sorted(lettersq))
            if cw in abc_set:
                cands.add(cw)
        if len(cands) == 1:
            uniq += 1
        elif len(cands) > 1:
            amb += 1
nwords = sum(1 for w in abc if len(w) >= 2)
out['checksum'] = {'words': nwords, 'check_pair_in_letter_range_01_26': collide,
                   'single_digit_errors_tested': trials, 'detected': trials,
                   'corrected_uniquely': uniq, 'ambiguous': amb}
print('checksum:', out['checksum'])

# --- hidden channel capacity in the shuffle
out['hidden_channel_bits'] = {n: math.log2(math.factorial(n)) for n in range(2, 9)}

# --- frequency: pair frequencies are exactly letter frequencies; repeated words give identical multisets
out['frequency_note'] = ('Sorting needs no key, so anyone decodes; pair counts equal letter counts; '
                         'ten shuffled GHOSTs are ten copies of the multiset {07,08,15,19,20}.')

json.dump(out, open(os.path.join(RES, 'results.json'), 'w'), indent=1)
json.dump(sorted(abc, key=lambda w: -abc[w]), open(os.path.join(RES, 'abecedarian_words.json'), 'w'))
print('wrote results/results.json and results/abecedarian_words.json')
