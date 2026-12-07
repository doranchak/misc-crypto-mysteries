"""Keyword ciphers (H19-H21): Vigenere / Beaufort / variant Beaufort with a keyword taken
from Zodiac's own letters (1,100+ words) or topical words (DIABLO, RADIANS, MAGN...).
Base letters:
  latin : letter glyphs read as themselves (|=I, reversed K=K, reversed F=F), symbols free
  z340  : the Z340 key's letters (Omega and the hooked J free)
  z408  : the Z408 key's letters (C, |, hooked J, Omega free)
Key alignment: the key advances on all 32 positions, or only on the letter glyphs.
Compared with nulls (random English-frequency base letters, same sweep) and planted
positives (a Zodiac sentence enciphered with a random keyword from the list)."""
import json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zdata import *

DICT2 = os.path.join(CACHE, 'dict2.txt')
LATIN = set('CJ|OkAMfRTGXFDVHELPW')
READS = {'|': 'I', 'k': 'K', 'f': 'F'}
TOPICAL = ('DIABLO MTDIABLO MOUNTDIABLO RADIAN RADIANS INCHES MAGN MAGNETIC NORTH BOMB BUTTON BUTTONS ZODIAC MAP '
           'MIKADO PARADICE PARADISE SLAVES SFPD CROSSHAIR CIRCLE COMPASS ZERO THREE SIX NINE TWELVE CONCORD '
           'PHILLIPS CHRONICLE AVERY SCHOOL BUS SUMMER FALL KILL KILLING DEATH LIFE').split()
ENG = 'ETAOINSRHLDCUMFPGWYBVKXJQZ'
EF = [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.0, 6.1, 4.0, 4.3, 2.8, 2.8, 2.4, 2.2, 1.9, 2.0, 2.4, 2.0, 1.5, 1.0, 0.8, 0.15, 0.15, 0.1, 0.07]


def keywords():
    zw = [w for w in open(os.path.join(CACHE, 'zodiac_words.txt')).read().split() if 3 <= len(w) <= 12]
    return sorted(set(zw) | set(TOPICAL))


def base_tokens(kind):
    """List of (letter or None, wildcard class or None) for the 32 positions."""
    wc, out = {}, []
    for g in Z32:
        if kind == 'latin':
            L = READS.get(g, g) if g in LATIN else None
        else:
            L = (K340 if kind == 'z340' else K408).get(g)
        if L is None:
            wc.setdefault(g, len(wc)); out.append((None, wc[g]))
        else:
            out.append((L, None))
    return out


def decrypt(base, kw, typ, align):
    toks, j = [], 0
    for i, (L, w) in enumerate(base):
        known = L is not None
        k = ord(kw[(i if align == 'all' else j) % len(kw)]) - 65
        if known:
            c = ord(L) - 65
            p = (c - k) % 26 if typ == 'vig' else (k - c) % 26 if typ == 'beau' else (c + k) % 26
            toks.append(chr(65 + p))
            j += 1
        else:
            toks.append(str(w))
    return toks


def encrypt_letter(p, k, typ):
    return (p + k) % 26 if typ == 'vig' else (k - p) % 26 if typ == 'beau' else (p - k) % 26


def lines_for(base, kws, tag=''):
    L = []
    for kw in kws:
        for typ in ('vig', 'beau', 'var'):
            for align in ('all', 'letters'):
                L.append(f'{tag}{kw}|{typ}|{align} ' + ' '.join(decrypt(base, kw, typ, align)))
    return L


def run_lines(lines, nproc=16):
    chunks = [lines[i::nproc] for i in range(nproc)]

    def one(ch):
        r = subprocess.run([BIN, 'multi', NG, DICT2, '20'], input='\n'.join(ch) + '\n', capture_output=True, text=True, check=True)
        out = []
        for l in r.stdout.splitlines():
            p = l.split(' ', 3)
            out.append({'tag': p[0], 'total': float(p[1]), 'pt': p[2], 'seg': p[3]})
        return out
    with ThreadPoolExecutor(nproc) as ex:
        res = [x for r in ex.map(one, chunks) for x in r]
    return sorted(res, key=lambda x: -x['total'])


def main():
    R = random.Random(19)
    kws = keywords()
    win = zodiac_windows()
    out = {'n_keywords': len(kws)}
    for kind in ('latin', 'z340', 'z408'):
        base = base_tokens(kind)
        res = run_lines(lines_for(base, kws))
        o = {'z32_top': res[:15], 'z32_max': res[0]['total']}
        nulls = []
        for i in range(8):
            nb = [((R.choices(ENG, EF)[0]) if L else None, w) for L, w in base]
            nulls.append(run_lines(lines_for(nb, kws))[0]['total'])
        o['null_max'] = nulls
        planted = []
        for i in range(4):
            P = R.choice(win); kw = R.choice(kws); typ = R.choice(['vig', 'beau', 'var']); align = R.choice(['all', 'letters'])
            pb, j = [], 0
            for idx, (L, w) in enumerate(base):
                k = ord(kw[(idx if align == 'all' else j) % len(kw)]) - 65
                if L is not None:
                    pb.append((chr(65 + encrypt_letter(ord(P[idx]) - 65, k, typ)), None)); j += 1
                else:
                    pb.append((None, w))
            pr = run_lines(lines_for(pb, kws))
            planted.append({'P': P, 'key': f'{kw}|{typ}|{align}', 'top': pr[0]['pt'], 'top_tag': pr[0]['tag'],
                            'acc': sum(a == b for a, b in zip(pr[0]['pt'], P)) / 32, 'max': pr[0]['total']})
        o['planted'] = planted
        out[kind] = o
        print(kind, 'z32 max', round(o['z32_max'], 1), 'nulls', sorted(round(x, 1) for x in nulls),
              'planted', [(round(p['acc'], 2), round(p['max'], 1)) for p in planted], flush=True)
        for t in res[:5]:
            print('    ', round(t['total'], 1), t['tag'], t['seg'])
    json.dump(out, open(os.path.join(HERE, 'results', 'vig.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
