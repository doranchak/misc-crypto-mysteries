"""Known key (Z340 or Z408) + transposition: sweep 97,749 reading orders, optimise the
unknown glyphs per order, and compare the best Z32 reading with
  - nulls: i.i.d. letters drawn with English frequencies (same wildcard positions);
  - planted positives: a Zodiac sentence enciphered with the same key, then scrambled
    by a random member of the family.
"""
import json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zdata
from zdata import *
from trans import all_families

DICT2 = os.path.join(CACHE, 'dict2.txt')
WW = 20.0
NPROC = 16
FAM = all_families()
NAMES = list(FAM)
PERMS = [FAM[n] for n in NAMES]
ENG = 'ETAOINSRHLDCUMFPGWYBVKXJQZ'
EF = [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.0, 6.1, 4.0, 4.3, 2.8, 2.8, 2.4, 2.2, 1.9, 2.0, 2.4, 2.0, 1.5, 1.0, 0.8, 0.15, 0.15, 0.1, 0.07]


def tokens_for(key, cipher):
    wc, toks = {}, []
    for c in cipher:
        if c in key:
            toks.append(key[c])
        else:
            wc.setdefault(c, len(wc)); toks.append(str(wc[c]))
    return toks


def sweep(toks, topk=10):
    head = ' '.join(toks) + '\n'
    chunks = [PERMS[i::NPROC] for i in range(NPROC)]

    def one(ch):
        body = head + '\n'.join(' '.join(map(str, p)) for p in ch) + '\n'
        r = subprocess.run([BIN, 'perm', NG, DICT2, str(WW), str(topk)], input=body, capture_output=True, text=True, check=True)
        lines = r.stdout.splitlines()
        mx = float(lines[0].split()[1])
        tops = []
        for l in lines[1:]:
            p = l.split(' ', 4)
            tops.append({'total': float(p[0]), 'ng': float(p[1]), 'ws': float(p[2]), 'pt': p[3], 'seg': p[4]})
        return mx, tops
    with ThreadPoolExecutor(NPROC) as ex:
        res = list(ex.map(one, chunks))
    mx = max(r[0] for r in res)
    tops = sorted([t for r in res for t in r[1]], key=lambda x: -x['total'])
    seen, out = set(), []
    for t in tops:
        if t['pt'] not in seen:
            seen.add(t['pt']); out.append(t)
    return mx, out[:topk]


def which_perm(toks, pt):
    """Names of family members that produce plaintext pt (wildcards free)."""
    names = []
    for n, p in zip(NAMES, PERMS):
        ok = True
        for k, j in enumerate(p):
            t = toks[j]
            if len(t) == 1 and t.isalpha() and t != pt[k]:
                ok = False; break
        if ok:
            names.append(n)
    return names[:5]


def main():
    R = random.Random(2026)
    windows = zodiac_windows()
    out = {'family_size': len(PERMS)}
    for kname, key in (('Z340', K340), ('Z408', K408)):
        toks = tokens_for(key, Z32)
        mx, top = sweep(toks)
        for t in top[:3]:
            t['orders'] = which_perm(toks, t['pt'])
        res = {'tokens': toks, 'z32_max': mx, 'z32_top': top}
        # nulls
        nulls = []
        for i in range(12):
            nt = [R.choices(ENG, EF)[0] if (len(t) == 1 and t.isalpha()) else t for t in toks]
            nulls.append(sweep(nt, 1)[0])
        res['null_max'] = nulls
        # planted positives
        g = groups(key)
        planted = []
        for i in range(4):
            while True:
                P = R.choice(windows)
                if all(ch in g for ch in P):
                    break
            used = Counter()
            sym = []
            for ch in P:
                hs = sorted(g[ch]); s = hs[used[ch] % len(hs)]; used[ch] += 1; sym.append(s)
            ptoks = [key[s] for s in sym]
            for j in R.sample(range(32), 2):     # two glyphs unknown, like [ and Omega in Z32
                ptoks[j] = str(len([t for t in ptoks if not t.isalpha()]))
            pi = R.randrange(len(PERMS)); perm = PERMS[pi]
            ct = [None] * 32
            for k, j in enumerate(perm):
                ct[j] = ptoks[k]
            pm, ptop = sweep(ct, 3)
            acc = sum(a == b for a, b in zip(ptop[0]['pt'], P)) / 32
            planted.append({'plaintext': P, 'order': NAMES[pi], 'max': pm, 'top': ptop[0]['pt'], 'acc': acc})
        res['planted'] = planted
        out[kname] = res
        print(kname, 'max', mx, 'null', sorted(nulls), 'planted', [(p['acc'], round(p['max'], 1)) for p in planted], flush=True)
        for t in top[:5]:
            print('   ', round(t['total'], 1), t['seg'], t.get('orders', ''))
    json.dump(out, open(os.path.join(HERE, 'results', 'transpo.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
