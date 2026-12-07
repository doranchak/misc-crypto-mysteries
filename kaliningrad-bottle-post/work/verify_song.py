"""Independent check of the Einheitslied identification (Zaytsev 2026) with THIS folder's transcription.

Letter counts survive any jumbling inside a square, so each section of the note is compared with
stretches of the song by counts only. Prints counts and distances, never the lyrics.

  python3 verify_song.py <song_raw.txt> <dir of German .txt books for the null>

Distance for one section = letters left over in the section + letters of the song piece missing
from it (L1 distance of the two count vectors).
"""
import collections, glob, os, re, sys, unicodedata, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks

A = 'abcdefghijklmnopqrstuvwxyz'
IDX = {c: i for i, c in enumerate(A)}


def fold_text(t):
    t = t.lower().replace('ß', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', t)


def song_letters(path):
    raw = open(path, encoding='utf-8').read()
    i = raw.find('Freundschaft!')
    body = raw[i:]
    lines = [l for l in body.splitlines()
             if 'adsbygoogle' not in l and not re.fullmatch(r'\s*\d+\.\s*Strophe:?\s*', l)]
    return fold_text('\n'.join(lines)), '\n'.join(lines)


def prefix_counts(s):
    P = [[0] * 26]
    for ch in s:
        row = P[-1][:]
        row[IDX[ch]] += 1
        P.append(row)
    return P


def vec(s):
    v = [0] * 26
    for ch in s:
        v[IDX[ch]] += 1
    return v


def dist_window(P, a, b, sv):
    return sum(abs((P[b][k] - P[a][k]) - sv[k]) for k in range(26))


def best_partition(song, secs, slack=30, start_free=True):
    """Cut song once into len(secs) back-to-back pieces minimising total distance (DP)."""
    P = prefix_counts(song)
    N = len(song)
    svs = [vec(s) for s in secs]
    INF = 10 ** 9
    # dp[k][e] = best cost with first k pieces ending at e
    dp = [{} for _ in range(len(secs) + 1)]
    starts = range(0, min(N, 60)) if start_free else [0]
    for st in starts:
        dp[0][st] = (0, None)
    for k, s in enumerate(secs):
        L = len(s)
        for e0, (c0, _) in dp[k].items():
            for L2 in range(max(1, L - slack), L + slack + 1):
                e = e0 + L2
                if e > N:
                    break
                c = c0 + dist_window(P, e0, e, svs[k])
                if e not in dp[k + 1] or c < dp[k + 1][e][0]:
                    dp[k + 1][e] = (c, e0)
    end, (cost, _) = min(dp[-1].items(), key=lambda kv: kv[1][0])
    cuts = [end]
    for k in range(len(secs), 0, -1):
        cuts.append(dp[k][cuts[-1]][1])
    cuts = cuts[::-1]
    return cost, cuts


def best_window_scan(P, N, sv, L, slack, step=1):
    """Best window of length L-slack..L+slack anywhere in a text (min distance)."""
    best = 10 ** 9
    for a in range(0, N - L + slack, step):
        for L2 in range(L - slack, L + slack + 1, 1):
            b = a + L2
            if b > N:
                break
            d = dist_window(P, a, b, sv)
            if d < best:
                best = d
    return best


def main():
    song, _ = song_letters(sys.argv[1])
    secs = blocks.section_letters()[:6]
    out = {'song_letters': len(song), 'section_lengths': [len(s) for s in secs]}
    title = fold_text('Einheitslied')
    res = {}
    for name, text in [('song', song), ('title+song', title + song)]:
        cost, cuts = best_partition(text, secs, start_free=False)
        rows = []
        for k, s in enumerate(secs):
            piece = text[cuts[k]:cuts[k + 1]]
            cs, cp = collections.Counter(s), collections.Counter(piece)
            left = ''.join(sorted((cs - cp).elements()))
            miss = ''.join(sorted((cp - cs).elements()))
            rows.append({'section': k + 1, 'cells': len(s), 'piece': [cuts[k], cuts[k + 1]],
                         'piece_len': len(piece), 'left_over': left, 'missing': miss,
                         'distance': len(left) + len(miss)})
        res[name] = {'total': cost, 'cuts': cuts, 'rows': rows,
                     'after_last_piece': len(text) - cuts[-1]}
    out['partition'] = res
    # where does the remaining song text after the last piece mention (h)eimat?
    tail = (title + song)[res['title+song']['cuts'][-1]:]
    j = tail.find('heimat')
    out['heimat_offset_after_last_piece'] = j
    # null: best freely placed window (length within +-24, step 2) in German prose books
    import numpy as np
    books = sorted(glob.glob(os.path.join(sys.argv[2], 'g_*.txt')))
    corpus = []
    for fn in books:
        t = open(fn, encoding='utf-8', errors='replace').read()
        a, b = t.find('*** START'), t.find('*** END')
        if a >= 0 and b > a:
            t = t[a:b]
        corpus.append(fold_text(t))
    big = ''.join(corpus)[:4_000_000]
    out['null_corpus_letters'] = len(big)
    arr = np.frombuffer(big.encode(), dtype=np.uint8) - 97
    Pn = np.zeros((len(arr) + 1, 26), dtype=np.int32)
    np.add.at(Pn, (np.arange(1, len(arr) + 1), arr), 1)
    Pn = np.cumsum(Pn, axis=0, dtype=np.int32)
    nulls = []
    for k, s_ in enumerate(secs):
        sv = np.array(vec(s_), dtype=np.int32)
        best = 10 ** 9
        for L2 in range(len(s_) - 24, len(s_) + 25, 2):
            D = np.abs(Pn[L2:] - Pn[:-L2] - sv).sum(axis=1)
            best = min(best, int(D.min()))
        nulls.append(best)
        print('section', k + 1, 'song piece distance',
              res['title+song']['rows'][k]['distance'], 'best German-prose window', best, flush=True)
    out['null_best_window'] = nulls
    # song-window: best window in the song for each section, found independently, and its order
    P = prefix_counts(title + song)
    indep = []
    for s in secs:
        sv = vec(s)
        bb = (10 ** 9, None)
        for a in range(0, len(title + song) - len(s) + 25):
            for L2 in range(len(s) - 25, len(s) + 26):
                if a + L2 > len(title + song):
                    break
                d = dist_window(P, a, a + L2, sv)
                if d < bb[0]:
                    bb = (d, a)
        indep.append(bb)
    out['independent_best_song_windows'] = indep
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_song.json'), 'w'), indent=1)
    for k, v in out['partition'].items():
        print(k, 'total distance', v['total'])
        for r in v['rows']:
            print('  S%d cells %d piece %d left %-14s missing %-14s dist %d' % (
                r['section'], r['cells'], r['piece_len'], r['left_over'], r['missing'], r['distance']))
    print('independent best song windows (dist, start):', indep)
    print('heimat offset after last piece:', out['heimat_offset_after_last_piece'])


if __name__ == '__main__':
    main()
