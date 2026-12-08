#!/usr/bin/env python3
"""Cryptanalysis battery for the Canterbury Museum hieroglyph speech bubble.

Glyph codes (Gardiner sign -> code):
  R reed M17   K basket V31   S folded cloth S29   M owl G17   A vulture G1
  O lasso V4   W quail chick G43   T bread X1   L lion E23   P stool Q3
  Q hill N29   N water N35   H courtyard O4

Tests
  1. phonetic reading with the modern "hieroglyph alphabet" -> dictionary lookups (English, Latin, InDesign filler)
  2. bijective monoalphabetic substitution: dictionary CSP over all 8 words (English 60k, Latin vocab)
  3. many-to-one "font" model (each plaintext letter always -> same glyph): 8-word window scan of corpora
  4. planted controls for 2 and 3
Prints counts / scores only (no junk candidate texts).
usage: battery.py ENGLISH_WORDS LATIN_TEXT FILLER_TEXT BIBLE_DIR OUT_JSON
"""
import sys, re, json, random, itertools, collections, glob, os

GLYPH_WORDS = ['RKRRS', 'MAROS', 'AWTATR', 'OMOLWP', 'TATRWM', 'QWNT', 'QWR', 'KOMNRHL']
# alternative: the reed pair in word 1 read as one "double reed" (Y) sign
GLYPH_WORDS_Y = ['RKYS'] + GLYPH_WORDS[1:]

PHON = {'R': 'ie', 'K': 'ck', 'S': 's', 'M': 'm', 'A': 'a', 'O': 'o', 'W': 'uwv', 'T': 't',
        'L': 'l', 'P': 'p', 'Q': 'q', 'N': 'n', 'H': 'h', 'Y': 'y'}

def words_of(text):
    return [w.lower() for w in re.findall(r"[A-Za-z]+", text)]

def pattern(w):
    m = {}
    return tuple(m.setdefault(c, len(m)) for c in w)

# ---------------- test 1: phonetic readings ----------------
def phonetic(vocabs):
    res = []
    for gw in GLYPH_WORDS + ['RKYS']:
        rs = [''.join(p) for p in itertools.product(*[PHON[c] for c in gw])]
        row = {'glyphs': gw, 'n_readings': len(rs)}
        for name, voc in vocabs.items():
            row[name] = sorted({r for r in rs if r in voc})
        res.append(row)
    return res

# ---------------- test 2: bijective mono-sub CSP ----------------
def csp(glyph_words, vocab, cap=100000):
    cands = []
    for gw in glyph_words:
        pat = pattern(gw)
        cands.append([w for w in vocab if len(w) == len(gw) and pattern(w) == pat])
    order = sorted(range(len(glyph_words)), key=lambda i: len(cands[i]))
    sols = []
    def rec(k, g2l, l2g):
        if len(sols) >= cap:
            return
        if k == len(order):
            sols.append(dict(g2l)); return
        i = order[k]; gw = glyph_words[i]
        for w in cands[i]:
            ok = True; added = []
            for g, l in zip(gw, w):
                if g in g2l:
                    if g2l[g] != l: ok = False; break
                elif l in l2g:
                    if l2g[l] != g: ok = False; break
                else:
                    g2l[g] = l; l2g[l] = g; added.append(g)
            if ok:
                rec(k + 1, g2l, l2g)
            for g in added:
                del l2g[g2l[g]]; del g2l[g]
    rec(0, {}, {})
    return [len(c) for c in cands], sols

# ---------------- test 3: many-to-one window scan ----------------
def consistent_m2o(words, glyph_words):
    l2g = {}
    for w, gw in zip(words, glyph_words):
        for l, g in zip(w, gw):
            if l2g.setdefault(l, g) != g:
                return False
    return True

def scan(tokens, glyph_words):
    L = [len(g) for g in glyph_words]; n = len(L); hits = 0; lenwin = 0; where = []
    for i in range(len(tokens) - n + 1):
        if all(len(tokens[i + j]) == L[j] for j in range(n)):
            lenwin += 1
            if consistent_m2o(tokens[i:i + n], glyph_words):
                hits += 1; where.append(i)
    return lenwin, hits, where

