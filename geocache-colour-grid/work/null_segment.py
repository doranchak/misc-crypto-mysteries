"""Null test for the number-word segmentation: how often does a shuffled grid (same colour counts) split completely
into the same vocabulary with a consistent letter->colour key?  Run: /opt/homebrew/bin/python3.11 work/null_segment.py [trials]"""
import json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
S0 = ''.join(json.load(open(os.path.join(HERE, 'solution.json')))['grid'])
VOCAB = ("ZERO OH ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN "
         "SIXTEEN SEVENTEEN EIGHTEEN NINETEEN TWENTY THIRTY FORTY FOURTY FIFTY SIXTY SEVENTY EIGHTY NINETY "
         "HUNDRED THOUSAND NORTH WEST EAST SOUTH POINT DOT DECIMAL DEGREES DEGREE MINUTES MINUTE AND").split()

def farthest(S, start):
    """Longest prefix of S[start:] that splits into vocabulary words with a consistent key (memo on nothing: DFS)."""
    best = [start]
    def dfs(pos, m):
        if pos > best[0]: best[0] = pos
        if pos == len(S): return True
        for w in VOCAB:
            if pos + len(w) > len(S): continue
            added = []; ok = True
            for i, ch in enumerate(w):
                c = S[pos + i]
                if ch in m:
                    if m[ch] != c: ok = False; break
                else:
                    m[ch] = c; added.append(ch)
            if ok and dfs(pos + len(w), m):
                for ch in added: del m[ch]
                return True
            for ch in added: del m[ch]
        return False
    dfs(start, {})
    return best[0] - start

if __name__ == '__main__':
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    random.seed(7)
    real = max(farthest(S0, s) for s in range(0, 30))
    print('real grid: longest run of cells covered by number words =', real)
    t = time.time(); res = []
    for k in range(trials):
        l = list(S0); random.shuffle(l); S = ''.join(l)
        res.append(max(farthest(S, s) for s in range(0, 30)))
    res.sort()
    print(f'{trials} shuffles: max {res[-1]}, 99th pct {res[int(.99 * trials)]}, median {res[trials // 2]} '
          f'({time.time() - t:.0f}s)')
    print('complete splits in shuffles:', sum(r >= 91 for r in res))
