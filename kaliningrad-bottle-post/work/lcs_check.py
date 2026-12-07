"""Edit-tolerant check: longest common subsequence between each decrypted square and the PRINTED
song (title + lyrics, window +-20 letters), vs. the same key applied to shuffled squares. Counts only."""
import sys, random, json
import blocks, key13, reconstruct_check as rc

def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]

secs = blocks.section_letters()[:6]
ref = rc.printed
rnd = random.Random(3)
out = []
for k, s in enumerate(secs):
    gaps = rc.GAPS.get(k + 1, set())
    pt = key13.decipher(rc.cells_of(s, gaps), True).replace('?', '')
    win = ref[max(0, 169 * k - 20):169 * k + 169 + 20]
    real = lcs(pt, win)
    nul = sorted(lcs(key13.decipher(rc.cells_of(''.join(rnd.sample(s, len(s))), gaps), True).replace('?', ''), win) for _ in range(60))
    out.append({'square': k + 1, 'letters': len(pt), 'lcs': real, 'null_max': nul[-1], 'null_median': nul[len(nul) // 2]})
    print('S%d: %d letters, LCS with printed song %d (%.0f%%); shuffled null median %d, max %d' % (
        k + 1, len(pt), real, 100 * real / len(pt), nul[len(nul) // 2], nul[-1]), flush=True)
json.dump(out, open('lcs_check.json', 'w'), indent=1)