def main():
    eng_path, lat_path, fill_path, bible_dir, out = sys.argv[1:6]
    eng = [l.split()[0].lower() for l in open(eng_path) if l.strip()]
    eng = [w for w in eng if w.isalpha()]
    lat_tokens = words_of(open(lat_path, encoding='utf-8', errors='replace').read())
    src_tokens = words_of(open(os.path.join(os.path.dirname(__file__), 'latin_sources.txt')).read())
    fill_tokens = [w for w in words_of(open(fill_path, encoding='utf-8', errors='replace').read())]
    lat_vocab = [w for w, c in collections.Counter(lat_tokens + src_tokens).most_common() if c >= 2 or w in src_tokens]
    fill_vocab = sorted(set(fill_tokens))
    R = {}

    R['phonetic'] = phonetic({'english60k': set(eng), 'latin': set(lat_vocab), 'indesign_filler': set(fill_vocab)})

    R['csp'] = {}
    for vname, voc in [('english60k', eng), ('latin', lat_vocab), ('indesign_filler', fill_vocab)]:
        for gname, gws in [('5-glyph word 1', GLYPH_WORDS), ('reed pair = Y', GLYPH_WORDS_Y)]:
            sizes, sols = csp(gws, voc)
            R['csp'][f'{vname} | {gname}'] = {'candidates_per_word': sizes, 'solutions': len(sols)}
            print('CSP', vname, gname, sizes, 'solutions', len(sols))

    # planted control for CSP: an English 8-word sentence with the same word lengths, random bijection
    rng = random.Random(7)
    # pick dictionary words with these lengths whose letters are all distinct across the sentence pattern-free
    plant = ['house', 'night', 'better', 'little', 'should', 'with', 'the', 'because']
    alpha = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); rng.shuffle(alpha)
    key = dict(zip('abcdefghijklmnopqrstuvwxyz', alpha))
    pg = [''.join(key[c] for c in w) for w in plant]
    sizes, sols = csp(pg, eng)
    found = any(all(''.join(s[c] for c in g) == w for g, w in zip(pg, plant)) for s in sols)
    R['csp_control'] = {'plaintext': ' '.join(plant), 'solutions': len(sols), 'true_key_found': found}
    print('CSP control solutions', len(sols), 'found', found)

    # window scans
    corpora = {'latin_gutenberg': lat_tokens, 'lorem_cicero': src_tokens, 'indesign_filler': fill_tokens}
    bt = []
    for f in sorted(glob.glob(os.path.join(bible_dir, '*.txt'))):
        bt += words_of(re.sub(r'\[\d+:\d+\]|###.*', ' ', open(f, encoding='utf-8', errors='replace').read()))
    corpora['english_bibles30'] = bt
    R['scan'] = {}
    for cname, toks in corpora.items():
        for gname, gws in [('5-glyph word 1', GLYPH_WORDS), ('reed pair = Y', GLYPH_WORDS_Y)]:
            lw, h, _ = scan(toks, gws)
            R['scan'][f'{cname} | {gname}'] = {'tokens': len(toks), 'length_matched_windows': lw, 'consistent_windows': h}
            print('SCAN', cname, gname, len(toks), lw, h)
    # planted control for the word-window scan: no Bible window has lengths 5 5 6 6 6 4 3 7, so take the
    # middle 8-word window of the Bibles, encode it with a random many-to-one "font" map, and scan for it
    i0 = len(bt) // 2
    m2o = {c: rng.choice('ABCDEFGHIJKLM') for c in 'abcdefghijklmnopqrstuvwxyz'}
    enc = [''.join(m2o[c] for c in w) for w in bt[i0:i0 + 8]]
    lw, h, where = scan(bt, enc)
    R['scan_control'] = {'planted_at': i0, 'found': i0 in where, 'consistent_windows': h, 'length_matched_windows': lw}
    print('SCAN control found', i0 in where, h, lw)
    json.dump(R, open(out, 'w'), indent=1)

if __name__ == '__main__':
    main()
