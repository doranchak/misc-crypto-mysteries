"""Generate candidate 11-character video IDs from the per-screen answers (spectrogram order 1..11),
under transliteration and keyboard-layout conversions, with optional quiz transforms."""
import itertools, sys
schemes = {
 'translit': [list('on'), list('Z3'), list('FT'), list('S'), list('I'), list('8'), list('P'), list('K'), list('01'), list('JjkKQq'), list('E')],
 'keyboard': [list('jy'), list('P'), list('FN'), list('SC'), list('B'), list('8'), list('G'), list('R'), list('01'), list('JjrR'), list('T')],
}
def transforms(s):
    yield s
    yield s[::-1]
    for t in (s, s[::-1]):
        m = len(t)//2
        yield t[m] + t[1:m] + t[0] + t[m+1:]          # swap first and middle
        yield t[:m] + t[0] + t[m+1:]                    # middle replaced by first
        yield t[0].swapcase() + t[1:]                   # invert first case
out = set()
for name, opts in schemes.items():
    for combo in itertools.product(*opts):
        for t in transforms(''.join(combo)):
            out.add(t)
for x in sorted(out): print(x)
print(len(out), file=sys.stderr)
