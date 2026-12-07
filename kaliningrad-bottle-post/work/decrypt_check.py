"""Decrypt this folder's transcription with the shared key and score against the printed song.
Prints only match counts (the lyrics are copyrighted)."""
import sys, random, json, re
import blocks, key13, verify_song as vs
SONG = sys.argv[1]
_, body = vs.song_letters(SONG)
ref = vs.fold_text('Einheitslied') + vs.fold_text(body)
GAPS = {1: {(7, 9), (8, 7), (11, 12)},
        3: {(2, c) for c in range(8, 13)} | {(7, 10), (7, 11)},
        6: {(r, c) for r in (2, 3) for c in range(13)}}
secs = blocks.section_letters()[:6]

def cells_of(letters, gaps):
    cells = {}
    i = 0
    for r in range(13):
        for c in range(13):
            if (r, c) in gaps:
                continue
            if i < len(letters):
                cells[(r, c)] = letters[i]
            i += 1
    return cells

def score(pt, refblock):
    return sum(a == b for a, b in zip(pt, refblock) if a != '?')

out = {}
rnd = random.Random(1)
for slip in (False, True):
    tot = 0
    for k, s in enumerate(secs):
        gaps = GAPS.get(k + 1, set())
        cells = cells_of(s, gaps)
        pt = key13.decipher(cells, slip)
        # best start of this square's reference block near 169*k (allow +-3 for wording drift)
        best = max((score(pt, ref[169 * k + d:169 * k + d + 169]), d) for d in range(-3, 4))
        # null: same key, letters shuffled within the square
        nul = []
        for _ in range(200):
            sh = ''.join(rnd.sample(s, len(s)))
            p2 = key13.decipher(cells_of(sh, gaps), slip)
            nul.append(max(score(p2, ref[169 * k + d:169 * k + d + 169]) for d in range(-3, 4)))
        nul.sort()
        print('slip=%s S%d letters %d gaps %d: %d positions agree (offset %+d); shuffled null max %d, median %d'
              % (slip, k + 1, len(s), len(gaps), best[0], best[1], nul[-1], nul[len(nul) // 2]))
        tot += best[0]
        out['S%d_slip%d' % (k + 1, slip)] = {'agree': best[0], 'offset': best[1], 'letters': len(s),
                                              'null_max': nul[-1], 'null_median': nul[len(nul) // 2]}
    print('slip=%s total %d / %d' % (slip, tot, sum(map(len, secs))))
json.dump(out, open('decrypt_check.json', 'w'), indent=1)
