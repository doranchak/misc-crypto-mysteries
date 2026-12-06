"""Is the decoded message a crypto seed phrase? (local checks only; no wallet or balance lookups)

Compares the 12 decoded words with public wordlists and measures how often an ordinary
English word looks this "BIP39-like" by chance. Downloads only public wordlists.

usage: python3 -I bip39_check.py
"""
import math, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import DECODE
from data import LINES

WORDS = [''.join(DECODE[p] for p in pts).lower() for _, pts in LINES]
URLS = {
    'BIP39 English': 'https://raw.githubusercontent.com/bitcoin/bips/master/bip-0039/english.txt',
    'SLIP-39': 'https://raw.githubusercontent.com/satoshilabs/slips/master/slip-0039/wordlist.txt',
}
def fetch(u): return urllib.request.urlopen(u, timeout=30).read().decode()
lists = {n: [w.strip() for w in fetch(u).split('\n') if w.strip()] for n, u in URLS.items()}
bip = lists['BIP39 English']; B = set(bip)
assert len(bip) == 2048 and len(lists['SLIP-39']) == 1024

print(f'{len(WORDS)} decoded words (a 12-word seed phrase would need exactly 12)')
for n, L in lists.items():
    hits = [w for w in WORDS if w in set(L)]
    print(f'  {n:14} exact hits: {len(hits)}/12 {hits}')
stems = {w: [b for b in bip if w.startswith(b) and 3 <= len(b) < len(w)] for w in WORDS}
stems = {w: s for w, s in stems.items() if s}
print('  words that merely START with a BIP39 word:', stems)

# chance baseline: ordinary 6-11 letter words from the Dinosaur Comics frequency list
corp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dinosaur-comics', 'qwantzcorpus.txt')
freq = []
for ln in open(corp):
    p = ln.split(None, 1)
    if len(p) == 2 and p[0].isdigit() and p[1].strip().isalpha(): freq.append((int(p[0]), p[1].strip().lower()))
pool = [w for _, w in sorted(freq, reverse=True)[:20000] if 6 <= len(w) <= 11]
p_stem = sum(any(w.startswith(b) and 3 <= len(b) < len(w) for b in bip) for w in pool) / len(pool)
p_exact = sum(w in B for w in pool) / len(pool)
tail = lambda n, k, p: sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))
print(f'baseline over {len(pool)} ordinary words: {p_stem:.1%} start with a BIP39 word, {p_exact:.1%} are BIP39 words')
print(f'  stem-like: observed {len(stems)}/12, expected {12*p_stem:.1f}, P(>=observed by chance) = {tail(12, len(stems), p_stem):.2f}')
print(f'  exact:     observed {sum(w in B for w in WORDS)}/12, expected {12*p_exact:.1f}')
ok = all(w in B for w in WORDS)
print('\nAll 12 words in the BIP39 list (required for a mnemonic)?', ok)
if not ok: print('=> not a BIP39 mnemonic as decoded: no checksum to test, no seed, nothing to derive.')
